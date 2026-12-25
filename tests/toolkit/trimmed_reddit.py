"""Small forms of the captures of Reddit, for the recorder.

A page holds each comment of a thread, so a recorded one keeps the first post, some
comments, and only the attributes that the reader can use. Each person has an invented
name.
"""

import json
import re

from bs4 import BeautifulSoup, Tag

from tests.toolkit.trimmed import Data, Members, Trim

COMMENTS = "shreddit-comment, div.Comment, div.thing.comment"
FIRST_POST = "shreddit-post, [data-test-id=post-content], div.thing.link"
NO_AUTHOR = "[deleted]"
UNUSED = (
    "script, style, svg, img, button, input, faceplate-tracker, faceplate-partial,"
    "shreddit-overflow-menu, shreddit-comment-action-row, shreddit-async-loader,"
    "[slot=credit-bar], [slot=commentAvatar], [slot=post-media-container],"
    ".buttons li:not(.first), .midcol, .thumbnail, .score, .report-button,"
    ".numchildren, .expand"
)
# The class names, the IDs, the times and the addresses that a page needs.
KEPT = frozenset(
    {
        "author",
        "class",
        "comment-count",
        "content-href",
        "created-timestamp",
        "data-fullname",
        "data-permalink",
        "data-test-id",
        "datetime",
        "href",
        "id",
        "is-comment-deleted",
        "parentid",
        "post-title",
        "slot",
        "src",
        "thingid",
        "ts",
    }
)
KEPT_CLASSES = re.compile(
    r"RichTextJSON-root|Comment|author|comments?|deleted|entry|link|md|thing|title|"
    r"tagline|usertext-body|(?:live|edited)-timestamp|(?:id-)?t[13]_\w+"
)
SCRIPT = re.compile(r"window\.___r = ")
POST_FACTS = ("id", "title", "author", "created", "numComments", "source")
COMMENT_FACTS = ("id", "author", "created", "editedAt", "isDeleted", "parentId")


def reddit_page(members: Members, *wanted: str) -> Trim:
    """Keep the first post and the comments with these IDs.

    The empty ID is the one of a removed comment that has none.
    """

    def trim(text: str) -> str:
        soup = BeautifulSoup(text, "html.parser")
        facts = _facts(soup, members, wanted)
        for row in soup.select(COMMENTS):
            if _id(row) not in wanted:
                _lift(row)
        kept = soup.select(FIRST_POST)[:1]
        rows = soup.select(COMMENTS)
        kept += [row for row in rows if row.find_parent(_is_row) is None]
        for each in kept:
            _clean(each, members)
        body = "\n".join(str(each) for each in kept)
        return members.hide(f"<html><body>\n{facts}{body}\n</body></html>")

    return trim


def _is_row(tag: Tag) -> bool:
    classes = tag.get("class") or []
    return tag.name == "shreddit-comment" or {"thing", "comment"} <= set(classes)


def _id(row: Tag) -> str:
    """Give the ID of a comment, from the place that its form has for it."""
    found = re.search(r"\bt1_(\w+)", " ".join([str(row.get("thingid")), *row["class"]]))
    if found is None:
        found = re.search(r"/(\w+)/$", str(row.get("data-permalink", "")))
    return found[1] if found else ""


def _lift(row: Tag) -> None:
    """Remove a comment, and keep the wanted replies in it."""
    for child in list(row.select(COMMENTS)):
        if child.find_parent(_is_row) is row:
            row.insert_before(child.extract())
    row.decompose()


def _facts(soup: BeautifulSoup, members: Members, wanted: tuple[str, ...]) -> str:
    """Give the script of the middle form with the facts of the kept posts only."""
    script = soup.find("script", string=SCRIPT)
    if not isinstance(script, Tag):
        return ""
    text = script.get_text()
    start = SCRIPT.search(text)
    data, _end = json.JSONDecoder().raw_decode(text, start.end() if start else 0)
    known = (data.get("comments") or data["features"]["comments"])["models"]
    kept: Data = {
        "posts": {"models": _models(data["posts"]["models"], POST_FACTS)},
        "features": {
            "comments": {
                "models": _models(
                    {f"t1_{each}": known[f"t1_{each}"] for each in wanted},
                    COMMENT_FACTS,
                )
            }
        },
    }
    for model in (
        *kept["posts"]["models"].values(),
        *kept["features"]["comments"]["models"].values(),
    ):
        model["author"] = _name(members, model["author"])
    return f'<script id="data">window.___r = {json.dumps(kept)};</script>\n'


def _models(models: Data, facts: tuple[str, ...]) -> Data:
    return {
        name: {fact: model.get(fact) for fact in facts}
        for name, model in models.items()
    }


def _name(members: Members, real: str) -> str:
    return real if real == NO_AUTHOR else members.name(real)


def _clean(row: Tag, members: Members) -> None:
    """Remove the parts and the attributes that no reader uses, and rename people."""
    for part in row.select(UNUSED):
        part.decompose()
    for each in [row, *row.find_all()]:
        each.attrs = {name: each[name] for name in each.attrs if name in KEPT}
        if "class" in each.attrs:
            each["class"] = " ".join(filter(KEPT_CLASSES.fullmatch, each["class"]))
        if "author" in each.attrs:
            each["author"] = _name(members, str(each["author"]))
    for each in row.select(".author"):
        each.string = _name(members, each.get_text(strip=True))
