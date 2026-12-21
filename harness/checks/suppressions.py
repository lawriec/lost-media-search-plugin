"""The suppression rule: no comment in a file turns off a check.

An exception to a rule is a line in the settings of the tool, with its reason.
Each pattern reads a form where its tool reads it, so a file can tell about
most forms in a string, a code span or a code block.
Coverage and gitleaks read their forms anywhere in a line.
"""

import io
import re
import tokenize
lazy from collections.abc import Iterable, Iterator
lazy from pathlib import Path

from harness.checks.skill_markdown import CODE_SPAN, prose_lines
from harness.models.finding import Finding

type Patterns = tuple[tuple[str, re.Pattern[str]], ...]

PYTHON: Patterns = (
    ("ruff", re.compile(r"#\s*(?i:noqa)")),
    ("ruff", re.compile(r"#\s*(?:ruff|flake8)\s*:\s*(?i:noqa)")),
    ("ruff", re.compile(r"#\s*ruff\s*:\s*(?:ignore|file-ignore|disable)\s*\[")),
    ("ruff", re.compile(r"isort:\s*(?:skip|off)")),
    ("ruff", re.compile(r"#\s*(?:fmt:\s*(?:off|skip)|yapf:\s*disable)")),
    ("ty", re.compile(r"#\s*(?:ty|type)\s*:\s*ignore")),
)

PYTHON_LINES: Patterns = (
    (
        "coverage",
        re.compile(
            r"#\s*(?:pragma|PRAGMA)[:\s]?\s*(?:no|NO)\s*(?:cover|COVER|branch|BRANCH)"
        ),
    ),
)

MARKDOWN: Patterns = (
    (
        "rumdl",
        re.compile(r"<!--\s*(?:(?:rumdl|markdownlint)-(?:disable|configure-file)\S*)"),
    ),
    ("rumdl", re.compile(r"<!--\s*prettier-ignore\s*-->")),
    ("ruff", re.compile(r"<!--\s*(?:blacken-docs|fmt)\s*:\s*off\s*-->")),
)

YAML: Patterns = (
    ("yamllint", re.compile(r"#\s*yamllint\s+disable\S*")),
    ("zizmor", re.compile(r"#\s*zizmor\s*:\s*ignore\[")),
    (
        "shellcheck",
        re.compile(r"#[ \t]*shellcheck[ \t]+.*?(?:disable|extended-analysis)="),
    ),
)

HTML_COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.DOTALL)

ANY_TEXT: Patterns = (("gitleaks", re.compile(r"gitleaks\s*:\s*allow")),)


def python_comments(text: str) -> Iterator[tuple[int, str]]:
    """Yield the line number and the text of each comment of Python source.

    Source that does not tokenize gives each of its lines.
    """
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except tokenize.TokenError, SyntaxError:
        yield from enumerate(text.splitlines(), start=1)
        return
    for token in tokens:
        if token.type == tokenize.COMMENT:
            yield token.start[0], token.string


def markdown_comments(text: str) -> Iterator[tuple[int, str]]:
    """Yield the line number and the text of each HTML comment of Markdown.

    A comment in a code span or in a fenced code block is text, so it is skipped.
    """
    lines = [""] * len(text.splitlines())
    for number, line in prose_lines(text):
        lines[number - 1] = CODE_SPAN.sub("", line)
    prose = "\n".join(lines)
    for match in HTML_COMMENT.finditer(prose):
        yield prose.count("\n", 0, match.start()) + 1, match[0]


def is_yaml(path: Path) -> bool:
    """Tell if yamllint, zizmor or actionlint read the file as YAML."""
    return path.suffix in {".yml", ".yaml"} or path.name.startswith(".yamllint")


def comments(path: Path, text: str) -> Iterator[tuple[Patterns, int, str]]:
    """Yield each part of the file where a tool reads comments, with the patterns."""
    for number, line in enumerate(text.splitlines(), start=1):
        yield ANY_TEXT, number, line
    if path.suffix in {".py", ".pyi"}:
        for number, line in enumerate(text.splitlines(), start=1):
            yield PYTHON_LINES, number, line
        for number, comment in python_comments(text):
            yield PYTHON, number, comment
    elif path.suffix == ".md":
        for number, line in markdown_comments(text):
            yield MARKDOWN, number, line
    elif is_yaml(path):
        for number, line in enumerate(text.splitlines(), start=1):
            yield YAML, number, line


def check_suppressions(paths: Iterable[Path]) -> list[Finding]:
    """Return a finding for each suppression comment in the files `paths`.

    A file that is not UTF-8 text is skipped.
    """
    findings: list[Finding] = []
    for path in paths:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        found = sorted(
            (number, tool, " ".join(match[0].split()))
            for patterns, number, part in comments(path, text)
            for tool, pattern in patterns
            if (match := pattern.search(part))
        )
        findings.extend(
            Finding(f"{path}:{number}", f"a suppression comment of {tool}: {form}")
            for number, tool, form in found
        )
    return findings
