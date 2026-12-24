"""The plain text of the results of `lmt archive`."""

from lost_media_toolkit.commands.output import count_text
from lost_media_toolkit.models.captures import (
    COMMON_CRAWL,
    COUNT_NAMES,
    TITLES,
    WAYBACK,
    Answer,
    Capture,
    Counts,
    Question,
)
from lost_media_toolkit.models.timestamps import iso
from lost_media_toolkit.services.page_changes import KINDS, Changes

SHOWN_VALUES = 20
STATES = {
    "complete": "complete",
    "more": "there is more",
    "stopped": "stopped before the end",
    "failed": "failed",
    "excluded": "the archive hides this site",
    "not_asked": "not asked",
}
REASONS = {
    "later": "for a later part",
    "too_large": "too large",
    "refused": "refused",
    "failed": "failed",
    "no_language": "with no language field",
}
PLURALS = {"mime": "types", "status": "statuses"}


def capture_data(row: Capture) -> dict[str, object]:
    """Give the fields of one capture for the JSON result."""
    return {**row.as_data(), "timestamp": iso(row.timestamp)}


def counts_data(counts: Counts, most: int | None) -> dict[str, object]:
    """Give the counts of one archive for the JSON result."""
    first, last = counts.first, counts.last
    edges = {"first": first and iso(first), "last": last and iso(last)}
    return {**counts.as_data(most), **edges}


def subject(question: Question) -> str:
    """Give the address with the match type and the period."""
    parts = [question.url]
    if question.match != "exact":
        parts.append(f"with --match {question.match}")
    if question.since is not None:
        parts.append(f"from {iso(question.since)}")
    if question.until is not None:
        parts.append(f"to {iso(question.until)}")
    return " ".join(parts)


def _crawls(answer: Answer) -> str:
    read, not_read = answer.crawls_read or [], answer.crawls_not_read or []
    parts = [f"{len(read)} read"]
    if read:
        years = sorted({crawl["id"].removeprefix("CC-MAIN-")[:4] for crawl in read})
        parts[0] += f" ({years[0]} to {years[-1]})" if years[1:] else f" ({years[0]})"
    for reason, text in REASONS.items():
        number = sum(crawl["reason"] == reason for crawl in not_read)
        if number:
            parts.append(f"{number} {text}")
    return ", ".join(parts)


def archive_line(name: str, answer: Answer, *, earlier: bool = False) -> str:
    """Give the line of one archive: its count, its state and its crawls."""
    if earlier:
        return f"{TITLES[name]}: an earlier part finished it."
    if answer.state == "not_asked":
        return f"{TITLES[name]}: not asked."
    line = (
        f"{TITLES[name]}: {count_text(answer.count, 'capture')}, {STATES[answer.state]}"
    )
    if answer.crawls_read is not None:
        line = f"{line}. Crawls: {_crawls(answer)}"
    return f"{line}."


def archive_lines(
    answers: dict[str, Answer], earlier: frozenset[str] = frozenset()
) -> list[str]:
    """Give one line for each archive."""
    return [
        archive_line(name, answer, earlier=name in earlier)
        for name, answer in answers.items()
    ]


def next_part(kind: str, key: str | None) -> list[str]:
    """Give the line with the command for the next part, when there is one."""
    return [] if key is None else [f"Next part: lmt archive {kind} --resume {key}"]


def capture_line(row: Capture) -> str:
    """Give one line of a list: time, archive, status, type and address."""
    crawl = row.extra.get("crawl")
    name = row.archive if crawl is None else f"{row.archive}:{crawl}"
    kind = f"{row.status or '-'} {row.mime or '-'}"
    return f"{iso(row.timestamp)} {name} {kind} {row.url}"


def counts_lines(name: str, counts: Counts) -> list[str]:
    """Give the counts of one archive, with the largest values of each count."""
    if counts.first is None or counts.last is None:
        return []
    head = (
        f"{TITLES[name]}: {count_text(counts.captures, 'capture')} of "
        f"{count_text(len(counts.addresses), 'address')}, "
        f"from {iso(counts.first)} to {iso(counts.last)}."
    )
    lines = [head]
    if name == COMMON_CRAWL:
        lines.append("  These counts are only for the crawls that the command read.")
    for kind in COUNT_NAMES:
        values = counts.values[kind]
        if name == WAYBACK and kind == "language":
            continue
        largest = values.most_common(SHOWN_VALUES)
        shown = sorted(values.items()) if kind == "year" else largest
        left = len(values) - len(shown)
        text = ", ".join(f"{value} ({number})" for value, number in shown)
        more = f", and {left} more" if left else ""
        lines.append(f"  {PLURALS.get(kind, f'{kind}s')}: {text or 'none'}{more}")
    return lines


def changes_lines(changes: Changes) -> list[str]:
    """Give the counts of a comparison, then the lines of each version."""
    head = (
        f"{count_text(changes.captures, 'capture')} with status 200 of "
        f"{subject(changes.question)}, with "
        f"{count_text(changes.different_digests, 'different digest')}."
    )
    lines = [head, *archive_lines(changes.answers)]
    if changes.compared:
        lines.append(
            f"{changes.compared} compared, {changes.left_out} left out, "
            f"{changes.no_difference} with no difference."
        )
    if changes.longest_gap is not None:
        gap = changes.longest_gap
        lines.append(
            "The longest time with captures that are left out: "
            f"--from {gap['since']} --to {gap['until']}"
        )
    for version in changes.versions:
        crawl = f":{version['crawl']}" if version["crawl"] else ""
        lines.append(f"{version['timestamp']} {version['archive']}{crawl}")
        for kind in KINDS:
            found = version[kind]
            if found and found["count"]:
                lines.append(f"  {kind.replace('_', ' ')}: {found['count']}")
                lines += [f"    {example}" for example in found["examples"]]
        lines += [
            f"  {label}: {version[name]}"
            for label, name in (("file", "path"), ("full difference", "diff_path"))
            if version[name] is not None
        ]
    return lines
