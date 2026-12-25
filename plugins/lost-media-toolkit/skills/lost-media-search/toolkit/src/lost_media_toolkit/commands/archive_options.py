"""The options of the commands of `lmt archive`, and the question that they make."""

import re
from collections.abc import Callable
from pathlib import Path
from typing import NotRequired, TypedDict

import click

from lost_media_toolkit.commands.params import (
    NAMES,
    check_period,
    join,
    period_options,
    refuse,
)
from lost_media_toolkit.models.captures import (
    COMMON_CRAWL,
    TITLES,
    Question,
    host_and_path,
)
from lost_media_toolkit.models.errors import NOTHING_SENT, InvalidInputError
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services import archives
from lost_media_toolkit.services.url_keys import url_key

MATCH_TYPES = ("exact", "prefix", "host", "domain")
WITH_RESUME = frozenset({"resume", "limit", "max_crawls", "investigation"})
CRAWL_ONLY = ("crawl", "language", "max_crawls")
PATTERN = re.compile(r"^([a-z]+://)?\*\.|\*$", re.IGNORECASE)


class Selection(TypedDict):
    """The options that select an archive, a period and the crawls."""

    only: str | None
    since: NotRequired[str | None]
    until: NotRequired[str | None]
    crawl: tuple[str, ...]


class ListOptions(Selection):
    """The options of `lmt archive list` and `lmt archive summary`."""

    url: str | None
    match: str | None
    extensions: tuple[str, ...]
    word: str | None
    mime: str | None
    status: int | None
    collapse: str | None
    language: str | None
    max_crawls: int | None
    resume: str | None


class ChangesOptions(Selection):
    """The options of `lmt archive changes`."""

    url: str
    limit: int
    max_crawls: int | None


class GetOptions(Selection):
    """The options of `lmt archive get`."""

    url: str
    at: str
    text: bool
    out: Path | None


type Decorator = Callable[[Callable[..., Result]], Callable[..., Result]]

IN = click.option(
    "--in",
    "only",
    type=click.Choice(tuple(TITLES)),
    help="Ask only this archive.",
)
CRAWL = click.option(
    "--crawl",
    type=NAMES,
    multiple=True,
    callback=join,
    metavar="ID[,ID...]",
    help="With --in commoncrawl: read only these crawls, such as CC-MAIN-2016-50.",
)
MAX_CRAWLS = click.option(
    "--max-crawls",
    type=click.IntRange(min=1),
    metavar="N",
    help="With --in commoncrawl: the most crawls that one call reads.  [default: 12, "
    "or one crawl of each year with no period]",
)
FILTERS = (
    click.option(
        "--match",
        type=click.Choice(MATCH_TYPES),
        help="exact is this URL, prefix is each URL that starts with it, host is the "
        "full host, and domain adds its subdomains.  [default: exact for list. For "
        "summary, prefix for a URL with a path, or else host]",
    ),
    period_options,
    click.option(
        "--ext",
        "extensions",
        type=NAMES,
        multiple=True,
        callback=join,
        metavar="EXT[,EXT...]",
        help="Only addresses with one of these file extensions, such as swf,flv.",
    ),
    click.option(
        "--word",
        metavar="TEXT",
        help="Only addresses with this text after the host name.",
    ),
    click.option(
        "--mime", metavar="M", help="Only captures of this type, such as video/mp4."
    ),
    click.option(
        "--status",
        type=int,
        metavar="N",
        help="Only captures with this HTTP status, such as 200.",
    ),
    click.option(
        "--collapse",
        type=click.Choice(("urlkey", "digest")),
        help="urlkey gives the first capture of each address. digest gives one "
        "capture for each content of an address. It works inside one part.",
    ),
)
LANGUAGE = click.option(
    "--language",
    metavar="CODE",
    help="With --in commoncrawl: only pages in this language, as a code of three "
    "letters such as jpn. Crawls before 2018-34 do not have it.",
)
RESUME = click.option(
    "--resume",
    metavar="KEY",
    help="Give the next part of a result, with no URL.",
)


def with_options(*options: Decorator) -> Decorator:
    """Add the options to a command, in this order in its help."""

    def decorate(func: Callable[..., Result]) -> Callable[..., Result]:
        for option in reversed(options):
            func = option(func)
        return func

    return decorate


def _refuse_resume_partners() -> None:
    names = {param.name for param in click.get_current_context().command.params}
    others = sorted(name for name in names - WITH_RESUME if name != "json_output")
    refuse(others, "cannot go with --resume")


def selected_archives(options: Selection) -> tuple[str, ...]:
    """Give the archives to ask, after a check of the options that need one."""
    only = options["only"]
    if only != COMMON_CRAWL:
        names = {param.name for param in click.get_current_context().command.params}
        refuse(
            (name for name in CRAWL_ONLY if name in names),
            "can only go with --in commoncrawl",
        )
    since, until = options.get("since"), options.get("until")
    if options["crawl"] and (since is not None or until is not None):
        refuse(("since", "until"), "cannot go with --crawl")
    check_period(since, until)
    return tuple(TITLES) if only is None else (only,)


def _match(url: str) -> str:
    """Give the match type of a summary when the user gives none."""
    return "host" if host_and_path(url_key(url))[1] == "/" else "prefix"


def refuse_pattern(url: str, next_step: str) -> None:
    """Refuse a URL with the `*` of the CDX server, which only one archive knows."""
    if PATTERN.search(url) is None:
        return
    message = f"'{url}' is a pattern, and not a URL."
    raise InvalidInputError(
        message,
        not_done=NOTHING_SENT,
        next_step=next_step,
        code="not_a_page",
    )


def start_of(
    kind: archives.Kind, options: ListOptions, limit: int | None
) -> archives.Start:
    """Make the start of a new question, or read the start of the next part."""
    if options["resume"] is not None:
        _refuse_resume_partners()
        return archives.Start.kept(kind, options["resume"])
    selected, url = selected_archives(options), options["url"]
    if url is None:
        message = "there is no URL."
        raise InvalidInputError(
            message,
            not_done=NOTHING_SENT,
            next_step=f"run `lmt archive {kind} <url>`, or give --resume.",
            code="invalid_input",
        )
    refuse_pattern(
        url,
        "give --match prefix for a folder, or --match domain for a "
        "site with its subdomains, and a URL with no *.",
    )
    usual = "exact" if kind == "list" else _match(url)
    question = Question(
        url=url,
        match=options["match"] or usual,
        since=options.get("since"),
        until=options.get("until"),
        extensions=tuple(name.lstrip(".").lower() for name in options["extensions"]),
        word=options["word"],
        mime=options["mime"],
        status=options["status"],
        collapse=options["collapse"],
        crawls=options["crawl"],
        language=options["language"],
    )
    return archives.Start.new(kind, question, selected, limit)
