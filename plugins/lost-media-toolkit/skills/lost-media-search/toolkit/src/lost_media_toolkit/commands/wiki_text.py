"""The results of `lmt wiki`, and their plain text."""

import re
from pathlib import Path
from typing import Any

from lost_media_toolkit.commands.output import count_text
from lost_media_toolkit.models.results import Result, Shown
from lost_media_toolkit.models.timestamps import iso
from lost_media_toolkit.services.wiki import History, Logs, facts_of
from lost_media_toolkit.services.wiki_api import Found, is_wikimedia
from lost_media_toolkit.services.wiki_pages import Pages

DAY = len("2026-12-23")
# The most rows of one list on stdout. A file has the full lists.
SHOWN = 25
FULL = f"Each list here has at most {SHOWN} rows. The full lists are in"
OPERATOR = re.compile(r"(?<!\w)(?:intitle|insource):", re.IGNORECASE)
LISTS = ("sections", "languages", "external_links")

type Row = dict[str, Any]


def unknown_operator(wiki: str, words: str, found: Found) -> str:
    """Tell that an operator can be the cause of an empty list, or give no text."""
    operator = OPERATOR.search(words)
    if found.rows or found.failure or operator is None or is_wikimedia(wiki):
        return ""
    return (
        f". {wiki} probably does not know `{operator[0].lower()}`, and such a wiki "
        "gives an empty list. Search with no operator"
    )


def found_line(row: Row) -> str:
    """Give one found page: its title, its address, its old title and its snippet."""
    parts = (
        row["title"],
        row["url"],
        f"found as {row['found_as']}" if row["found_as"] else None,
        f"{row['size']} bytes" if row["size"] is not None else None,
        (row["timestamp"] or "")[:DAY],
        row["snippet"],
    )
    return " | ".join(part for part in parts if part)


def revision_line(row: Row) -> str:
    """Give one revision: its number, its time, its size, its user and its comment."""
    change = "" if row["change"] is None else f" ({row['change']:+})"
    user, comment = row["user"] or "a hidden user", row["comment"] or ""
    line = f"{row['revision']} {row['timestamp']} {row['size']}{change} {user}"
    return f"{line}: {comment}" if comment else line


def log_line(row: Row) -> str:
    """Give one entry of a log: its time, its kind, its user and its comment."""
    user, comment = row["user"] or "a hidden user", row["comment"] or ""
    moved = f" to {row['moved_to']}" if row["moved_to"] else ""
    line = f"{row['timestamp']} {row['type']}/{row['action']}{moved} {user}"
    return f"{line}: {comment}" if comment else line


def history_result(wiki: str, asked: History, found: Found) -> Result:
    """Give the result of `lmt wiki history`."""
    is_redirect = facts_of(found.first).get("redirect", False)
    now = ", which is a redirect now" if is_redirect else ""
    count = count_text(len(found.rows), "revision")
    return Result(
        f"{count}{asked.period} of {asked.title}{now}, on {wiki}",
        data={
            "wiki": wiki,
            "title": asked.title,
            "is_redirect": is_redirect,
            "since": asked.period.since and iso(asked.period.since),
            "until": asked.period.until and iso(asked.period.until),
            "revisions": found.rows,
        },
        items=[revision_line(row) for row in found.rows],
        items_field="revisions",
    )


def log_result(wiki: str, asked: Logs, found: Found) -> Result:
    """Give the result of `lmt wiki log`."""
    count = count_text(len(found.rows), "entry")
    return Result(
        f"{count}{asked.period} in the logs for {asked.title}, on {wiki}",
        data={
            "wiki": wiki,
            "title": asked.title,
            "since": asked.period.since and iso(asked.period.since),
            "until": asked.period.until and iso(asked.period.until),
            "entries": found.rows,
        },
        items=[log_line(row) for row in found.rows],
        items_field="entries",
    )


def page_line(row: Row) -> str:
    """Give one page that the command read, or the title of a missing page."""
    if row["missing"]:
        return f"missing: {row['title']}"
    old = row["redirected_from"]
    moved = f" | redirected from {old}" if old else ""
    return f"{row['title']} | {row['url']} | {row['characters']} characters{moved}"


def some(titles: list[str]) -> str:
    """Give titles for one line, and only the number of the others in a long list."""
    more = len(titles) - SHOWN
    return ", ".join(titles[:SHOWN]) + (f" and {more} more" if more > 0 else "")


def many_pages(found: Pages, data: Row) -> Result:
    """Give the result of several pages, the titles with no answer first."""
    left = found.not_read
    lines = [f"not read ({each['code']}): {each['title']}" for each in left]
    lines += [page_line(row) for row in found.rows]
    unread = f", and {count_text(len(left), 'title')} not read" if left else ""
    result = Result(
        f"{count_text(len(found.texts.of), 'page')} of {data['wiki']}{unread}",
        data={**data, "pages": found.rows},
        items=lines,
        items_field="pages",
        count=len(found.texts.of),
    )
    if len(left) > SHOWN:
        short = {"pages": found.rows[:SHOWN], "not_read": left[:SHOWN]}
        result.shown = Shown(lines[:SHOWN], {**data, **short}, FULL)
    return result


def _cut(lines: list[str]) -> list[str]:
    more = len(lines) - SHOWN
    return [*lines[:SHOWN], f"  and {more} more"] if more > 0 else lines


def one_page(row: Row, data: Row) -> Result:
    """Give the result of one page, with the start of each list when one is long."""
    lists = {
        "sections": [
            f"  {each['number']} {'  ' * (each['level'] - 2)}{each['title']}"
            for each in row["sections"]
        ],
        "languages": [
            f"  {each['language']} {each['title']}" for each in row["languages"]
        ],
        "external_links": [f"  {link}" for link in row["external_links"]],
    }
    titles = ("Sections", "Other languages", "External links")
    heading = page_line(row)

    def text(*, full: bool) -> list[str]:
        lines = [heading]
        for title, body in zip(titles, lists.values(), strict=True):
            if body:
                lines += [f"{title} ({len(body)}):", *(body if full else _cut(body))]
        return lines

    result = Result(
        f"the page {row['title']} of {data['wiki']}",
        text="\n".join(text(full=True)),
        data={**data, "pages": [row]},
        items_field="pages",
        subject=row["title"],
    )
    if any(len(body) > SHOWN for body in lists.values()):
        short = {**row, **{name: row[name][:SHOWN] for name in LISTS}}
        result.shown = Shown(text(full=False), {**data, "pages": [short]}, FULL)
    return result


def item_result(name: str, found: Row) -> Result:
    """Give the result of `lmt wiki item`: the item, or the items that can fit."""
    if found["id"] is None:
        lines = [
            f"{each['id']} {each['label']} | {each['description']}"
            for each in found["matches"]
        ]
        count = count_text(len(lines), "possible item")
        summary = f"no item for the title {name}, and {count} for the name"
        text = "\n".join([f"{summary}{':' if lines else '.'}", *lines])
        return Result(summary, text=text, data=found, subject=name, count=len(lines))
    summary = f"{found['id']} {found['label']}: {found['description']}"
    forms: dict[str, list[str]] = {}
    for each in found["names"]:
        forms.setdefault(each["value"], []).append(each["language"])
    names = [f"  {value} ({', '.join(dict.fromkeys(forms[value]))})" for value in forms]
    ids = [
        f"  {each['property']} {each['name']}: {each['value']}"
        for each in found["external_ids"]
    ]
    heading = [summary, found["url"]]

    def text_of(names: list[str], ids: list[str]) -> list[str]:
        counts = f"Names ({len(forms)}):", f"IDs ({len(found['external_ids'])}):"
        return [*heading, counts[0], *names, counts[1], *ids]

    result = Result(
        summary,
        text="\n".join(text_of(names, ids)),
        data=found,
        items_field="external_ids",
        subject=name,
        count=1,
    )
    if len(names) > SHOWN or len(ids) > SHOWN:
        firsts = {each["value"]: each for each in reversed(found["names"])}
        short = {
            "names": [firsts[value] for value in list(forms)[:SHOWN]],
            "external_ids": found["external_ids"][:SHOWN],
        }
        result.shown = Shown(text_of(_cut(names), _cut(ids)), {**found, **short}, FULL)
    return result


def add_path(result: Result, path: Path | None) -> None:
    """Add the file with the text to each form of the result."""
    line = "no text" if path is None else f"The text: {path}"
    result.files = [] if path is None else [path]
    heading, *rest = (result.text or result.summary).splitlines()
    result.text = "\n".join([heading, line, *rest])
    result.data = {**(result.data or {}), "path": path and str(path)}
    if result.shown is not None:
        result.shown.data["path"] = path and str(path)
        if result.items is None:
            result.shown.lines.insert(1, line)
