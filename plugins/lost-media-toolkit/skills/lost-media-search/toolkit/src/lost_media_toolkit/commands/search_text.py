"""The plain text of a found page, and the warning for dates, for the paid searches."""

from lost_media_toolkit.client import terminal
from lost_media_toolkit.commands.search_options import DATES, has_period
from lost_media_toolkit.models.search import Query, Row
from lost_media_toolkit.models.timestamps import clock

SHORT_SNIPPET = 300
DATE_CHARACTERS = len("2026-12-21")
# The option for each date operator, which the service does not document in a query.
IN_ITS_PLACE = {"before": "--to", "after": "--from"}
NO_PROOF = (
    "The service gives no reason, so an empty list does not prove that no page exists."
)


def warn_of_dates(query: Query) -> None:
    """Give the warnings for a date filter."""
    for operator in sorted(query.operators & DATES):
        terminal.warn(
            f"the search service does not document {operator}: in a query, so it can "
            f"stop working with no sign. Use {IN_ITS_PLACE[operator]} in its place, "
            "which also includes the day that you give."
        )
    if has_period(query):
        terminal.warn(
            "a date filter can remove pages with no known date, and the media can "
            "have another date than its page. Search also with no date."
        )


def short_fields(row: Row) -> dict[str, object]:
    """Give the fields of a row with a snippet that is not too long for stdout."""
    fields = row.as_dict()
    if row.snippet is not None and "snippet" in fields:
        fields["snippet"] = _cut(row.snippet)
    return fields


def _cut(snippet: str) -> str:
    if len(snippet) <= SHORT_SNIPPET:
        return snippet
    return f"{snippet[: SHORT_SNIPPET - 1].rstrip()}…"


def row_line(row: Row, *, full: bool) -> str:
    """Give one found page as a line, with its full snippet or the start of it."""
    snippet = " ".join((row.snippet or "").split())
    duration = row.facts.get("duration")
    parts = (
        " ".join(row.title.split()),
        row.url,
        (row.date or "")[:DATE_CHARACTERS],
        clock(duration) if isinstance(duration, float) else None,
        row.facts.get("channel"),
        snippet if full else _cut(snippet),
    )
    return " | ".join(str(part) for part in parts if part)
