"""The plain text of `lmt forum`: the file of a thread, and the lines of a list."""

from collections.abc import Iterator

from lost_media_toolkit.models.results import count_text
from lost_media_toolkit.models.threads import (
    Board,
    Post,
    Quote,
    Thread,
    ThreadPage,
    ThreadReading,
)

# The site gives no name, for example for an account that is gone.
NO_NAME = "no name"


def _quote_lines(quote: Quote) -> Iterator[str]:
    source = f" ({quote.post_url})" if quote.post_url else ""
    yield f"> {quote.author or 'somebody'} wrote{source}:"
    yield from (f"> {line}".rstrip() for line in quote.text.splitlines())
    yield from (f"> {line}" for line in _address_lines(quote))
    yield ""


def _address_lines(part: Post | Quote) -> Iterator[str]:
    for name, addresses in (("Links", part.links), ("Pictures", part.images)):
        if addresses:
            yield f"{name}:"
            yield from (f"- {each}" for each in addresses)


def _post_lines(post: Post) -> Iterator[str]:
    edited = f" | edited {post.edited}" if post.edited else ""
    answers = f" | reply to #{post.reply_to}" if post.reply_to else ""
    head = f"--- #{post.number} | {post.author or NO_NAME} | {post.created}"
    yield f"{head}{edited}{answers}"
    yield post.url
    yield ""
    if post.removed:
        yield "[The site removed this post.]"
    for quote in post.quotes:
        yield from _quote_lines(quote)
    yield from post.text.splitlines()
    yield from _address_lines(post)
    yield ""


def _page_lines(page: ThreadPage) -> Iterator[str]:
    source = "live"
    if page.archive is not None:
        source = f"a capture of the Wayback Machine from {page.timestamp}"
    yield f"===== page {page.number}, {source} ====="
    yield ""
    for post in page.posts:
        yield from _post_lines(post)


def thread_text(reading: ThreadReading) -> str:
    """Give the text file of a thread, with each post and each missing page."""
    thread = reading.thread
    lines = [thread.title, thread.url]
    if thread.board:
        lines.append(f"Board: {thread.board}")
    lines.append(f"The thread has {count_text(reading.page_count, 'page')}.")
    lines += missing_lines(reading)
    lines.append("")
    parts = {page.number: "\n".join(_page_lines(page)) for page in reading.pages}
    for each in reading.missing:
        parts[each.number] = f"===== page {each.number} is missing =====\n"
    lines += [parts[number] for number in sorted(parts)]
    return "\n".join(lines) + "\n"


def missing_lines(reading: ThreadReading) -> list[str]:
    """Give one line for each page that no source gave."""
    return [f"Page {each.number} is missing: {each.reason}" for each in reading.missing]


def thread_line(thread: Thread) -> str:
    """Give one thread of a list: its title, its address, its facts and its start."""
    count = thread.reply_count
    replies = None if count is None else count_text(count, "reply")
    parts = (
        f"{'[fixed] ' if thread.sticky else ''}{thread.title}",
        thread.url,
        thread.author,
        thread.created and f"started {thread.created}",
        thread.last_post and f"last post {thread.last_post}",
        replies,
        thread.first_words,
    )
    return " | ".join(part for part in parts if part)


def board_line(board: Board) -> str:
    """Give one board of a site: its name, its address and its count of threads."""
    count = board.thread_count
    threads = None if count is None else count_text(count, "thread")
    return " | ".join(part for part in (board.name, board.url, threads) if part)
