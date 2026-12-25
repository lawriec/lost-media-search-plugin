"""The parser of the pages of the forum of the Lost Media Wiki, which runs on ProBoards.

It reads only the elements that name a part of a post or of a thread, and a page with
another form stops it.
"""

import re
from dataclasses import dataclass

from bs4 import BeautifulSoup, Tag

from lost_media_toolkit.models.threads import (
    Post,
    Quote,
    Thread,
    first_words,
    form_changed,
    full_address,
    known_form,
    utc,
)
from lost_media_toolkit.services.html_text import text_of
from lost_media_toolkit.services.post_html import media_of, one

SITE = "forum"
HOST = "forums.lostmediawiki.com"
HOME = f"https://{HOST}"
POSTS = 15
PAGE = re.compile(r"[?&]page=([0-9]+)")
# The pictures of the forum itself, such as a smiley.
OWN_PICTURES = "storage.proboards.com/forum/images/"


@dataclass(frozen=True)
class ThreadForm:
    """One page of a thread, with the facts of the thread that it holds."""

    title: str
    board: str | None
    number: int
    count: int
    posts: tuple[Post, ...]


@dataclass(frozen=True)
class BoardForm:
    """One page of a board."""

    name: str
    number: int
    count: int
    threads: tuple[Thread, ...]


def problem(soup: BeautifulSoup) -> str | None:
    """Give the message of an error page of the forum, which has the status 200."""
    message = soup.select_one("#content .container.error .content")
    return None if message is None else " ".join(message.get_text(" ").split())


def _pages(soup: BeautifulSoup) -> tuple[int, int]:
    """Give the number of a page, and the number of the last one.

    The page itself has no link in the list of the pages.
    """
    listed = one(soup, "ul.ui-pagination")
    number = int(one(listed, "li.state-selected").get_text())
    links = PAGE.findall(" ".join(str(a["href"]) for a in listed.select("a[href]")))
    return number, max([number, *map(int, links)])


def _time(element: Tag, selector: str = "abbr.o-timestamp") -> str:
    return utc(int(str(one(element, selector)["data-timestamp"])) / 1000)


def _name(element: Tag) -> str:
    """Give the name of a person, which is the first text of its element.

    A deleted account has no link, and its name is "Deleted".
    """
    for text in element.stripped_strings:
        return text
    message = "a name with no text"
    raise ValueError(message)


def address_of(link: str) -> str:
    """Give the full address of a link of the forum."""
    return full_address(HOME, link)


def _quotes(message: Tag) -> tuple[Quote, ...]:
    """Take each quote out of a message. An inner quote comes after its outer one."""
    elements = message.select("div.quote")
    quotes = []
    for each in reversed(elements):
        each.extract()
        header = each.select_one(".quote_header")
        name = header and header.select_one("[itemprop=name]")
        account = str(each.get("author", "")).removeprefix("@")
        for part in each.select(".quote_header, .quote_avatar_container"):
            part.extract()
        source = str(each.get("source", ""))
        links, images = media_of(each, HOME, without=OWN_PICTURES)
        quotes.append(
            Quote(
                author=account or None if name is None else name.get_text(strip=True),
                post_url=address_of(source) if source else None,
                text=text_of(each),
                links=links,
                images=images,
            )
        )
    return tuple(reversed(quotes))


def _post(row: Tag, address: str, page: int, place: int) -> Post:
    number = str(row["id"]).removeprefix("post-")
    message = one(row, "div.message")
    # The word "Attachments:", above the links of the uploaded files.
    for each in message.select(".post_attachments > b"):
        each.extract()
    edited = row.select_one(".edited_by")
    quotes = _quotes(message)
    links, images = media_of(message, HOME, without=OWN_PICTURES)
    return Post(
        number=(page - 1) * POSTS + place,
        id=number,
        url=f"{address}?page={page}#post-{number}",
        author=_name(one(row, ".mini-profile")),
        created=_time(row),
        edited=None if edited is None else _time(edited),
        text=text_of(message),
        quotes=quotes,
        links=links,
        images=images,
    )


def read_thread(soup: BeautifulSoup, address: str) -> ThreadForm:
    """Read a page of a thread. A page with no post stops the reader."""
    with known_form(address):
        number, count = _pages(soup)
        rows = soup.select("tr.post")
        places = soup.select("#nav-tree a[href*='/board/']")
        found = ThreadForm(
            title=one(soup, "a.js-thread__link").get_text(strip=True),
            board=(places[-1].get_text(strip=True) or None) if places else None,
            number=number,
            count=count,
            posts=tuple(
                _post(row, address, number, place)
                for place, row in enumerate(rows, start=1)
            ),
        )
    if not found.posts:
        raise form_changed(address, "it has no post")
    return found


def read_board(soup: BeautifulSoup, address: str) -> BoardForm:
    """Read a page of a board. A page with no thread stops the reader."""
    with known_form(address):
        number, count = _pages(soup)
        name = one(soup, "h1").get_text(strip=True)
        threads = tuple(_row(row, name) for row in soup.select("tr.thread"))
    if not threads:
        raise form_changed(address, "it has no thread")
    return BoardForm(name, number, count, threads)


def _row(row: Tag, board_name: str) -> Thread:
    number = str(row["id"]).removeprefix("thread-")
    replies = one(row, "td.replies").get_text(strip=True)
    return Thread(
        site=SITE,
        id=number,
        url=f"{HOME}/thread/{number}",
        title=one(row, "a.js-thread__link").get_text(strip=True),
        author=_name(one(row, "td.created-by")),
        last_post=_time(row, "td.latest abbr.o-timestamp"),
        reply_count=int(replies.replace(",", "")),
        board=board_name,
        first_words=first_words(str(one(row, "td.main").get("title", ""))),
        sticky="sticky" in (row.get("class") or []),
    )
