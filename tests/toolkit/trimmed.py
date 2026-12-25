"""Small forms of the answers of the community sites, for the recorder.

A page of these sites holds much text of other people. So a recorded answer keeps only
the elements and the rows that a test reads, and each person has an invented name.
"""

import json
import re
from collections.abc import Callable
from typing import Any

from bs4 import BeautifulSoup, Tag

LEAST_NUMBER = 5
MOST_TEXT = 200
END_OF_COMMENT = re.compile(r"\{\{DISPLAYTITLE:.*", re.DOTALL)
# These fields name more persons, or repeat the post.
LEFT_OUT = frozenset(
    {
        "avatarUrl",
        "contributors",
        "creatorId",
        "creatorIp",
        "latestContribution",
        "recentContributors",
        "userData",
        "userVotes",
    }
)

type Data = dict[str, Any]
type Trim = Callable[[str], str]


class Members:
    """The invented names of the persons, the same one in each answer of one run."""

    def __init__(self) -> None:
        """Start with no person."""
        self._names: dict[str, str] = {}
        self._numbers: dict[str, str] = {}

    def name(self, real: str, *shown: str) -> str:
        """Give the invented name of a person, also for the names on the page."""
        new = self._names.get(real) or f"member-{len(set(self._names.values())) + 1}"
        self._names |= dict.fromkeys((real, *shown), new)
        return new

    def number(self, real: str) -> str:
        """Give the invented number of an account."""
        return self._numbers.setdefault(real, str(len(self._numbers) + 1))

    def hide(self, text: str) -> str:
        """Replace each known name and number that is still in a text."""
        for real, new in sorted(self._names.items(), key=lambda each: -len(each[0])):
            whole = rf"(?<!\w){re.escape(real)}(?!\w)"
            text = re.sub(whole, new, text, flags=re.IGNORECASE)
        for real, new in self._numbers.items():
            if len(real) >= LEAST_NUMBER:
                text = text.replace(real, new)
        return text


def forum_page(members: Members, *rows: str) -> Trim:
    """Keep the title, the path, the page numbers and these rows of a forum page.

    `rows` are selectors.
    """

    def trim(text: str) -> str:
        soup = BeautifulSoup(text, "html.parser")
        kept: list[Tag] = []
        for selector in (
            "title",
            "#nav-tree",
            "#content h1",
            ".container.error",
            "ul.ui-pagination",
        ):
            kept += soup.select(selector)[:1]
        for selector in rows:
            kept += soup.select(selector)[:1]
        for each in kept:
            for part in each.select("script, .controls, .likes, .signature, h3.title"):
                part.decompose()
            for profile in each.select(".mini-profile"):
                # The rest of a profile has the texts that the person wrote for it.
                person = profile.select_one("a.user-link, .user-deleted")
                profile.clear()
                profile.extend([] if person is None else [person])
            _rename(each, members)
            _without_traces(each)
        body = "\n".join(str(each) for each in kept)
        return members.hide(f'<html><body><div id="content">\n{body}\n</div></body>')

    return trim


def _rename(element: Tag, members: Members) -> None:
    for link in element.select("a.user-link"):
        account = str(link["title"]).removeprefix("@")
        shown = link.select_one("[itemprop=name]") or link
        new = members.name(account, shown.get_text(strip=True))
        shown.string = new
        link["title"] = f"@{new}"
        link["href"] = f"/user/{members.number(str(link['href']).rpartition('/')[2])}"
        link["class"] = "user-link"
        del link["data-id"]
    for quote in element.select("div.quote[author]"):
        account = str(quote["author"]).removeprefix("@")
        quote["author"] = f"@{members.name(account)}"
    for avatar in element.select(".quote_avatar_container .avatar-wrapper"):
        avatar["title"] = avatar["class"] = "avatar-wrapper"
        for picture in avatar.select("img"):
            picture["alt"], picture["src"] = "Avatar", "//storage.proboards.com/a.png"


def _without_traces(element: Tag) -> None:
    """Remove what tells of a person: an uploaded picture, a shared link, old posts."""
    for picture in element.select(".post_attachments img"):
        picture["src"] = "//storage.proboards.com/a.png"
    for link in element.select("a[href*='?is=']"):
        address = str(link["href"]).partition("?is=")[0]
        link["href"], link.string = address, address.removeprefix("https://")
    if element.select_one(".mini-profile .user-deleted") is None:
        return
    # The person deleted the account, so the words of the post stay on the site.
    for message in element.select("div.message"):
        for text in message.find_all(string=True):
            if text.strip() and text.find_parent(class_="post_attachments") is None:
                text.replace_with("Some words.")


def _short(data: object, members: Members) -> object:
    """Leave out the fields that no reader uses, and rename each person."""
    if isinstance(data, list):
        return [_short(each, members) for each in data]
    if not isinstance(data, dict):
        return data
    if isinstance(data.get("name"), str) and "badgePermission" in data:
        return {
            "id": members.number(data["id"]),
            "name": members.name(data["name"]),
        }
    return {
        name: _short(each, members)
        for name, each in data.items()
        if name not in LEFT_OUT
    }


def fandom(members: Members, keep: Callable[[Data], None]) -> Trim:
    """Give a function that shortens an answer of Fandom. `keep` removes the rows."""

    def trim(text: str) -> str:
        data = json.loads(text)
        keep(data)
        short = _short(data, members)
        return members.hide(json.dumps(short, ensure_ascii=False))

    return trim


def positions(*wanted: int) -> Callable[[Data], None]:
    """Keep the replies with these positions, and always the newest one."""

    def keep(data: Data) -> None:
        # The answer after the newest post has no list of posts.
        posts = data["_embedded"].get("doc:posts")
        if posts is None:
            return
        newest = max((each["position"] for each in posts), default=0)
        data["_embedded"]["doc:posts"] = [
            each for each in posts if each["position"] in {*wanted, newest}
        ]

    return keep


def rows(place: str, most: int = 2) -> Callable[[Data], None]:
    """Keep the first threads."""

    def keep(data: Data) -> None:
        data["_embedded"][place] = data["_embedded"][place][:most]

    return keep


def article_comments(count: int, replies: int) -> Callable[[Data], None]:
    """Keep the first comments, with the first replies of each one."""

    def keep(data: Data) -> None:
        data["threads"] = data["threads"][:count]
        for each in data["threads"]:
            each["posts"] = each["posts"][:replies]

    return keep


def revisions(members: Members, most: int | None = None) -> Trim:
    """Keep the start and the hidden title of the first comments."""

    def trim(text: str) -> str:
        data = json.loads(text)
        pages: list[Data] = data["query"]["pages"][:most]
        data["query"]["pages"] = pages
        for revision in (row for page in pages for row in page.get("revisions", [])):
            revision["user"] = members.name(revision["user"])
            if "slots" not in revision:
                continue
            slot = revision["slots"]["main"]
            end = END_OF_COMMENT.search(slot["content"])
            start = END_OF_COMMENT.sub("", slot["content"])[:MOST_TEXT]
            slot["content"] = start + (end.group() if end else "")
        return members.hide(json.dumps(data, ensure_ascii=False))

    return trim


def captures(since: str) -> Trim:
    """Keep the header, the first row, and each capture since a time."""

    def trim(text: str) -> str:
        header, first, *rest = json.loads(text)
        kept = [row for row in rest if row and row[1] >= since]
        return json.dumps([header, first, *kept])

    return trim
