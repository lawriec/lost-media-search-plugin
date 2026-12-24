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

SITE = "forum"
HOST = "forums.lostmediawiki.com"
HOME = f"https://{HOST}"
POSTS = 15
PAGE = re.compile(r"[?&]page=([0-9]+)")
# The pictures of the forum itself, such as a smiley.
OWN_PICTURES = "storage.proboards.com/forum/images/"
BLOCKS = ("div", "p", "li", "ul", "ol", "blockquote", "h1", "h2", "h3", "tr", "table")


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
    listed = _one(soup, "ul.ui-pagination")
    number = int(_one(listed, "li.state-selected").get_text())
    links = PAGE.findall(" ".join(str(a["href"]) for a in listed.select("a[href]")))
    return number, max([number, *map(int, links)])


def _one(element: Tag, selector: str) -> Tag:
    """Give the first element of a selector, or stop when the page has none."""
    found = element.select_one(selector)
    if found is None:
        raise ValueError(selector)
    return found


def _time(element: Tag, selector: str = "abbr.o-timestamp") -> str:
    return utc(int(str(_one(element, selector)["data-timestamp"])) / 1000)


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


def _text(element: Tag) -> str:
    """Give the text of an element, with the line ends that a person sees."""
    for each in element.find_all("br"):
        each.replace_with("\n")
    for each in element.find_all(BLOCKS):
        each.insert_before("\n")
        each.append("\n")
    lines = (" ".join(line.split()) for line in element.get_text().splitlines())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def _media(element: Tag) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Give the links and the pictures of a text. A video is also a link."""
    links = [str(each["href"]) for each in element.select("a[href]")]
    links += [str(each["src"]) for each in element.select("iframe[src]")]
    images = [str(each["src"]) for each in element.select("img[src]")]
    pictures = [address_of(each) for each in images if OWN_PICTURES not in each]
    return tuple(dict.fromkeys(map(address_of, links))), tuple(dict.fromkeys(pictures))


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
        source = each.get("source")
        links, images = _media(each)
        quotes.append(
            Quote(
                author=name.get_text(strip=True) if name else account or None,
                post_url=address_of(str(source)) if source else None,
                text=_text(each),
                links=links,
                images=images,
            )
        )
    return tuple(reversed(quotes))


def _post(row: Tag, address: str, page: int, place: int) -> Post:
    number = str(row["id"]).removeprefix("post-")
    message = _one(row, "div.message")
    # The word "Attachments:", above the links of the uploaded files.
    for each in message.select(".post_attachments > b"):
        each.extract()
    edited = row.select_one(".edited_by")
    quotes = _quotes(message)
    links, images = _media(message)
    return Post(
        number=(page - 1) * POSTS + place,
        id=number,
        url=f"{address}?page={page}#post-{number}",
        author=_name(_one(row, ".mini-profile")),
        created=_time(row),
        edited=None if edited is None else _time(edited),
        text=_text(message),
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
            title=_one(soup, "a.js-thread__link").get_text(strip=True),
            board=places[-1].get_text(strip=True) if places else None,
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
        name = _one(soup, "h1").get_text(strip=True)
        threads = tuple(_row(row, name) for row in soup.select("tr.thread"))
    if not threads:
        raise form_changed(address, "it has no thread")
    return BoardForm(name, number, count, threads)


def _row(row: Tag, board_name: str) -> Thread:
    number = str(row["id"]).removeprefix("thread-")
    replies = _one(row, "td.replies").get_text(strip=True)
    return Thread(
        site=SITE,
        id=number,
        url=f"{HOME}/thread/{number}",
        title=_one(row, "a.js-thread__link").get_text(strip=True),
        author=_name(_one(row, "td.created-by")),
        last_post=_time(row, "td.latest abbr.o-timestamp"),
        replies=int(replies.replace(",", "")),
        board=board_name,
        first_words=first_words(str(_one(row, "td.main").get("title", ""))),
        sticky="sticky" in (row.get("class") or []),
    )
