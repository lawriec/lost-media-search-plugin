"""The interface that the pages of Fandom use, and the text of a post in its answers.

The Discussions and the comments of an article share the two.
"""

import json
from collections.abc import Iterator
from dataclasses import dataclass, field, replace
from typing import Any

import httpx
from bs4 import BeautifulSoup

from lost_media_toolkit.client import http
from lost_media_toolkit.models.threads import form_changed, full_address
from lost_media_toolkit.services.html_text import text_of
from lost_media_toolkit.services.wiki_api import POLICY

SCRIPT = "/wikia.php"
# These nodes end a line of the text.
BLOCKS = frozenset({"paragraph", "heading", "code_block", "listItem"})
LISTS = {"bulletList": "- ", "orderedList": "1. "}
NEXT_STEP = (
    "open the thread or the article with `lmt browser`. No archive has the posts. In "
    "the repo of the toolkit, the live tests "
    "(tests/toolkit/commands/test_live_forum.py) show if the site changed."
)
OWN_POLICY = replace(POLICY, redirects="site")

type Data = dict[str, Any]


def is_fandom(host: str) -> bool:
    """Tell if a host is a wiki of Fandom."""
    return host.endswith(".fandom.com")


def ask(
    client: http.Client, base: str, controller: str, method: str, **params: str
) -> tuple[Data | None, str]:
    """Send one request, and give the answer and its address.

    `base` is the address of the wiki, with its language part. The answer is None
    when the wiki does not have the thing.
    """
    asked = {"controller": controller, "method": method, **params}
    response = client.get(f"{base}{SCRIPT}", params=asked, policy=OWN_POLICY)
    url = str(response.url)
    if response.status_code == httpx.codes.NOT_FOUND:
        return None, url
    data = http.json_body(response)
    if not isinstance(data, dict):
        raise form_changed(url, "the answer is not an object", NEXT_STEP)
    return data, url


@dataclass
class Content:
    """The text, the links and the pictures of one post."""

    text: str = ""
    links: list[str] = field(default_factory=list)
    images: list[str] = field(default_factory=list)


def content(address: str, post: Data, attachments: Data) -> Content:
    """Read a post on the page at an address.

    `jsonModel` comes first, because `rawContent` can be empty.
    An old post has only `rawContent`, and an old comment has only `renderedContent`.
    """
    found = Content(images=[each["url"] for each in attachments["contentImages"]])
    model = post.get("jsonModel")
    if model:
        lines = "".join(_walk(json.loads(model), found)).splitlines()
        found.text = "\n".join(line.rstrip() for line in lines).strip()
    elif "rawContent" in post:
        found.text = (post["rawContent"] or "").strip()
    else:
        soup = BeautifulSoup(post["renderedContent"], "html.parser")
        found.text = text_of(soup)
        for name, places in (("href", found.links), ("src", found.images)):
            places += [
                full_address(address, str(each[name]))
                for each in soup.select(f"[{name}]")
            ]
    for poll in attachments["polls"]:
        answers = [f"- {each['text']} ({each['votes']})" for each in poll["answers"]]
        lines = [found.text, f"Poll: {poll['question']}", *answers]
        found.text = "\n".join(line for line in lines if line)
    # A cut text can end with half of a character, which no output can write.
    halves = found.text.encode("utf-16", "surrogatepass")
    found.text = halves.decode("utf-16", "replace")
    found.links += [each["url"] for each in attachments["openGraphs"]]
    found.links = list(dict.fromkeys(link for link in found.links if link))
    return found


def _walk(node: Data, found: Content, prefix: str = "") -> Iterator[str]:
    """Give the text of a node and of the nodes in it, and collect the links."""
    kind = node["type"]
    if kind == "text":
        found.links += [
            mark["attrs"]["href"]
            for mark in node.get("marks", [])
            if mark["type"] == "link"
        ]
        yield node["text"]
    if kind == "hardBreak":
        yield "\n"
    if kind == "listItem":
        yield prefix
    for child in node.get("content", []):
        yield from _walk(child, found, LISTS.get(kind, ""))
    if kind in BLOCKS:
        yield "\n"
