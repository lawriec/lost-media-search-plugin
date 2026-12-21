"""The comment rule: no comment at the end of a line of code."""

import io
import tokenize
lazy from collections.abc import Iterable
lazy from pathlib import Path

from harness.models.finding import Finding

NOT_CODE = frozenset(
    {
        tokenize.COMMENT,
        tokenize.NL,
        tokenize.NEWLINE,
        tokenize.INDENT,
        tokenize.DEDENT,
        tokenize.ENDMARKER,
    }
)


def line_end_comments(text: str) -> list[tuple[int, str]]:
    """Give the line and the text of each comment that follows code on its line.

    Source that does not tokenize gives no comment, because ruff reports it.
    """
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except tokenize.TokenError, SyntaxError:
        return []
    code_lines: set[int] = set()
    found: list[tuple[int, str]] = []
    for token in tokens:
        if token.type == tokenize.COMMENT and token.start[0] in code_lines:
            found.append((token.start[0], token.string))
        elif token.type not in NOT_CODE:
            code_lines.update(range(token.start[0], token.end[0] + 1))
    return found


def check_line_end_comments(paths: Iterable[Path]) -> list[Finding]:
    """Return a finding for each comment at the end of a line of code in `paths`."""
    return [
        Finding(
            f"{path}:{number}", f"a comment at the end of a line of code: {comment}"
        )
        for path in paths
        for number, comment in line_end_comments(path.read_text(encoding="utf-8"))
    ]
