"""The parser of a page of a Reddit thread, for each form that a capture can have.

Reddit has three forms of a page: the old one, which old.reddit.com still gives, the one
from about 2018 to 2023, whose facts are in a script, and the present one.
"""

import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from datetime import UTC, datetime

from bs4 import BeautifulSoup, Tag

from lost_media_toolkit.models.threads import Post, full_address, known_form, utc
from lost_media_toolkit.models.timestamps import iso_time
from lost_media_toolkit.services.html_text import text_of
from lost_media_toolkit.services.post_html import media_of, one

HOME = "https://www.reddit.com"
# The pictures of the site itself, such as an emoji.
OWN_PICTURES = "redditstatic.com"
OWN_ADDRESS = re.compile(
    r"https?://(?:[\w-]+\.)*reddit(?:static|media)?\.com(?:[/:]|$)"
)
PICTURE = re.compile(r"https://(?:i|preview)\.redd\.it/(?!award_images/)")
FACTS = "window.___r = "
NO_AUTHOR = "[deleted]"
# The text in the place of a post that its author, a moderator or Reddit took away.
GONE = re.compile(r"\[(?:deleted|removed)\]|\[ Removed by Reddit \]")
# The present form has such a line in the place of the element with the text.
GONE_LINE = re.compile(r"Comment (?:deleted|removed) by .*")
# A button above the text of a moderator.
NO_TEXT = "shreddit-mod-comment > faceplate-tracker"
COUNT = re.compile(r"[0-9]+")
# Reddit gives `lmt browser` a captcha.
NEXT_STEP = (
    "give the link of the thread to the user, and ask for its text. In the repo of the "
    "toolkit, the live tests (tests/toolkit/commands/test_live_forum.py) show if the "
    "form changed."
)


@dataclass(frozen=True)
class ThreadForm:
    """One page of a thread. `count` is the number of comments that Reddit counts."""

    title: str
    count: int
    posts: tuple[Post, ...]


@dataclass(frozen=True)
class _Row:
    """One post on a page: its facts, and the element with its text.

    `parent` is the ID of the post that it answers. A removed comment of an old capture
    has no ID, so `parent` can also be the element of that post. `body` is None for a
    removed post and for a post that has only a title.
    """

    id: str | None
    author: str | None
    created: str
    edited: str | None = None
    parent: str | Tag | None = None
    element: Tag | None = None
    body: Tag | None = None
    removed: bool = False


@dataclass(frozen=True)
class _Page:
    """The posts of a page.

    `media` holds what is outside the text of the first post, and `target` is the
    address that its title opens, which is its own for a post with text.
    """

    title: str
    count: int
    first: _Row
    comments: list[_Row]
    media: Tag
    target: str


def read_thread(
    soup: BeautifulSoup, address: str, number: str, capture: str
) -> ThreadForm | None:
    """Read a capture, or give None when it holds no thread, such as a sign-in page.

    `address` is the one of the thread, and `capture` is the one in the archive.
    """
    for selector, read in FORMS.items():
        if soup.select_one(selector) is not None:
            with known_form(capture, NEXT_STEP):
                page = read(soup, number)
                rows = [page.first, *page.comments]
                first, *others = (
                    _post(row, address, number, _place(row.parent, rows))
                    for number, row in enumerate(rows, start=1)
                )
                posts = (_with_media(first, page), *others)
                return ThreadForm(page.title, page.count, posts)
    return None


def _place(parent: str | Tag | None, rows: list[_Row]) -> int | None:
    """Give the number of the answered post, or None when the page does not have it."""
    if parent is None:
        return None
    return next(
        (
            place
            for place, row in enumerate(rows, start=1)
            if parent is row.element or parent == row.id
        ),
        None,
    )


def _post(row: _Row, address: str, number: int, reply_to: int | None) -> Post:
    is_comment = number > 1 and row.id is not None
    post = Post(
        number=number,
        id=row.id,
        url=f"{address}comment/{row.id}/" if is_comment else address,
        author=None if row.author == NO_AUTHOR else row.author,
        created=row.created,
        edited=row.edited,
        removed=row.removed,
        reply_to=reply_to,
    )
    if row.removed or row.body is None:
        return post
    links, images = media_of(row.body, HOME, without=OWN_PICTURES)
    text = text_of(row.body)
    if GONE.fullmatch(text):
        return replace(post, removed=True)
    return replace(post, text=text, links=links, images=images)


def _with_media(first: Post, page: _Page) -> Post:
    """Add the address and the pictures that a first post has outside its text."""
    links = [str(each["href"]) for each in page.media.select("a[href]")]
    sources = [str(each["src"]) for each in page.media.select("img[src]")]
    outside = [
        each for each in links if "://" in each and OWN_ADDRESS.match(each) is None
    ]
    target = full_address(HOME, page.target) if page.target else ""
    if target and f"/comments/{first.id}" not in target:
        outside.insert(0, target)
    pictures = [each for each in [*outside, *sources] if PICTURE.match(each)]
    images: dict[str, str] = {}
    for each in [*first.images, *pictures]:
        # The page has one picture in more than one size.
        images.setdefault(each.partition("?")[0], each)
    kept = dict.fromkeys([*first.links, *outside])
    return replace(
        first,
        links=tuple(each for each in kept if each not in pictures),
        images=tuple(images.values()),
    )


def _bare(name: object) -> str:
    """Give an ID with no prefix, which tells a post from a comment."""
    return str(name).rpartition("_")[2]


def _time(text: object) -> str:
    return iso_time(datetime.fromisoformat(str(text)).astimezone(UTC))


def _present(soup: BeautifulSoup, _number: str) -> _Page:
    """Read the present form."""
    post = one(soup, "shreddit-post")
    first = _Row(
        id=_bare(post["id"]),
        author=str(post["author"]),
        created=_time(post["created-timestamp"]),
        body=post.select_one("[slot=text-body]"),
    )
    return _Page(
        title=str(post["post-title"]),
        count=int(str(post["comment-count"])),
        first=first,
        comments=[_present_row(row) for row in soup.select("shreddit-comment")],
        media=post,
        target=str(post.get("content-href", "")),
    )


def _present_row(row: Tag) -> _Row:
    """Read a comment. Its replies are inside it, so only its direct parts count."""
    # The second time is the one of an edit.
    times = one(row, ":scope > [slot=commentMeta]").select("faceplate-timeago[ts]")
    body = row.select_one(":scope > [slot=comment]")
    removed = body is None and any(
        GONE_LINE.fullmatch(" ".join(each.get_text(" ").split()))
        for each in row.find_all(recursive=False)
    )
    if body is None and not removed:
        message = "a comment with no text"
        raise ValueError(message)
    if body is not None:
        for button in body.select(NO_TEXT):
            button.decompose()
    return _Row(
        id=_bare(row["thingid"]),
        author=str(row["author"]),
        created=_time(times[0]["ts"]),
        edited=_time(times[1]["ts"]) if len(times) > 1 else None,
        parent=_bare(row.get("parentid", "")),
        body=body,
        removed=removed,
    )


def _middle(soup: BeautifulSoup, number: str) -> _Page:
    """Read the form of about 2018 to 2023.

    The script has the facts, and the elements have the text.
    """
    script = one(soup, "script#data").get_text()
    start = script.index(FACTS) + len(FACTS)
    data, _end = json.JSONDecoder().raw_decode(script, start)
    post = data["posts"]["models"][f"t3_{number}"]
    known = data.get("comments") or data["features"]["comments"]
    media = one(soup, "[data-test-id=post-content]")
    comments = []
    for each in soup.select("div.Comment"):
        [name] = [part for part in each["class"] if part in known["models"]]
        facts = known["models"][name]
        body = each.select_one("[data-test-id=comment]")
        if body is None and not facts["isDeleted"]:
            message = "a comment with no text"
            raise ValueError(message)
        comments.append(
            _Row(
                id=_bare(name),
                author=facts["author"],
                created=utc(facts["created"]),
                edited=utc(facts["editedAt"]) if facts["editedAt"] else None,
                parent=_bare(facts["parentId"]),
                body=body,
                removed=facts["isDeleted"],
            )
        )
    text = media.select_one(".RichTextJSON-root")
    first = _Row(
        id=number,
        author=post["author"],
        created=utc(post["created"] / 1000),
        body=text,
        removed=text is None and bool(post.get("removedByCategory")),
    )
    target = (post.get("source") or {}).get("url") or ""
    return _Page(post["title"], post["numComments"], first, comments, media, target)


def _old(soup: BeautifulSoup, _number: str) -> _Page:
    """Read the old form."""
    post = one(soup, "div.thing.link")
    counted = COUNT.search(one(post, "a.comments").get_text().replace(",", ""))
    title = one(post, "a.title")
    return _Page(
        title=title.get_text(strip=True),
        count=0 if counted is None else int(counted[0]),
        first=_old_row(post),
        comments=[_old_row(row) for row in soup.select("div.thing.comment")],
        media=post,
        target=str(title["href"]),
    )


def _old_id(row: Tag) -> str | None:
    """Give the ID. A deleted comment has it only in its address, or not at all."""
    if "data-fullname" in row.attrs:
        return _bare(row["data-fullname"])
    address = str(row.get("data-permalink", ""))
    return address.rstrip("/").rpartition("/")[2] or None


def _old_row(row: Tag) -> _Row:
    entry = one(row, ":scope > .entry")
    author = entry.select_one(".tagline .author")
    edited = entry.select_one("time.edited-timestamp")
    return _Row(
        id=_old_id(row),
        author=None if author is None else author.get_text(strip=True),
        created=_time(one(entry, ".tagline time")["datetime"]),
        edited=None if edited is None else _time(edited["datetime"]),
        parent=row.find_parent("div", class_="thing"),
        element=row,
        body=entry.select_one(".usertext-body"),
    )


# The element that shows which form a page has, and the reader of that form.
FORMS: Mapping[str, Callable[[BeautifulSoup, str], _Page]] = {
    "shreddit-post": _present,
    "[data-test-id=post-content]": _middle,
    "div.thing.link": _old,
}
