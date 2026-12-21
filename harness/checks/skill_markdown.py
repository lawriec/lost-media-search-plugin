"""The parts of Markdown that the checks read: prose lines, code spans and paths."""

import re
lazy from collections.abc import Iterator
lazy from pathlib import Path

REFERENCE_FOLDERS = ("sources", "techniques", "media", "regions")

REFERENCE_PATH = re.compile(rf"(?:{'|'.join(REFERENCE_FOLDERS)})/[^/\s]+\.md")
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")


def code_spans(line: str) -> list[str]:
    """Return the text of each inline code span on `line`."""
    return [match[2].strip() for match in CODE_SPAN.finditer(line)]


def prose_lines(text: str) -> Iterator[tuple[int, str]]:
    """Yield the number and the text of each line that is not in a fenced code block."""
    fence = ""
    for number, line in enumerate(text.splitlines(), start=1):
        match = FENCE.match(line)
        if not fence and match:
            fence = match[1]
        elif (
            fence
            and match
            and match[1].startswith(fence)
            and not line[match.end() :].strip()
        ):
            fence = ""
        elif not fence:
            yield number, line


def markdown_files(folder: Path) -> list[Path]:
    """Return each Markdown file at any depth under `folder`, in a stable order."""
    return sorted(path for path in folder.rglob("*.md") if path.is_file())
