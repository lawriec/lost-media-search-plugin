"""The sentence length rule: Simplified Technical English keeps a sentence short."""

import re
from collections.abc import Iterable, Iterator
from pathlib import Path

from harness.checks.skill_frontmatter import frontmatter_text
from harness.checks.skill_markdown import CODE_SPAN, prose_lines
from harness.models.finding import Finding

LIST_MARKER = re.compile(r"^(?:[-*+]|\d+[.)])\s+")
CELL_END = re.compile(r"(?<!\\)\|")
LINK = re.compile(r"\[([^\]]*)\]\((?:[^()]|\([^()]*\))*\)")
PARENTHESES = re.compile(r"\([^()]*\)")
MARK = re.compile(r"[.!?:][*_\"'\u201d\u2019)\]]*\s+(?=[*_]*([^\s*_]))")
OPENING = "\"'\u201c\u2018(["

# The capital letter lets a sentence start with a code span or a parenthesis.
ONE_WORD = "X"


def text_lines(text: str) -> Iterator[tuple[int, str]]:
    """Yield the number and the text of each line that can hold a sentence."""
    frontmatter = frontmatter_text(text)
    start = 0 if frontmatter is None else len(frontmatter.splitlines()) + 2
    # A code block in a list can have a deeper indent than `prose_lines` accepts.
    flat = "\n".join(line.strip() for line in text.splitlines())
    for number, line in prose_lines(flat):
        if number > start and not line.startswith("#"):
            yield number, line


def plain_text(cell: str) -> str:
    """Return `cell` with one word for each code span and each text in parentheses.

    A link becomes its text.
    """
    plain = LINK.sub(r"\1", CODE_SPAN.sub(ONE_WORD, LIST_MARKER.sub("", cell)))
    while PARENTHESES.search(plain):
        plain = PARENTHESES.sub(ONE_WORD, plain)
    return plain


def can_start_sentence(character: str) -> bool:
    """Tell if a sentence can start with `character`.

    A letter of a script with no capital letters can start a sentence.
    """
    return character in OPENING or (character.isalpha() and not character.islower())


def sentences(line: str) -> Iterator[str]:
    """Yield each sentence of `line`. A cell of a table ends a sentence."""
    for cell in CELL_END.split(line) if line.startswith("|") else [line]:
        plain = plain_text(cell.strip())
        start = 0
        for mark in MARK.finditer(plain):
            if can_start_sentence(mark[1]):
                yield plain[start : mark.end()]
                start = mark.end()
        yield plain[start:]


def word_count(sentence: str) -> int:
    """Return the number of words, which have a letter or a digit."""
    return sum(any(map(str.isalnum, word)) for word in sentence.split())


def check_sentence_length(paths: Iterable[Path], max_words: int) -> list[Finding]:
    """Return a finding for each sentence that has more than `max_words` words."""
    return [
        Finding(
            f"{path}:{number}", f"a sentence of {count} words, the limit is {max_words}"
        )
        for path in paths
        for number, line in text_lines(path.read_text(encoding="utf-8"))
        for sentence in sentences(line)
        if (count := word_count(sentence)) > max_words
    ]
