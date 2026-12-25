"""The commands `lmt archive`: the captures of a page in the two web archives."""

import json
from typing import Unpack

import click

from lost_media_toolkit.client import files, http, terminal
from lost_media_toolkit.commands import archive_text, output
from lost_media_toolkit.commands.archive_options import (
    CRAWL,
    FILTERS,
    IN,
    LANGUAGE,
    MAX_CRAWLS,
    RESUME,
    ChangesOptions,
    GetOptions,
    ListOptions,
    refuse_pattern,
    selected_archives,
    start_of,
    with_options,
)
from lost_media_toolkit.commands.params import CAPTURE_TIME, PATH, period_options
from lost_media_toolkit.models.captures import (
    TITLES,
    WAYBACK,
    Answer,
    Question,
    problem_of,
)
from lost_media_toolkit.models.clean_text import file_text
from lost_media_toolkit.models.results import Result, count_text
from lost_media_toolkit.models.timestamps import LATEST, iso
from lost_media_toolkit.services import archived_page, archives, crawls, page_changes

DAY = len("2026-12-24")
DEFAULT_LIMIT = 1000
DEFAULT_VERSIONS = 12
ONE_PAGE = "give the URL of one page. `lmt archive list` finds the pages."


@click.group("archive", short_help="Find old copies of pages in the two web archives.")
def group() -> None:
    """Search the Wayback Machine and Common Crawl for old copies of pages.

    Give URL with no http:// and no www. TS is a year, a month, a day or a time in
    UTC, such as 2003, 2003-06, 2003-06-01 or 2003-06-01T12:30:00Z. It can also have
    digits only. A timestamp of the result has this form, so you can give it to --at.

    In the result, archives gives the state of each archive: complete, more (a limit
    stopped the read, or a crawl is too large or damaged), stopped (it refused after
    some captures), failed, excluded (the Wayback Machine hides the site) or not_asked.
    crawls_read and crawls_not_read name the crawls of Common Crawl. A crawl that the
    command did not read has a reason: later, too_large, refused, failed or
    no_language.

    Error codes: site_excluded (use --in commoncrawl), too_large (give a narrower
    path), rate_limited (wait, then use resume_key), resume_not_found,
    each_crawl_failed and each_archive_failed (try again later). No capture is not an
    error.
    """


def _data(question: Question, answers: dict[str, Answer]) -> dict[str, object]:
    return {
        "url": question.url,
        "match": question.match,
        "since": question.since and iso(question.since),
        "until": question.until and iso(question.until),
        "archives": {name: answer.as_data() for name, answer in answers.items()},
    }


def _warn_limits(answers: dict[str, Answer], advice: str) -> str:
    """Warn for each archive that a limit stopped, and give a text for the summary.

    The text names each archive that did not do its full work.
    """
    stopped = [
        TITLES[name]
        for name, answer in answers.items()
        if answer.state == "more" and answer.place is not None
    ]
    if stopped:
        names = " and ".join(stopped)
        terminal.warn(
            f"a limit stopped the read of {names}, so there is more. {advice}"
        )
    return "".join(
        f". {TITLES[name]}: {archive_text.STATES[answer.state]}"
        for name, answer in answers.items()
        if answer.state not in {"complete", "not_asked"}
    )


def _read(start: archives.Start, max_crawls: int | None) -> archives.Part:
    """Read one part, or stop with the error of a part that gave nothing."""
    part = archives.read_part(start, max_crawls)
    if part.failure is not None and part.resume_key is None:
        raise part.failure
    return part


def _finish(kind: archives.Kind, part: archives.Part, result: Result) -> Result:
    """Give the result, or stop with the error of the archive and the partial result."""
    if part.failure is None:
        return result
    part.failure.partial = output.partial(f"archive {kind}", result)
    part.failure.continue_with(f"run `lmt archive {kind} --resume {part.resume_key}`")
    raise part.failure


@output.command("archive list")
@click.argument("url", required=False)
@with_options(
    IN,
    *FILTERS,
    click.option(
        "--limit",
        type=click.IntRange(min=1),
        metavar="N",
        help=f"The most captures of each archive.  [default: {DEFAULT_LIMIT}]",
    ),
    CRAWL,
    LANGUAGE,
    MAX_CRAWLS,
    RESUME,
)
def list_captures(limit: int | None, **options: Unpack[ListOptions]) -> Result:
    """List the captures of a page or a site in the two archives.

    The result tells for each archive if it is complete, and which crawls of
    Common Crawl the command read. When a limit stopped the read, it gives the
    command for the next part.

    Each capture has archive, timestamp, url, mime, status, digest and record_size.
    The Wayback Machine adds playback_url. Common Crawl adds crawl, filename, offset,
    mime_detected, languages, charset, redirect, truncated and record_id. The mime
    warc/revisit means that the content did not change. --json also gives resume_key.
    """
    start = start_of("list", options, limit or DEFAULT_LIMIT)
    if options["resume"] is not None and limit is not None:
        start.limit = limit
    part = _read(start, options["max_crawls"])
    question = part.question
    more = _warn_limits(part.answers, f"Give --resume {part.resume_key}.")
    count = count_text(len(part.rows), "capture")
    summary = f"{count} of {archive_text.subject(question)}"
    heading = [
        f"{summary}.",
        *archive_text.archive_lines(part.answers, part.earlier),
        *archive_text.next_part("list", part.resume_key),
    ]
    result = Result(
        f"{summary}{more}",
        text="\n".join(heading),
        data={
            **_data(question, part.answers),
            "count": len(part.rows),
            "captures": [archive_text.capture_data(row) for row in part.rows],
            "resume_key": part.resume_key,
        },
        items=[archive_text.capture_line(row) for row in part.rows],
        items_field="captures",
        subject=question.url,
        problem=problem_of(part.answers),
    )
    return _finish("list", part, result)


@output.command("archive summary")
@click.argument("url", required=False)
@with_options(IN, *FILTERS, CRAWL, LANGUAGE, MAX_CRAWLS, RESUME)
def summary(**options: Unpack[ListOptions]) -> Result:
    """Count what the two archives have of a site or a folder.

    The counts are the paths, the statuses, the types, the years, the extensions
    and the languages. To see the next level of the paths, give a path as the URL.
    A file holds all values, and the result holds the largest ones. With no period,
    the years of Common Crawl are a sample of one crawl for each year.
    """
    start = start_of("summary", options, None)
    files.check_out(None)
    part = _read(start, options["max_crawls"])
    question = part.question
    more = _warn_limits(part.answers, f"Give --resume {part.resume_key}.")
    data = _data(question, part.answers)
    full = {name: _counts(name, part, None) for name in part.counts}
    path = files.write_result(
        "archive summary",
        question.url,
        "json",
        file_text(json.dumps({**data, "counts": full}, ensure_ascii=False, indent=2)),
    )
    total = sum(counts.captures for counts in part.counts.values())
    text = f"{count_text(total, 'capture')} of {archive_text.subject(question)}"
    lines = [
        f"{text}.",
        *archive_text.archive_lines(part.answers),
        *archive_text.next_part("summary", part.resume_key),
        *(
            line
            for name, counts in part.counts.items()
            for line in archive_text.counts_lines(name, counts)
        ),
        f"All values are in {path}.",
    ]
    result = Result(
        f"{text}{more}",
        text="\n".join(lines),
        data={
            **data,
            "counts": {
                name: _counts(name, part, archive_text.SHOWN_VALUES)
                for name in part.counts
            },
            "path": str(path),
            "resume_key": part.resume_key,
        },
        files=[path],
        subject=question.url,
        whole=True,
        count=total,
        problem=problem_of(part.answers),
    )
    return _finish("summary", part, result)


def _counts(name: str, part: archives.Part, most: int | None) -> dict[str, object]:
    data = archive_text.counts_data(part.counts[name], most)
    if name == WAYBACK:
        data["by_language"] = None
    return data


@output.command(
    "archive changes", short_help="Tell which links and which text of a page changed."
)
@click.argument("url")
@with_options(
    IN,
    period_options,
    click.option(
        "--limit",
        type=click.IntRange(min=2),
        default=DEFAULT_VERSIONS,
        show_default=True,
        metavar="N",
        help="The most captures to compare.",
    ),
    CRAWL,
    MAX_CRAWLS,
)
def changes(**options: Unpack[ChangesOptions]) -> Result:
    """Tell how a page changed: which links and which text came and went.

    The command compares some captures with status 200 over the period, each one
    with the capture before. It keeps each capture and each full difference in
    files/. For more detail, give a shorter period.

    Each version has links_added, links_removed, lines_added and lines_removed, and
    diff_path names the file with the full difference. longest_gap is the longest
    period with captures that the command left out.
    """
    refuse_pattern(options["url"], ONE_PAGE)
    question = Question(
        options["url"],
        since=options.get("since"),
        until=options.get("until"),
        crawls=options["crawl"],
    )
    files.check_out(None)
    found = page_changes.changes_of(
        question, selected_archives(options), options["limit"], options["max_crawls"]
    )
    if found.failure is not None:
        raise found.failure
    more = _warn_limits(found.answers, "Give a shorter period with --from and --to.")
    count = count_text(len(found.versions), "version")
    return Result(
        f"{count} of {archive_text.subject(question)}{more}",
        text="\n".join(archive_text.changes_lines(found)),
        data={
            **_data(question, found.answers),
            "captures": found.captures,
            "different_digests": found.different_digests,
            "compared": found.compared,
            "left_out": found.left_out,
            "no_difference": found.no_difference,
            "longest_gap": found.longest_gap,
            "versions": found.versions,
        },
        files=found.files,
        subject=question.url,
        items_field="versions",
        problem=problem_of(found.answers),
    )


@output.command("archive get")
@click.argument("url")
@with_options(
    click.option(
        "--at",
        type=CAPTURE_TIME,
        default=LATEST,
        show_default=True,
        metavar="TS|latest",
        help="Get the capture nearest to this time, or the newest one.",
    ),
    IN,
    CRAWL,
    click.option(
        "--text",
        is_flag=True,
        help="Also write the text of the page to a file. The text has no links: "
        "`lmt text` gives them for the saved page.",
    ),
    click.option(
        "--out",
        type=PATH,
        metavar="PATH",
        help="Write the capture to this file and not to files/.",
    ),
)
def get(**options: Unpack[GetOptions]) -> Result:
    """Write the original bytes of one capture to a file.

    The command asks Common Crawl only when the Wayback Machine has no capture in
    the period of --at, hides the site or fails. A warning gives the distance when
    the capture is not from the time that you asked for.

    For a redirect capture, a warning names the target. In the Wayback Machine, the
    command gets the capture of the target. truncated is true when the archive has
    only the start of the file. With no capture, path is null.
    """
    url, at = options["url"], options["at"]
    requested = at if at == LATEST else iso(at)
    refuse_pattern(url, ONE_PAGE)
    got, answers = archived_page.get(
        archived_page.Target(url, options["out"], options["text"]),
        at,
        selected_archives(options),
        options["crawl"],
    )
    states = {name: answer.as_data() for name, answer in answers.items()}
    if got is None:
        text = f"no capture of {url}"
        lines = [f"{text}.", *archive_text.archive_lines(answers)]
        nothing = dict.fromkeys(archived_page.FIELDS)
        return Result(
            text,
            text="\n".join(lines),
            data={**nothing, "requested": requested, "archives": states},
            count=0,
            problem=problem_of(answers),
        )
    lines, paths = output.saved(got.path, got.text_path)
    place = f"{TITLES[got.archive]} at {iso(got.timestamp)}"
    detail = f"status {got.status}, {got.mime}, {got.size} bytes"
    return Result(
        f"the capture of {url} in the {place} is in {got.path}",
        text="\n".join(
            [f"The capture of {url} in the {place} ({detail}) is in:", *lines]
        ),
        data={**got.as_data(), "requested": requested, "archives": states},
        files=paths,
        problem=problem_of(answers),
    )


@output.command(
    "archive crawls", short_help="List the crawls of Common Crawl with their periods."
)
def crawls_list() -> Result:
    """List the crawls of Common Crawl, with the ID and the period of each one."""
    with http.Client() as client:
        every = crawls.every_crawl(client)
    rows = [
        {"id": crawl.id, "first": iso(crawl.first), "last": iso(crawl.last)}
        for crawl in every
    ]
    count = count_text(len(every), "crawl")
    summary = f"{count} of Common Crawl, from {every[0].id} to {every[-1].id}"
    return Result(
        summary,
        text=f"{summary}:",
        data={"count": len(rows), "crawls": rows},
        items=[
            f"{row['id']}  {row['first'][:DAY]} to {row['last'][:DAY]}" for row in rows
        ],
        items_field="crawls",
        subject="crawls",
    )


for each in (list_captures, summary, changes, get, crawls_list):
    group.add_command(each)
