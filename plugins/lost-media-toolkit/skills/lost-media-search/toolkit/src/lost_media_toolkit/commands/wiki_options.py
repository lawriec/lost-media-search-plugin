"""The options of the commands of `lmt wiki`."""

import inspect
import unicodedata
from collections.abc import Callable
from pathlib import Path
from typing import TypedDict

import click

from lost_media_toolkit.client import files, terminal
from lost_media_toolkit.commands.params import check_period
from lost_media_toolkit.models.errors import InvalidInputError
from lost_media_toolkit.models.results import Result
from lost_media_toolkit.services.wiki import Kind, Period
from lost_media_toolkit.services.wiki_api import NOTHING_SENT
from lost_media_toolkit.services.wiki_pages import Wanted

STANDARD_INPUT = "-"
PAGE_EXAMPLES = (
    'lmt wiki category lostmediawiki.com "Existence unconfirmed"',
    "grep -h pilot files/*-existence-unconfirmed.txt | sed 's/ | .*//' > titles.txt",
    "lmt wiki page lostmediawiki.com --titles-file titles.txt",
)

type Decorator = Callable[[Callable[..., Result]], Callable[..., Result]]

RESUME = click.option(
    "--resume",
    metavar="KEY",
    help="Continue a list with its resume_key. Give the same arguments again.",
)
TEXT = click.option(
    "--text",
    is_flag=True,
    help="Also write the wikitext of each page to one file. The text of 50 pages is "
    "about 700 KB on the Lost Media Wiki.",
)


def limit_option(default: str) -> Decorator:
    """Add the option for the most rows of a list."""
    return click.option(
        "--limit",
        type=click.IntRange(min=1),
        metavar="N",
        help=f"The most rows.  [default: {default}]",
    )


class SearchOptions(TypedDict):
    """The options of `lmt wiki search`."""

    wiki: str
    words: str
    kind: Kind
    namespace: int
    text: bool
    limit: int | None
    resume: str | None


class ListOptions(TypedDict):
    """The options that `lmt wiki history` and `lmt wiki log` share."""

    wiki: str
    title: str
    since: str | None
    until: str | None
    limit: int | None
    resume: str | None


class HistoryOptions(ListOptions):
    """The options of `lmt wiki history`."""

    newest: bool


class LogOptions(ListOptions):
    """The options of `lmt wiki log`."""

    kind: str | None


def period_of(options: ListOptions) -> Period:
    """Give the period of a list, or stop when it starts after its end."""
    check_period(options["since"], options["until"])
    return Period(options["since"], options["until"])


class PageOptions(TypedDict):
    """The options of `lmt wiki page`."""

    wiki: str
    titles: tuple[str, ...]
    titles_file: Path | None
    section: int | None
    revision: int | None
    plain: bool
    out: Path | None


def with_page_examples[F: Callable[..., Result]](func: F) -> F:
    """Put the examples at the end of the help, each one on its own line."""
    lines = "\n".join(f"  {example}" for example in PAGE_EXAMPLES)
    text = inspect.cleandoc(func.__doc__ or "")
    func.__doc__ = f"{text}\n\nExamples:\n\n\b\n{lines}"
    return func


def titles_of(options: PageOptions) -> list[str]:
    """Give the titles of the arguments and then those of the file, each one time."""
    titles_file = options["titles_file"]
    lines = [] if titles_file is None else _lines_of(titles_file)
    typed = (each.strip() for each in (*options["titles"], *lines))
    titles = [unicodedata.normalize("NFC", each) for each in typed if each]
    if not titles:
        message = "the command has no title of a page."
        raise _bad_input(
            message,
            "give a title after the wiki, or --titles-file with a file that has one "
            "title on each line.",
        )
    # The API reads this character as the end of a title.
    wrong = next((each for each in titles if "|" in each), None)
    if wrong is not None:
        message = f"'{wrong}' is not a title: no title of a wiki has the character |."
        raise _bad_input(
            message,
            "give only the title. In a line of lmt wiki category, the title ends "
            "before the first |.",
        )
    return list(dict.fromkeys(titles))


def _lines_of(path: Path) -> list[str]:
    """Give the lines of a file or of the standard input."""
    if str(path) == STANDARD_INPUT:
        name, data = "the standard input", terminal.read_input()
    else:
        files.require_file(path, not_done=NOTHING_SENT, or_pipe=True)
        name, data = str(path), path.read_bytes()
    try:
        return data.decode("utf-8-sig").split("\n")
    except UnicodeDecodeError as error:
        message = f"{name} is not text in UTF-8."
        raise _bad_input(
            message,
            "save the titles as UTF-8. In Windows PowerShell, use "
            "Out-File -Encoding utf8 and not >.",
        ) from error


def wanted_of(options: PageOptions, titles: list[str]) -> Wanted:
    """Give the first page to read, or stop when its options do not go together."""
    section, revision, plain = (
        options["section"],
        options["revision"],
        options["plain"],
    )
    is_part = section is not None or revision is not None
    if (len(titles) > 1 and (is_part or plain)) or (is_part and plain):
        message = "--section, --revision and --plain do not go with this command line."
        raise _bad_input(
            message,
            "give one title with these options, and --plain with no other one of them.",
        )
    return Wanted(titles[0], section, revision, plain)


def _bad_input(message: str, next_step: str) -> InvalidInputError:
    return InvalidInputError(
        message, not_done=NOTHING_SENT, next_step=next_step, code="invalid_input"
    )
