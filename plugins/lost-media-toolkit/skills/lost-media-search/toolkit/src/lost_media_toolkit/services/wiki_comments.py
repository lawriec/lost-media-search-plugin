"""The comments below the articles of a wiki: of the Lost Media Wiki, and of Fandom.

The Lost Media Wiki keeps each comment and each reply as a page, with the extension
CommentStreams, and its semantic data tells the article of a comment. Fandom has an
interface of its own.
"""

import re
import unicodedata
from collections.abc import Callable, Iterator, Sequence
from dataclasses import asdict, dataclass, field
from typing import Any

import httpx

from lost_media_toolkit.client import http, terminal
from lost_media_toolkit.models.errors import InvalidInputError, ToolkitError
from lost_media_toolkit.models.threads import form_changed, known_form, utc
from lost_media_toolkit.services import fandom_api, wiki_api, wiki_pages
from lost_media_toolkit.services.wiki_api import Wiki

LOST_MEDIA_WIKI = "lostmediawiki.com"
ARTICLES = 0
# The most pages with comments of one article of Fandom, with 20 comments each.
MOST_PAGES = 50
ROWS = 500
SHOWN_TITLE = "{{DISPLAYTITLE:"
BRACES = re.compile(r"\{\{|\}\}")

type Data = dict[str, Any]


@dataclass
class Comment:
    """One comment of an article, or one reply. A field that a wiki lacks is None."""

    author: str | None
    created: str
    text: str
    title: str | None = None
    edited: str | None = None
    links: list[str] | None = None
    images: list[str] | None = None
    replies: list[Data] = field(default_factory=list)


@dataclass
class Article:
    """The comments of one article. `total` counts the comments with no replies.

    `more` tells that the article has comments that the command did not read.
    """

    title: str
    url: str
    redirected_from: str | None = None
    missing: bool = False
    total: int = 0
    comments: list[Data] = field(default_factory=list)
    more: bool = False


@dataclass
class Read:
    """The articles that the command read, and the titles that it did not read.

    Each one of `not_read` has the code of its error, or None for a page that is no
    article.
    """

    articles: list[Article] = field(default_factory=list)
    not_read: list[Data] = field(default_factory=list)
    failure: ToolkitError | None = None


def _reader(wiki: Wiki) -> Callable[[http.Client, Wiki, Article], None]:
    """Give the reader of a wiki, or stop for a wiki with another kind of comments."""
    if fandom_api.is_fandom(httpx.URL(wiki.api).host):
        return _fandom
    if wiki.name == LOST_MEDIA_WIKI:
        return _comment_streams
    message = f"{wiki.name} has no comments that the command can read."
    raise InvalidInputError(
        message,
        not_done="the command read no comments.",
        next_step="read the talk page of the article with "
        f"`lmt wiki page {wiki.name} 'Talk:<title>'`. The command reads the comments "
        "of lostmediawiki.com and of the wikis of Fandom.",
        code="no_comments_interface",
    )


def comments(client: http.Client, wiki: Wiki, titles: Sequence[str]) -> Read:
    """Give the comments of articles, by the title of each one.

    The wiki gives no error for a title that does not exist, so the first request asks
    for the pages. It also finds the new title of a redirect.
    """
    read = _reader(wiki)
    found = Read()
    names = list(dict.fromkeys(unicodedata.normalize("NFC", each) for each in titles))
    for batch in wiki_pages.batches(names):
        try:
            article = None
            articles = _articles(client, wiki, batch)
            for name, article, is_article in articles:
                if is_article:
                    read(client, wiki, article)
                    found.articles.append(article)
                elif article.missing:
                    found.articles.append(article)
                else:
                    found.not_read.append({"title": name, "code": None})
                    terminal.warn(f"{name} is not an article, so it has no comments.")
        except ToolkitError as error:
            done = len(found.articles) + len(found.not_read)
            left = names[done:]
            found.not_read += [{"title": each, "code": error.code} for each in left]
            if article is not None and article.comments:
                found.articles.append(article)
            if not found.articles:
                raise
            found.failure = error
            return found
    return found


def _articles(
    client: http.Client, wiki: Wiki, names: Sequence[str]
) -> Iterator[tuple[str, Article, bool]]:
    wanted = {"titles": "|".join(names), "redirects": "1"}
    got = wiki_pages.read(client, wiki, wanted, text=False)
    for name in names:
        usual = got.normal.get(name, name)
        title = got.end_of(usual)
        page = got.pages.get(title, {})
        article = Article(
            title=title,
            url=wiki.url_of(title),
            redirected_from=None if title == usual else usual,
            missing="pageid" not in page,
        )
        yield name, article, page.get("ns") == ARTICLES and not article.missing


def _comment_streams(client: http.Client, wiki: Wiki, article: Article) -> None:
    """Read the comments of an article of the Lost Media Wiki."""
    found: dict[str, Data] = {}
    offset = 0
    # The space before the title keeps a first character such as "~" out of the query.
    query = (
        f"[[Comment on:: {article.title}]] OR [[Reply to.Comment on:: {article.title}]]"
        "|?Comment on|?Reply to|?Comment title of|?Creation date"
        f"|sort=Creation date|order=asc|limit={ROWS}"
    )
    while True:
        asked = {"action": "ask", "api_version": "3", "query": query}
        asked["query"] += f"|offset={offset}"
        data = wiki_api.ask(client, wiki.api, asked)
        with known_form(wiki.api):
            for row in data["query"]["results"]:
                found |= {name: facts["printouts"] for name, facts in row.items()}
        # The end of the list has no offset for a next part.
        following = data.get("query-continue-offset")
        if following is None or following <= offset:
            break
        offset = following
    texts = _revisions(client, wiki, list(found)) if found else {}
    # The semantic data can still name a comment that somebody deleted.
    kept = {name: facts for name, facts in found.items() if name in texts}
    placed = 0
    with known_form(wiki.api):
        made = {
            name: _comment(client, wiki, texts[name], facts)
            for name, facts in kept.items()
        }
        for name, facts in kept.items():
            parents = [made.get(each["fulltext"]) for each in facts["Reply to"]]
            if parents and parents[0] is not None:
                parents[0].replies.append(_reply(made[name]))
                placed += 1
        article.comments = [
            asdict(made[name]) for name, facts in kept.items() if not facts["Reply to"]
        ]
    left_out = len(found) - placed - len(article.comments)
    if left_out:
        terminal.warn(
            f"the wiki names {left_out} comments or replies of {article.title} that it "
            "does not have, so they are not in the result."
        )
    article.total = len(article.comments)


def _reply(comment: Comment) -> Data:
    """Give a reply, which has no title and no replies of its own."""
    data = asdict(comment)
    del data["replies"], data["title"]
    return data


def _revisions(client: http.Client, wiki: Wiki, names: list[str]) -> dict[str, Data]:
    """Give the newest revision of the page of each comment.

    A comment that somebody deleted has no page, and each other one has a text.
    """
    texts = {}
    gone = set()
    for batch in wiki_pages.batches(names):
        params = {
            "action": "query",
            "prop": "revisions",
            "rvslots": "main",
            "rvprop": "ids|user|timestamp|content",
            "titles": "|".join(batch),
        }
        place: dict[str, str] | None = {}
        while place is not None:
            data = wiki_api.ask(client, wiki.api, {**params, **place})
            for page in data["query"]["pages"]:
                if "revisions" in page:
                    texts[page["title"]] = page
                elif "missing" in page:
                    gone.add(page["title"])
            place = wiki_api.next_place(data)
    if unread := set(names) - gone - set(texts):
        raise form_changed(wiki.api, f"it gives no text for {min(unread)}")
    return texts


def _comment(client: http.Client, wiki: Wiki, page: Data, facts: Data) -> Comment:
    """Join the text of a comment with its facts.

    The newest revision has the name of the last person who changed the text, so an
    edited comment needs one more request for its author.
    """
    [newest] = page["revisions"]
    author, edited = newest, None
    if newest["parentid"]:
        edited = newest["timestamp"]
        params = {
            "action": "query",
            "prop": "revisions",
            "rvprop": "user",
            "rvdir": "newer",
            "rvlimit": "1",
            "titles": page["title"],
        }
        [first] = wiki_api.ask(client, wiki.api, params)["query"]["pages"]
        [author] = first["revisions"]
    title = facts["Comment title of"]
    return Comment(
        author=author.get("user", ""),
        created=utc(int(facts["Creation date"][0]["timestamp"])),
        text=_with_no_title(wiki_pages.text_of(newest)),
        title=title[0] if title else None,
        edited=edited,
    )


def _with_no_title(text: str) -> str:
    """Remove the template at the end of a comment that gives the page its title."""
    start = text.rfind(SHOWN_TITLE)
    depth = 0
    # The title can hold another template.
    for brace in BRACES.finditer(text, max(start, 0)):
        depth += 1 if brace[0] == "{{" else -1
        if depth == 0:
            is_last = start >= 0 and not text[brace.end() :].strip()
            return (text[:start] if is_last else text).strip()
    return text.strip()


def _fandom(client: http.Client, wiki: Wiki, article: Article) -> None:
    """Read the comments of an article of Fandom, 20 with each request."""
    base = wiki.api.removesuffix(wiki_api.SCRIPT)
    seen: set[str] = set()
    article.more = True
    for number in range(MOST_PAGES):
        data, url = fandom_api.ask(
            client,
            base,
            "ArticleCommentsController",
            "getComments",
            title=article.title,
            namespace=str(ARTICLES),
            hideDeleted="true",
            page=str(number),
        )
        if data is None:
            raise form_changed(
                url, "the wiki has no such interface", fandom_api.NEXT_STEP
            )
        with known_form(url, fandom_api.NEXT_STEP):
            article.total = data["totalCount"]
            rows = [
                {
                    **asdict(_fandom_comment(article.url, each["firstPost"])),
                    "replies": [
                        _reply(_fandom_comment(article.url, reply))
                        for reply in each["posts"]
                    ],
                }
                for each in data["threads"]
                # A new comment moves the others to the next page during the read.
                if each["id"] not in seen
            ]
            seen.update(each["id"] for each in data["threads"])
        if article.total and not rows and number == 0:
            raise form_changed(
                url,
                f"it has no comment, and it counts {article.total}",
                fandom_api.NEXT_STEP,
            )
        article.comments += rows
        # `links` is an empty list when there is no other page.
        if not data["links"] or "next" not in data["links"]:
            article.more = False
            return
    terminal.warn(
        f"{article.title} has {article.total} comments, and the command read the "
        f"newest {len(article.comments)}."
    )


def _fandom_comment(address: str, post: Data) -> Comment:
    found = fandom_api.content(address, post, post["attachments"])
    return Comment(
        author=post["createdBy"]["name"],
        created=utc(post["creationDate"]["epochSecond"]),
        text=found.text,
        links=found.links,
        images=found.images,
    )
