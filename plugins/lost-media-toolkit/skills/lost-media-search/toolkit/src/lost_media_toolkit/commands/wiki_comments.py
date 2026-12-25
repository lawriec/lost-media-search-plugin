"""The command `lmt wiki comments`, and its lines of plain text."""

from collections.abc import Iterator
from dataclasses import asdict
from pathlib import Path
from typing import Any

import click

from lost_media_toolkit.client import files, http, terminal
from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.output import count_text
from lost_media_toolkit.commands.params import PATH
from lost_media_toolkit.models.results import Result, Shown
from lost_media_toolkit.services import wiki_api
from lost_media_toolkit.services import wiki_comments as service
from lost_media_toolkit.services.wiki_comments import Article

# The most comments in the result on stdout. A file has all of them.
SHOWN = 25
# The wiki gives no name, for example for an account that is gone.
NO_NAME = "no name"
FULL = f"The result here has at most {SHOWN} comments of each page. All of them are in"

type Row = dict[str, Any]


def _comment_lines(row: Row, indent: str = "") -> Iterator[str]:
    """Give a comment and its replies, with the links and the pictures."""
    title = f" | {row['title']}" if row.get("title") else ""
    edited = f" | edited {row['edited']}" if row["edited"] else ""
    yield f"{indent}--- {row['author'] or NO_NAME} | {row['created']}{edited}{title}"
    yield from (f"{indent}{line}" for line in row["text"].splitlines())
    for name in ("links", "images"):
        yield from (f"{indent}{name}: {each}" for each in row[name] or [])
    yield ""
    for reply in row.get("replies", []):
        yield from _comment_lines(reply, f"{indent}    ")


def _article_line(article: Article) -> str:
    """Give one line for an article: its title, its address and its counts."""
    if article.missing:
        return f"missing: {article.title}"
    replies = sum(len(each["replies"]) for each in article.comments)
    old = article.redirected_from
    moved = f" | redirected from {old}" if old else ""
    counts = f"{count_text(article.total, 'comment')}, {count_text(replies, 'reply')}"
    return f"{article.title} | {article.url} | {counts}{moved}"


def _text_of(articles: list[Article]) -> str:
    """Give the text file: the comments of each article below a line with its title."""
    parts = []
    for each in articles:
        lines = [line for row in each.comments for line in _comment_lines(row)]
        if lines:
            parts.append("\n".join([f"===== {_article_line(each)} =====", *lines]))
    return "\n\n".join(parts)


@output.command("wiki comments")
@click.argument("wiki")
@click.argument("titles", metavar="TITLE...", nargs=-1, required=True)
@click.option(
    "--out",
    type=PATH,
    metavar="PATH",
    help="Write the text to this file and not to files/.",
)
def comments(wiki: str, titles: tuple[str, ...], out: Path | None) -> Result:
    """Give the comments below the articles of a wiki.

    It works for lostmediawiki.com and for each wiki of Fandom. A comment often tells
    of a find or of a dead link. The comments go to one text file, in path.

    pages has a row for each article: title, url, redirected_from, missing, total,
    comments and more. total counts the comments with no replies, and more is true when
    the article has comments that the command did not read. A comment has author,
    created, edited, title, text, links, images and replies. title is only on
    lostmediawiki.com, where the text is wikitext and links and images are null. Fandom
    does not tell if a comment has an edit.

    missing is true for a page that does not exist, and an article with no comments has
    an empty list. not_read has title and code for each title after an error. For a page
    that is no article, code is null. The command follows a redirect.

    Fandom gives 20 comments with each request, and one request each 5 seconds. So an
    article with 1,000 comments needs more than 4 minutes.

    Error codes: no_comments_interface (another wiki: read its talk page), form_changed
    (the wiki changed its interface) and rate_limited (wait, then give the titles in
    not_read).
    """
    files.check_out(out)
    with http.Client() as client:
        site = wiki_api.open_wiki(client, wiki)
        found = service.comments(client, site, titles)
    missing = [each.title for each in found.articles if each.missing]
    if missing:
        terminal.warn(f"{site.name} does not have {', '.join(missing)}.")
    count = sum(each.total for each in found.articles)
    pages = count_text(len(found.articles) - len(missing), "page")
    summary = f"{count_text(count, 'comment')} on {pages} of {site.name}"
    text = _text_of(found.articles)
    path = None
    if text:
        path = files.write_result(
            "wiki comments",
            titles[0],
            "txt",
            text.encode(errors="backslashreplace"),
            out=out,
        )
    names = " | ".join(each["title"] for each in found.not_read)
    left = f"Not read: {names}" if names else None
    where = "no comments" if path is None else f"The text: {path}"
    lines = [
        f"{summary}.",
        where,
        *([left] if left else []),
        *map(_article_line, found.articles),
    ]
    rows = [asdict(each) for each in found.articles]
    data = {
        "wiki": site.name,
        "pages": rows,
        "not_read": found.not_read,
        "path": path and str(path),
    }
    result = Result(
        summary,
        text="\n".join(lines),
        data=data,
        files=[] if path is None else [path],
        items_field="pages",
        subject=titles[0],
        count=count,
    )
    if any(len(row["comments"]) > SHOWN for row in rows):
        short = [{**row, "comments": row["comments"][:SHOWN]} for row in rows]
        result.shown = Shown(lines, {**data, "pages": short}, FULL)
    if found.failure is not None:
        found.failure.continue_with("run the command with the titles in not_read")
        found.failure.partial = output.partial("wiki comments", result)
        raise found.failure
    return result
