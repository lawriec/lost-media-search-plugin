"""Find each web address in the Markdown files of a skill."""

from collections.abc import Iterable, Iterator
from pathlib import Path

from harness.checks.address_text import addresses_in, named_addresses
from harness.checks.command_addresses import ARCHIVE_COMMAND, CURL, command_addresses
from harness.checks.skill_markdown import CODE_SPAN, code_spans, prose_lines
from harness.models.address import Address, Place


def in_text(line: str) -> Iterator[tuple[Address, bool]]:
    """Yield each address in a line of text, and if a `curl` line calls it."""
    if CURL.match(line.lstrip(" >")):
        yield from ((address, True) for address in command_addresses(line))
        return
    for span in code_spans(line):
        is_curl = CURL.match(span) is not None
        if is_curl or ARCHIVE_COMMAND.match(span):
            found = command_addresses(span)
        else:
            found = named_addresses(span)
        yield from ((address, is_curl) for address in found)
    yield from ((address, False) for address in addresses_in(CODE_SPAN.sub("``", line)))


def in_file(text: str) -> Iterator[tuple[int, Address, bool]]:
    """Yield the line of each address, and if a program calls the address there."""
    prose = dict(prose_lines(text))
    started, command = 0, ""
    for number, line in enumerate(text.splitlines(), start=1):
        if number in prose:
            yield from ((number, *found) for found in in_text(line))
            continue
        started = started or number
        command += line.removesuffix("\\")
        if not line.endswith("\\"):
            yield from ((started, found, True) for found in command_addresses(command))
            started, command = 0, ""


def find_addresses(
    skill: Path, files: Iterable[Path]
) -> dict[Address, tuple[Place, ...]]:
    """Return each address in `files`, with its places.

    An address has a reason to skip it only when each of its places has one.
    """
    places: dict[str, list[Place]] = {}
    skips: dict[str, list[str]] = {}
    for path in files:
        name = path.relative_to(skill).as_posix()
        for line, address, program in in_file(path.read_text(encoding="utf-8")):
            places.setdefault(address.url, []).append(Place(name, line, program))
            skips.setdefault(address.url, []).append(address.skip)
    return {
        Address(url, skips[url][0] if all(skips[url]) else ""): tuple(lines)
        for url, lines in places.items()
    }
