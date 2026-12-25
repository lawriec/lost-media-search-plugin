"""The commands `lmt forum`: the threads of the community sites."""

from dataclasses import asdict
from pathlib import Path
from typing import TypedDict, Unpack

import click

from lost_media_toolkit.client import files, terminal
from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.forum_search import search
from lost_media_toolkit.commands.forum_text import (
    board_line,
    missing_lines,
    thread_line,
    thread_text,
)
from lost_media_toolkit.commands.log_rules import MAIN_BOARDS
from lost_media_toolkit.commands.params import (
    PATH,
    check_period,
    period_options,
    refuse,
)
from lost_media_toolkit.models.clean_text import file_text
from lost_media_toolkit.models.results import Result, count_text
from lost_media_toolkit.models.threads import Span
from lost_media_toolkit.models.timestamps import iso
from lost_media_toolkit.services import community

MOST_THREAD_PAGES = 50
MOST_BOARD_PAGES = 5


@click.group("forum", short_help="Read the threads of the community sites.")
def group() -> None:
    """Read the threads of the community sites, with each post in one form.

    It reads the forum of the Lost Media Wiki (forums.lostmediawiki.com), the
    Discussions of each wiki of Fandom (such as lostmediaarchive.fandom.com/f), and
    Reddit. The address selects the reader, and no other site works.

    A thread of Reddit comes only from old captures in the Wayback Machine. Many
    threads have no capture, and a capture does not have the later comments.

    The terms of these sites forbid automated access, and the risk is the risk of the
    user. So the pace is slow: one request each 10 seconds to the forum, and one each 5
    seconds to a wiki of Fandom. Reddit gets no request.

    Error codes: unknown_site and not_for_this_site (the next step names the other
    way), not_found (a deleted thread can have a capture), no_capture (the archive
    does not have the thread of Reddit), form_changed (the site changed its pages, so
    this is not an empty result) and rate_limited (wait).
    """


class ThreadOptions(TypedDict):
    """The options of `lmt forum thread`."""

    url: str
    page: int
    pages: int
    out: Path | None
    archive: bool


@output.command("forum thread")
@click.argument("url")
@click.option(
    "--page",
    type=click.IntRange(min=1),
    default=1,
    show_default=True,
    metavar="N",
    help="The first page to read.",
)
@click.option(
    "--pages",
    type=click.IntRange(1, MOST_THREAD_PAGES),
    default=MOST_THREAD_PAGES,
    show_default=True,
    metavar="N",
    help="Read at most this number of pages.",
)
@click.option(
    "--out",
    type=PATH,
    metavar="PATH",
    help="Write the text to this file and not to files/.",
)
@click.option(
    "--no-archive",
    "archive",
    flag_value=False,
    default=True,
    help="Read only the live site, and take no page from the Wayback Machine.",
)
def thread(**options: Unpack[ThreadOptions]) -> Result:
    """Write all posts of one thread to one text file.

    URL is the address of the thread, such as
    https://forums.lostmediawiki.com/thread/9440,
    https://lostmediaarchive.fandom.com/f/p/4400000000000090693 or
    https://www.reddit.com/r/lostmedia/comments/1bq1m72. The command reads from the
    first page, also when the address names another page or one comment.

    The file, in path, has each post with its number, author, date, text, links and
    pictures, and each quote apart from the new text. Search it for a name or a year.
    On Reddit, the line of a comment also has the number of the post that it answers.

    A page of the forum has 15 posts, and a page of Fandom has 100 replies. A page of
    the forum that does not open comes from its newest capture in the Wayback Machine:
    archive is then wayback, and timestamp is the time of the capture. Later posts are
    not in it.
    missing_pages has the number, the reason and the code of each page that no source
    gave.

    A thread of Reddit is one page, from its newest capture with comments that at most 5
    tries find. reply_count is the number that Reddit counts, and post_count is the
    number in the file. The address needs the subreddit and the ID, so redd.it does not
    work. --no-archive and a higher --page leave nothing to read, so they give an error.

    A long thread needs time: 15 pages of the forum need more than 2 minutes, and 50
    need more than 8. The file comes at the end, so read a long thread in parts with
    --pages when your shell has a time limit.

    thread has the title, the author, the dates and the count of replies. A field that
    the site or the read pages do not give is null. page_count is the number of pages
    of the thread. more is true when the thread has pages after the ones of this call,
    and --page reads the next ones.
    """
    span = Span(options["page"], options["pages"], options["archive"])
    files.check_out(options["out"])
    reading = community.thread(options["url"], span)
    text = thread_text(reading)
    title = reading.thread.title
    path = files.write_result(
        "forum thread", title, "txt", file_text(text), out=options["out"]
    )
    old = [page for page in reading.pages if page.archive is not None]
    if old:
        terminal.warn(
            f"{count_text(len(old), 'page')} came from the Wayback Machine, so posts "
            "that are newer than the capture are not in the file."
        )
    absent = missing_lines(reading)
    for line in absent:
        terminal.warn(line)
    count = sum(len(page.posts) for page in reading.pages)
    more = span.last < reading.page_count
    read = f"{len(reading.pages)} of {count_text(reading.page_count, 'page')}"
    summary = f"{count_text(count, 'post')} of '{title}', from {read}"
    lines = [f"{summary}.", f"The text: {path}", *absent]
    if more:
        lines.append(f"There is more. Give --page {span.last + 1}.")
    result = Result(
        summary,
        text="\n".join(lines),
        data={
            "thread": asdict(reading.thread),
            "pages": [
                {
                    "number": page.number,
                    "archive": page.archive,
                    "timestamp": page.timestamp,
                    "posts": len(page.posts),
                }
                for page in reading.pages
            ],
            "missing_pages": [asdict(each) for each in reading.missing],
            "page_count": reading.page_count,
            "more": more,
            "post_count": count,
            "path": str(path),
        },
        problem=next(
            (each.code for each in reading.missing if each.code is not None), None
        ),
        files=[path],
        subject=title,
        count=count,
    )
    if reading.failure is not None:
        absent_numbers = [each.number for each in reading.missing]
        first = min(absent_numbers, default=reading.pages[-1].number + 1)
        if reading.has_pages:
            reading.failure.continue_with(f"run the command with --page {first}")
        reading.failure.partial = output.partial("forum thread", result)
        raise reading.failure
    return result


def _next_line(found: community.Listing) -> str | None:
    """Tell how to read the threads that this call does not give."""
    if found.is_cut:
        return "There is more on these pages. Give a larger --limit."
    if found.more and found.failure is None:
        return f"There is more. Give --page {found.pages_read[-1] + 1}."
    return None


class ListOptions(TypedDict):
    """The options of `lmt forum list`."""

    url: str
    words: str | None
    limit: int | None
    since: str | None
    until: str | None
    page: int
    pages: int | None


@output.command("forum list")
@click.argument("url", metavar="[BOARD]", default=MAIN_BOARDS)
@click.option(
    "--words",
    metavar="WORDS",
    help="Keep a thread when its title or its first words hold each of these words. "
    "Capital and small letters are the same.",
)
@click.option(
    "--limit",
    type=click.IntRange(min=1),
    metavar="N",
    help="The most threads.  [default: each thread of the pages]",
)
@period_options
@click.option(
    "--page",
    type=click.IntRange(min=1),
    default=1,
    show_default=True,
    metavar="N",
    help="The first page to read.",
)
@click.option(
    "--pages",
    type=click.IntRange(1, MOST_BOARD_PAGES),
    metavar="N",
    help="Read at most this number of pages.  "
    f"[default: 1, or {MOST_BOARD_PAGES} with --words]",
)
def list_(**options: Unpack[ListOptions]) -> Result:
    """List the threads of one board.

    BOARD is the address of a board of the forum, such as
    https://forums.lostmediawiki.com/board/2/lost-media, or of the Discussions of a
    wiki of Fandom, such as lostmediaarchive.fandom.com/f, also with a category
    (?catId=N). With no BOARD, the command gives the main boards of the forum and
    sends no request. For a wiki of Fandom with no category, boards has its categories.

    threads has title, url, author, created, last_post, reply_count, board,
    first_words and sticky, and lmt forum thread takes the url. A field that the site
    does not give is null: the forum gives no created, and Fandom gives no last_post
    and no sticky.

    The forum gives the last activity first, with 30 threads on a page. Fandom gives
    the newest thread first, with 100 on a page. --from and --to use the date of the
    last post on the forum, and the date of the thread on Fandom.

    --words and the period send no request of their own: they filter the pages that the
    command reads. pages_read has their numbers, and more is true when the board has
    more pages that can agree with the period. So an empty list is no proof that no
    thread exists. lmt forum search finds older threads, and those of Reddit, which
    has no list.
    """
    check_period(options["since"], options["until"])
    words = options["words"] or ""
    pages = options["pages"] or (MOST_BOARD_PAGES if words else 1)
    wanted = community.Filter(
        words, options["since"], options["until"], options["limit"]
    )
    found = community.board(options["url"], Span(options["page"], pages), wanted)
    data = {
        "board": found.board and asdict(found.board),
        "threads": [asdict(each) for each in found.threads],
        "boards": [asdict(each) for each in found.boards],
        "pages_read": found.pages_read,
        "more": found.more,
        "since": wanted.since and iso(wanted.since),
        "until": wanted.until and iso(wanted.until),
    }
    boards = [board_line(each) for each in found.boards]
    if found.board is None:
        names = ("words", "limit", "since", "until", "page", "pages")
        refuse(names, "needs the address of a board")
        summary = f"the {len(boards)} main boards of {MAIN_BOARDS}"
        lines = [f"{summary}:", *boards]
        return Result(summary, text="\n".join(lines), data=data)
    count = count_text(len(found.threads), "thread")
    read = count_text(len(found.pages_read), "page")
    words = f" for '{wanted.words}'" if wanted.words else ""
    summary = f"{count}{words} from {read} of {found.board.name}"
    lines = [f"{summary}{':' if found.threads else '.'}"]
    if boards:
        lines = ["The categories:", *boards, *lines]
    result = Result(
        summary,
        text="\n".join(lines),
        data=data,
        items=[thread_line(each) for each in found.threads],
        items_field="threads",
        last_line=_next_line(found),
        subject=f"{found.board.name} {wanted.words}",
    )
    if found.failure is not None:
        after = found.pages_read[-1] + 1
        found.failure.continue_with(f"run the command with --page {after}")
        found.failure.partial = output.partial("forum list", result)
        raise found.failure
    return result


for each in (search, list_, thread):
    group.add_command(each)
