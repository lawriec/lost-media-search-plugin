"""The commands `lmt torrent search`, `info` and `get`, and their result text."""

from __future__ import annotations

from dataclasses import asdict
from typing import TYPE_CHECKING, Any, TypedDict, Unpack

import click

from lost_media_toolkit.client import terminal
from lost_media_toolkit.commands import output
from lost_media_toolkit.commands.params import (
    INDEXES,
    NAMES,
    PATH,
    SIZE,
    TimeType,
    join,
)
from lost_media_toolkit.commands.torrent_text import (
    index_lines,
    more_lines,
    stopped_lines,
    torrent_line,
)
from lost_media_toolkit.models.errors import (
    NOTHING_SENT,
    InvalidInputError,
    Partial,
    ServiceFailedError,
)
from lost_media_toolkit.models.results import Result, count_text
from lost_media_toolkit.models.torrent_files import Facts, FileRow, size_text
from lost_media_toolkit.services import torrent, torrent_indexes

if TYPE_CHECKING:
    from pathlib import Path

    from lost_media_toolkit.services.torrent import Download

STOP_MESSAGES = {
    "no_metadata": "no metadata arrived in {limit:g} s.",
    "no_peers": "no data arrived in {limit:g} s.",
}
MAGNET_FORM = (
    "Give a hash to `lmt torrent info` in this form: magnet:?xt=urn:btih:<hash>"
)
NO_PROOF = (
    "An empty list does not prove that no torrent exists. Search also with a file "
    "name, with fewer words, and with another form of the title."
)


def file_line(row: FileRow) -> str:
    """Give one line of the file list: the index, the size, the path and the flag."""
    line = f"{row['index']:>5}  {size_text(row['size']):>9}  {row['path']}"
    return f"{line}  [{row['flag']}]" if row["flag"] is not None else line


def scrape_line(answer: dict[str, object]) -> str:
    """Give one line for the scrape answer of one tracker."""
    if "error" in answer:
        return f"Scrape of {answer['tracker']}: {answer['error']}."
    return (
        f"Scrape of {answer['tracker']}: {answer['seeders']} seeders, "
        f"{answer['leechers']} leechers."
    )


def info_text(facts: Facts) -> str:
    """Give the plain text above the file list."""
    lines = [
        (
            f"{facts.name}: {count_text(len(facts.files), 'file')}, "
            f"{size_text(facts.total_size or 0)}, infohash {facts.infohash}."
        ),
        (
            f"Private: {'yes' if facts.private is True else 'no'}. "
            f"Content downloaded: {size_text(facts.downloaded)}."
        ),
        *(f"Tracker: {url}" for url in facts.trackers),
        *(f"Web seed: {url}" for url in facts.web_seeds),
        *(scrape_line(answer) for answer in facts.scrape),
    ]
    if facts.scrape:
        lines.append(
            "A scrape is advice only: only metadata proves that a torrent lives."
        )
    if facts.archive_item is not None:
        lines.append(
            f"This torrent comes from the Internet Archive item {facts.archive_item}. "
            "A scrape of such a torrent says that it is dead, and its direct web "
            "seeds are stale: get the files over HTTP."
        )
    lines.append("index       size  path  [flag]")
    return "\n".join(lines)


class SearchOptions(TypedDict):
    """The options of `lmt torrent search`."""

    words: str
    index: tuple[str, ...]
    pages: int


@output.command("torrent search")
@click.argument("words")
@click.option(
    "--index",
    type=NAMES,
    multiple=True,
    callback=join,
    help="Ask only these indexes.",
)
@click.option(
    "--pages",
    type=click.IntRange(1, torrent_indexes.MOST_PAGES),
    default=1,
    show_default=True,
    metavar="N",
    help="Read at most this number of pages of bitsearch and of filemood.",
)
def search(**options: Unpack[SearchOptions]) -> Result:
    """Search the torrent indexes, and join their results by info hash.

    The command asks web pages and no peer, so no peer sees the IP address of this
    computer. It needs no extra.

    The indexes are piratebay, bt4g, bitsearch, nyaa (Japanese media) and filemood.
    filemood searches the names of the files inside a torrent, and matched_files
    gives at most the first five that match: lmt torrent info gives all files. The
    others search the name of the torrent.
    The first page of an index is 15 to 100 torrents. Only bitsearch and filemood give
    more pages, with 20 torrents each, and each page takes about 5 seconds.

    torrents gives infohash, name, size (in bytes), file_count, seeders, leechers,
    date, indexes, matched_files, torrent_url, pages and magnet.
    A value that no index gives is null.
    size is exact when piratebay has the torrent, and rounded in the other rows.
    date is the oldest day that an index gives for the torrent, and not the date of
    the media.
    seeders is the highest count of the indexes, which is no proof of a live torrent.
    torrent_url is the address of the .torrent file.
    pages gives the page of the torrent in each index.
    Give magnet to lmt torrent info with no change.

    indexes gives the state of each index: ok, empty, refused or failed.
    search_url is its search page for a browser, and reason tells why it refused or
    failed.
    total is the number of torrents that the index says it has. more is true when the
    command did not read them all, and null when the index does not tell.
    When page 2 or later fails, state stays ok, the earlier torrents stay, and reason
    tells the failure.
    The code indexes_failed means that no index answered.
    """
    words = options["words"].strip()
    if not words:
        message = "the search has no words."
        raise InvalidInputError(
            message,
            not_done=NOTHING_SENT,
            next_step="give a title or a file name, for example "
            "`lmt torrent search sintel`.",
            code="no_query",
        )
    answers = torrent_indexes.search(words, options["index"], options["pages"])
    rows = torrent_indexes.join(answers)
    data: dict[str, Any] = {
        "query": words,
        "count": len(rows),
        "torrents": rows,
        "indexes": [answer.as_dict() for answer in answers],
    }
    problems = [answer for answer in answers if answer.error is not None]
    lines = index_lines(answers)
    if len(problems) == len(answers):
        raise torrent_indexes.no_answer(
            answers, Partial(result=data, text="\n".join(lines))
        )
    stopped = stopped_lines(answers)
    for line in [*index_lines(problems), *stopped]:
        terminal.warn(line)
    failures = (answer.error or answer.stopped for answer in answers)
    count = count_text(len(rows), "torrent") if rows else "no torrents"
    summary = f"{count} for '{words}'"
    heading = [
        f"{summary}{':' if rows else '.'}",
        *lines,
        *stopped,
        *more_lines(answers, options["pages"]),
        *([] if rows else [NO_PROOF]),
    ]
    return Result(
        summary=summary,
        text="\n".join(heading),
        data=data,
        items=[torrent_line(row) for row in rows],
        items_field="torrents",
        last_line=MAGNET_FORM if rows else None,
        subject=words,
        problem=next((each.code for each in failures if each is not None), None),
    )


class InfoOptions(TypedDict):
    """The options of `lmt torrent info`."""

    source: str
    timeout: float


class GetOptions(TypedDict):
    """The options of `lmt torrent get`."""

    source: str
    files: tuple[int, ...]
    out: Path
    idle_timeout: float
    max_size: int


@click.group("torrent", short_help="Find a torrent, examine it, or download its files.")
def group() -> None:
    """Find a torrent, examine it, or download selected files with no seeding.

    info and get need the extra torrent, and search works with no extra.
    """


@output.command(
    "torrent info", short_help="Give the file list and the health of a torrent."
)
@click.argument("source", metavar="FILE.torrent|MAGNET")
@click.option(
    "--timeout",
    type=TimeType(least=1),
    default="1:30",
    show_default=True,
    help="Stop when the metadata does not arrive in this time. T is seconds, MM:SS or "
    "HH:MM:SS.",
)
def info(**options: Unpack[InfoOptions]) -> Result:
    """Give the file list and the health of a torrent, with no download of content.

    For an info hash alone, give the magnet link magnet:?xt=urn:btih:HASH.
    The command joins the swarm to get the metadata, so other peers see the IP
    address of this computer.

    files gives the index (from 0), path, size and flag of each file.
    The flags are executable, double extension, archive, unsafe path and pad (a
    file with no content).

    metadata is true for a magnet link when a peer gave the file list, and for a
    .torrent file it is always true.
    The code no_metadata means that no peer gave it in the time of --timeout.
    scrape gives the counts of the trackers, which are advice only.
    private is true when the peers come only from a private tracker.
    archive_item names the Internet Archive item of the torrent: get its files
    over HTTP.
    """
    facts = torrent.examine(options["source"], options["timeout"])
    return Result(
        summary=f"{facts.name}: {count_text(len(facts.files), 'file')}, "
        f"{size_text(facts.total_size or 0)}",
        text=info_text(facts),
        data=asdict(facts),
        items=[file_line(row) for row in facts.files],
        items_field="files",
        subject=facts.name,
    )


def get_data(done: Download) -> dict[str, Any]:
    """Give the result of `lmt torrent get`."""
    attempt, chosen = done.attempt, done.chosen
    rows = [
        {
            "index": index,
            "path": attempt.files[index]["path"],
            "size": attempt.files[index]["size"],
            "done": attempt.progress[index],
        }
        for index in chosen
        if attempt.files
    ]
    wanted = sum(attempt.files[index]["size"] for index in chosen if attempt.files)
    got = sum(attempt.progress[index] for index in chosen if attempt.files)
    return {
        "path": str(done.dest),
        "files": rows,
        "progress": got / wanted if wanted else float(attempt.reason == "complete"),
        "complete": attempt.reason == "complete",
        "attempts": done.attempts,
        "stopped_reason": attempt.reason,
    }


def get_text(done: Download, data: dict[str, object]) -> str:
    """Give one line for each selected file, and the folder."""
    attempt = done.attempt
    lines = [
        f"{'done' if attempt.progress[index] == row['size'] else 'part'}  "
        f"{row['path']} ({size_text(attempt.progress[index])} "
        f"of {size_text(row['size'])})"
        for index in done.chosen
        if attempt.files
        for row in (attempt.files[index],)
    ]
    lines.append(f"Folder: {data['path']}. Attempts: {data['attempts']}.")
    return "\n".join(lines)


@output.command(
    "torrent get", short_help="Download selected files, and stop with no seeding."
)
@click.argument("source", metavar="FILE.torrent|MAGNET")
@click.option(
    "--files",
    type=INDEXES,
    multiple=True,
    callback=join,
    required=True,
    help="The indexes of the files to get, that lmt torrent info gives.",
)
@click.option(
    "--out",
    type=PATH,
    required=True,
    metavar="DIR",
    help="A new folder, or the folder of an earlier attempt for this torrent.",
)
@click.option(
    "--idle-timeout",
    type=TimeType(least=1),
    default="10:00",
    show_default=True,
    help="Stop when no data arrives in this time. T is seconds, MM:SS or HH:MM:SS.",
)
@click.option(
    "--max-size",
    type=SIZE,
    default="10GB",
    show_default=True,
    help="Stop before the download when the files are larger, such as 500MB. A number "
    "with no unit is in GB.",
)
def get(**options: Unpack[GetOptions]) -> Result:
    """Download the selected files of a torrent, and stop with no seeding.

    During the download, the command also uploads to other peers.
    The code too_large means that the files are larger than --max-size, and that
    nothing was downloaded.
    The code no_peers means that no data arrived in the time of --idle-timeout.
    The code invalid_index means that a selected file does not exist, or has the
    flag pad or unsafe path.
    The code use_http means that the torrent comes from the Internet Archive, and
    the message gives the address of each file.
    The folder keeps the state, and the same line with the same --out continues
    the download.
    The file .lmt-torrent.json in the folder keeps the date of each attempt.
    """
    done = torrent.download(
        options["source"],
        options["out"],
        options["files"],
        idle_timeout=options["idle_timeout"],
        max_size=options["max_size"],
    )
    data = get_data(done)
    text = get_text(done, data)
    reason, dest = done.attempt.reason, done.dest
    rows = data["files"]
    saved = [dest / row["path"] for row in rows if row["done"] == row["size"]]
    if reason != "complete":
        raise ServiceFailedError(
            STOP_MESSAGES[reason].format(limit=options["idle_timeout"]),
            not_done=f"the download is not complete: {data['progress']:.0%}. "
            f"The folder {dest} keeps what arrived.",
            next_step="no peers now, try again later with the same --out. "
            "Call the torrent dead only after attempts over 7 days.",
            code=reason,
            partial=Partial(result=data, files=saved, text=text),
        )
    return Result(
        summary=f"{count_text(len(done.chosen), 'file')} complete in {dest}",
        text=text,
        data=data,
        files=saved,
    )


group.add_command(search)
group.add_command(info)
group.add_command(get)
