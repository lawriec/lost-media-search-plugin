"""The word count rule: an agent keeps only the first part of a long file."""

from collections.abc import Iterable
from pathlib import Path

from harness.models.finding import Finding


def check_word_count(paths: Iterable[Path], max_words: int) -> list[Finding]:
    """Return a finding for each file that has more than `max_words` words.

    A word is each text between white space, as `wc -w` counts it.
    """
    findings: list[Finding] = []
    for path in paths:
        count = len(path.read_text(encoding="utf-8").split())
        if count > max_words:
            findings.append(
                Finding(str(path), f"{count} words, the limit is {max_words}")
            )
    return findings
