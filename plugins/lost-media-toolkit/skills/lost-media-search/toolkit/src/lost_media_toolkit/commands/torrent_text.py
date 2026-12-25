"""The plain text of `lmt torrent search`."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from lost_media_toolkit.models.results import count_text
from lost_media_toolkit.models.torrent_files import size_text
from lost_media_toolkit.services.torrent_indexes import MOST_PAGES

if TYPE_CHECKING:
    from lost_media_toolkit.services.torrent_indexes import Answer


def torrent_line(row: dict[str, Any]) -> str:
    """Give one line of the search result, with the parts that the indexes gave."""
    files = ", ".join(row["matched_files"])
    parts = (
        row["infohash"],
        row["name"],
        None if row["size"] is None else size_text(row["size"]),
        None if row["seeders"] is None else count_text(row["seeders"], "seeder"),
        row["date"],
        ", ".join(row["indexes"]),
        files and f"files: {files}",
    )
    return " | ".join(filter(None, parts))


def _count(answer: Answer) -> str:
    count = str(len(answer.rows) or "none")
    return f"{count}, of {answer.total}" if answer.more is True else count


def stopped_lines(answers: list[Answer]) -> list[str]:
    """Give one line for each index whose page 2 or later failed."""
    return [
        f"{answer.index} gave {count_text(len(answer.rows), 'torrent')} "
        f"and then failed: {answer.stopped}"
        for answer in answers
        if answer.stopped is not None
    ]


def more_lines(answers: list[Answer], pages: int) -> list[str]:
    """Tell how to read the torrents that an index has and the command did not read."""
    names = [
        answer.index for answer in answers if answer.more is True and not answer.stopped
    ]
    if not names:
        return []
    larger = f"a larger --pages, up to {MOST_PAGES}, or "
    advice = f"Give {larger if pages < MOST_PAGES else ''}more words."
    return [f"{' and '.join(names)}: there are more torrents. {advice}"]


def index_lines(answers: list[Answer]) -> list[str]:
    """Give one line for the indexes that answered, and one for each other index."""
    good = ", ".join(
        f"{answer.index} ({_count(answer)})"
        for answer in answers
        if answer.error is None
    )
    return [
        *([f"Indexes that answered: {good}."] if good else []),
        *(
            f"{answer.index} {answer.state}: {answer.error} "
            f"Its search page: {answer.link}"
            for answer in answers
            if answer.error is not None
        ),
    ]
