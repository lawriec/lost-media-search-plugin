"""The Discussions of a wiki of Fandom: the threads of a board, and one thread."""

import math
import re
from dataclasses import replace
from typing import Any

import httpx

from lost_media_toolkit.client import http, terminal
from lost_media_toolkit.models.errors import (
    NOTHING_SENT,
    InvalidInputError,
    ToolkitError,
)
from lost_media_toolkit.models.threads import (
    Board,
    BoardPage,
    Post,
    Span,
    Thread,
    ThreadPage,
    ThreadReading,
    after_the_end,
    first_words,
    form_changed,
    known_form,
    not_found,
    utc,
)
from lost_media_toolkit.services import fandom_api

SITE = "fandom"
ARCHIVE = "lostmediaarchive.fandom.com"
PAGE = 100
THREADS = "DiscussionThread"
FORUMS = "DiscussionForum"
LANGUAGE = r"(?P<wiki>(?:/[a-z]{2,3}(?:-[a-z]+)*)?)"
THREAD = re.compile(rf"{LANGUAGE}/[df]/p/(?P<id>[0-9]+)(?:/.*)?")
BOARD = re.compile(rf"{LANGUAGE}(?:/f)?/?")

type Data = dict[str, Any]


def is_site(host: str) -> bool:
    """Tell if this reader reads a host."""
    return fandom_api.is_fandom(host)


def thread_url(url: httpx.URL) -> str | None:
    """Give the address of a thread, or None for another page of the wiki."""
    parts = THREAD.fullmatch(url.path)
    if parts is None:
        return None
    return f"https://{url.host}{parts['wiki']}/f/p/{parts['id']}"


def _part(url: httpx.URL, form: re.Pattern[str], example: str) -> re.Match[str]:
    """Give the parts of an address, or stop when it has another form."""
    found = form.fullmatch(url.path)
    if found is not None:
        return found
    message = f"{url} is not the address that this command needs."
    raise InvalidInputError(
        message,
        not_done=NOTHING_SENT,
        next_step=f"give an address such as https://{url.host}{example}.",
        code="invalid_input",
    )


def _thread(base: str, data: Data) -> Thread:
    """Give the facts of a thread, which have one form in each answer."""
    return Thread(
        site=SITE,
        id=data["id"],
        url=f"{base}/f/p/{data['id']}",
        title=data["title"] or "",
        author=data["createdBy"]["name"],
        created=utc(data["creationDate"]["epochSecond"]),
        reply_count=data["postCount"],
        board=data["forumName"] or None,
    )


def _board(base: str, data: Data) -> Board:
    return Board(
        site=SITE,
        id=data["id"],
        url=f"{base}/f?catId={data['id']}",
        name=data["name"],
        thread_count=data["threadCount"],
    )


def board(
    client: http.Client, url: httpx.URL, number: int, *, size: int = PAGE
) -> BoardPage:
    """Read one page of a category, or of all categories, the newest thread first."""
    parts = _part(url, BOARD, example="/f")
    base = f"https://{url.host}{parts['wiki']}"
    params = {"limit": str(size), "page": str(number - 1), "sortKey": "creation_date"}
    category = url.params.get("catId")
    if category is None:
        data, asked = fandom_api.ask(client, base, THREADS, "getThreads", **params)
        address = f"{base}/f"
        missing = "the wiki has no Discussions."
    else:
        params["forumId"] = category
        data, asked = fandom_api.ask(client, base, FORUMS, "getForum", **params)
        address = f"{base}/f?catId={category}"
        missing = "the wiki has no category with this number."
    if data is None:
        raise not_found(address, missing, captures=False)
    with known_form(asked, fandom_api.NEXT_STEP):
        parts_of = data["_embedded"]
        name = "threads" if category is None else "doc:threads"
        # A page after the last one does not have the list.
        rows = parts_of.get(name, []) if number > 1 else parts_of[name]
        threads = tuple(_row(base, each) for each in rows)
        count = data["threadCount"]
        found = BoardPage(
            board=_board(base, data)
            if category is not None
            else Board(SITE, None, address, "all categories", count),
            threads=threads,
            boards=()
            if category is not None
            else tuple(
                _board(base, each)
                for each in parts_of["forums"]
                if each["allowsThreads"]
            ),
            more="next" in data["_links"],
        )
    if count > 0 and number == 1 and not threads:
        raise form_changed(
            asked,
            f"it has no thread, and the wiki counts {count}",
            fandom_api.NEXT_STEP,
        )
    # The wiki also counts hidden threads, so a page before the last one can be empty.
    if number > 1 and not threads and (number - 1) * size >= count:
        raise after_the_end(address, number, max(1, math.ceil(count / size)))
    return found


def _row(base: str, data: Data) -> Thread:
    """Give a thread of a list, with the start of its first post."""
    facts = _thread(base, data)
    [attachments] = data["_embedded"]["attachments"]
    text = fandom_api.content(facts.url, data, attachments).text
    return replace(facts, first_words=first_words(text))


def _post(address: str, data: Data) -> Post:
    [attachments] = data["_embedded"]["attachments"]
    removed = data["isDeleted"] or data["isContentSuppressed"]
    created = data["creationDate"]["epochSecond"]
    # `modificationDate` also changes with no edit of the text, for example at a vote.
    revised = data["_embedded"]["latestRevision"][0]["creationDate"]["epochSecond"]
    is_first = data["position"] == 1
    post = Post(
        number=data["position"],
        id=data["id"],
        url=address if is_first else f"{address}/r/{data['id']}",
        author=data["createdBy"]["name"],
        created=utc(created),
        edited=utc(revised) if revised > created else None,
        removed=removed,
    )
    if removed:
        return post
    found = fandom_api.content(address, data, attachments)
    links, images = tuple(found.links), tuple(found.images)
    return replace(post, text=found.text, links=links, images=images)


def _replies(
    client: http.Client, base: str, number: str, after: str | None
) -> tuple[Data, list[Post]]:
    """Give one part of a thread: its facts, and its posts in their order.

    The service gives a link to the next part only in some answers, so the ID of the
    newest post of the part before is the start of the next one.
    """
    address = f"{base}/f/p/{number}"
    params = {
        "threadId": number,
        "responseGroup": "full",
        "limit": str(PAGE),
        "sortDirection": "ascending",
    }
    if after is not None:
        params["pivot"] = after
    data, asked = fandom_api.ask(client, base, THREADS, "getThread", **params)
    if data is None:
        raise not_found(
            address, "the wiki has no thread with this number.", captures=False
        )
    with known_form(asked, fandom_api.NEXT_STEP):
        parts = data["_embedded"]
        first = parts["firstPost"] if after is None else []
        replies = parts.get("doc:posts", [])
        posts = sorted(
            (_post(address, each) for each in [*first, *replies]),
            key=lambda post: post.number,
        )
        _thread(base, data)
    if after is None and not posts:
        raise form_changed(asked, "it has no post", fandom_api.NEXT_STEP)
    return data, posts


def thread(client: http.Client, url: httpx.URL, span: Span) -> ThreadReading:
    """Read the pages of a thread, each one with 100 replies.

    A page starts after the last post of the page before, so the reader also reads the
    pages before the first one that the user wants. The Wayback Machine has no posts of
    the Discussions, so a page has no second source.
    """
    parts = _part(url, THREAD, example="/f/p/<number>")
    base = f"https://{url.host}{parts['wiki']}"
    data, posts = _replies(client, base, parts["id"], None)
    facts = _thread(base, data)
    total = data["postCount"]
    reading = ThreadReading(facts, max(math.ceil(total / PAGE), 1))
    number, read = 1, len(posts) - 1
    while True:
        if number >= span.first:
            reading.pages.append(ThreadPage(number, tuple(posts)))
        is_all = read >= total
        if is_all or number == span.last:
            break
        try:
            _data, posts = _replies(client, base, parts["id"], posts[-1].id)
        except ToolkitError as error:
            if not reading.pages:
                raise
            reading.stop(number + 1, span.last, error)
            return reading
        if not posts:
            is_all = True
            break
        number += 1
        read += len(posts)
    if not reading.pages:
        raise after_the_end(facts.url, span.first, number)
    if is_all:
        _end(reading, number, read)
    elif len(posts) >= PAGE:
        reading.page_count = max(reading.page_count, number + 1)
    return reading


def _end(reading: ThreadReading, number: int, read: int) -> None:
    """Add the facts that only the last page gives."""
    reading.page_count = number
    last = reading.pages[-1].posts[-1].created
    reading.thread = replace(reading.thread, last_post=last)
    total = reading.thread.reply_count or 0
    if read == 0 and total > PAGE:
        raise form_changed(
            reading.thread.url,
            f"it has no reply, and counts {total}",
            fandom_api.NEXT_STEP,
        )
    if read < total:
        terminal.warn(
            f"the wiki counts {total} replies and gave {read}. It leaves out a removed "
            "one. When it gave none, the site can also have a new form."
        )
