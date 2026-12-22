"""The `harness links` command: the state of each web address of a skill."""

import json
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

import click

from harness.checks.links import check_links
from harness.checks.skill_addresses import find_addresses
from harness.checks.skill_markdown import markdown_files
from harness.models.address import Place, Result, State


def group(place: Place) -> str:
    """Name the group of a place: a line of a program, or the text."""
    return "program" if place.program else "text"


def groups(result: Result) -> str:
    """Name each group of the places of an address."""
    return "+".join(sorted({group(place) for place in result.places}, reverse=True))


def as_table(results: Sequence[Result]) -> str:
    """Give the results as a table, with the count of each state after it."""
    rows = [
        (
            result.state,
            result.detail,
            groups(result),
            ", ".join(f"{place.file}:{place.line}" for place in result.places),
            result.address.url,
        )
        for result in results
    ]
    widths = [max(map(len, column)) for column in zip(*rows, strict=True)]
    lines = [
        "  ".join(cell.ljust(width) for cell, width in zip(row, widths, strict=True))
        for row in rows
    ]
    counts = Counter(result.state for result in results)
    total = ", ".join(f"{state}: {counts[state]}" for state in State)
    return "\n".join([*(line.rstrip() for line in lines), "", total])


def as_json(results: Sequence[Result]) -> str:
    """Give the results as JSON text."""
    counts = Counter(result.state for result in results)
    report = {
        "counts": {state: counts[state] for state in State},
        "addresses": [
            {
                "address": result.address.url,
                "state": result.state,
                "detail": result.detail,
                "places": [
                    {"file": place.file, "line": place.line, "group": group(place)}
                    for place in result.places
                ],
            }
            for result in results
        ],
    }
    return json.dumps(report, indent=2, ensure_ascii=False) + "\n"


@click.command("links")
@click.option(
    "--json",
    "json_file",
    type=click.Path(dir_okay=False, path_type=Path),
    help="Write the report to this file as JSON.",
)
@click.option(
    "--wait",
    type=click.FloatRange(min=0),
    default=5.0,
    show_default=True,
    help="The seconds between two requests to one host.",
)
@click.option(
    "--only",
    metavar="PATH",
    default=".",
    help="One file or one folder, relative to the skill folder.",
)
@click.argument(
    "skill_dir", type=click.Path(exists=True, file_okay=False, path_type=Path)
)
def links(json_file: Path | None, wait: float, only: str, skill_dir: Path) -> None:
    """Fail when a web address in the Markdown files of SKILL_DIR is gone.

    Each address that the command can check gets one request.
    """
    if json_file and not json_file.parent.is_dir():
        message = f"There is no folder {json_file.parent}."
        raise click.UsageError(message)
    skill_dir = skill_dir.resolve()
    target = (skill_dir / only).resolve()
    files = [target] if target.is_file() else markdown_files(target)
    if not files or not target.is_relative_to(skill_dir):
        message = f"The skill has no Markdown file at {target}."
        raise click.UsageError(message)
    results = check_links(find_addresses(skill_dir, files), wait)
    click.echo(as_table(results))
    if json_file:
        json_file.write_text(as_json(results), encoding="utf-8")
    if any(result.state is State.GONE for result in results):
        raise SystemExit(1)
