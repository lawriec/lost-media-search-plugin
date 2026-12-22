"""The `harness sentence-length` command."""

import re
from pathlib import Path

import pytest
from click.testing import CliRunner

from harness.commands.cli import main


def write(path: Path, text: str) -> Path:
    """Write `text` to a Markdown file."""
    path.write_text(text, encoding="utf-8")
    return path


def words(count: int) -> str:
    """Return a sentence that has `count` words."""
    return " ".join(["Word", *["word"] * (count - 1)]) + "."


def test_a_sentence_over_the_limit_fails_and_the_report_gives_its_line_and_count(
    tmp_path: Path,
) -> None:
    """A sentence with one word more than the limit stops the command."""
    long = write(tmp_path / "web.md", f"{words(3)}\n\n{words(26)}\n")

    result = CliRunner().invoke(
        main, ["sentence-length", "--max-words", "25", str(long)]
    )

    assert result.output == f"{long}:3: a sentence of 26 words, the limit is 25\n"
    assert result.exit_code == 1


def test_a_sentence_at_the_limit_passes(tmp_path: Path) -> None:
    """A sentence with as many words as the limit is permitted."""
    short = write(tmp_path / "web.md", f"{words(25)}\n")

    result = CliRunner().invoke(
        main, ["sentence-length", "--max-words", "25", str(short)]
    )

    assert result.exit_code == 0
    assert result.output == ""


def counts(folder: Path, text: str) -> list[tuple[int, int]]:
    """Return the line and the word count of each sentence that the command finds."""
    path = write(folder / "web.md", text)
    result = CliRunner().invoke(
        main, ["sentence-length", "--max-words", "0", str(path)]
    )
    found = re.findall(r":(\d+): a sentence of (\d+) words", result.output)
    return [(int(line), int(count)) for line, count in found]


def test_the_frontmatter_has_no_sentence(tmp_path: Path) -> None:
    """The lines between the first `---` and the next one do not count."""
    text = "---\nname: search\ndescription: Find lost media.\n---\n\nTwo words.\n"

    assert counts(tmp_path, text) == [(6, 2)]


@pytest.mark.parametrize("indent", ["", " " * 5])
def test_a_code_block_has_no_sentence(tmp_path: Path, indent: str) -> None:
    """A code block does not count, also when it is deep in a list."""
    text = f"Two words.\n\n{indent}```bash\n{indent}lmt search\n{indent}```\n\nOne.\n"

    assert counts(tmp_path, text) == [(1, 2), (7, 1)]


@pytest.mark.parametrize("marker", ["-", "1."])
def test_a_code_block_can_start_on_the_line_of_a_list_marker(
    tmp_path: Path, marker: str
) -> None:
    """The text after such a block counts, and the code does not."""
    text = f"{marker} ```bash\n   lmt search\n   ```\n\nTwo words.\n"

    assert counts(tmp_path, text) == [(5, 2)]


def test_a_code_span_at_the_start_of_a_line_starts_no_code_block(
    tmp_path: Path,
) -> None:
    """A code span can have three backticks, and the text after it counts."""
    text = "```lmt``` is a command.\n\nTwo words.\n"

    assert counts(tmp_path, text) == [(1, 4), (3, 2)]


def test_a_heading_has_no_sentence(tmp_path: Path) -> None:
    """A heading of each level does not count."""
    assert counts(tmp_path, "# The web\n\n### Two words\n\nOne.\n") == [(5, 1)]


def test_each_cell_of_a_table_counts_alone(tmp_path: Path) -> None:
    """A cell ends a sentence, and the separator row has no sentence."""
    text = "| Name | It gives |\n| --- | :-: |\n| One two three | One two |\n"

    assert counts(tmp_path, text) == [(1, 1), (1, 2), (3, 3), (3, 2)]


def test_a_pipe_in_a_line_that_is_not_a_table_ends_nothing(tmp_path: Path) -> None:
    """Only a line that starts with a pipe has cells."""
    assert counts(tmp_path, "Run one | two now.\n") == [(1, 4)]


def test_an_escaped_pipe_does_not_end_a_cell(tmp_path: Path) -> None:
    """A pipe after a backslash is a character of the cell."""
    assert counts(tmp_path, "| Use `a \\| b` here | Two words |\n") == [(1, 3), (1, 2)]


@pytest.mark.parametrize("marker", ["-", "*", "+", "1.", "12)"])
def test_a_list_marker_is_not_a_word(tmp_path: Path, marker: str) -> None:
    """The marker of a list item does not count, at each depth."""
    text = f"{marker} two words\n    {marker} two words\n"

    assert counts(tmp_path, text) == [(1, 2), (2, 2)]


@pytest.mark.parametrize(
    ("text", "count"),
    [
        ("Run `lmt search --region jp` now.", 3),
        ("Run ``a ` b. C`` now.", 3),
        ("The body (a public one. In the UK) answers.", 4),
        ("The body (a public one (in the UK) here) answers.", 4),
        ("The body (see `a) b`) answers.", 4),
        ('Read [the full list](https://example.org/a_(b) "Its long title") now.', 5),
        ("The re-release — a copy and/or a dub — stays.", 8),
    ],
    ids=[
        "a code span is one word",
        "a code span with a backtick is one word",
        "a text in parentheses is one word",
        "nested parentheses are one word",
        "a parenthesis in a code span is not a parenthesis",
        "the text of a link counts and its address does not",
        "a word has a letter or a digit",
    ],
)
def test_how_the_command_counts_the_words(
    tmp_path: Path, text: str, count: int
) -> None:
    """Each form of Markdown has one rule for its words."""
    assert counts(tmp_path, f"{text}\n") == [(1, count)]


@pytest.mark.parametrize(
    "text",
    [
        "It ends. The next one starts.",
        "It ends! The next one starts.",
        "It ends? The next one starts.",
        "It ends: The next one starts.",
        'It ends. "The next" one starts.',
        "It ends. “The next” one starts.",
        "It ends. 'The next' one starts.",
        "It ends. \u2018The next\u2019 one starts.",
        "It ends. (The next) one starts here.",
        "It ends. `lmt` one starts here.",
        "It ends. **The next** one starts.",
        "It ends. État one starts here.",
        "It ends. 未DVD化 one starts here.",
        "**It ends.** The next one starts.",
        "_It ends._ The next one starts.",
        'It "ends." The next one starts.',
        "It 'ends.' The next one starts.",
        "It “ends.” The next one starts.",
        "It \u2018ends.\u2019 The next one starts.",
        "[It ends.](https://example.org) The next one starts.",
    ],
)
def test_where_a_sentence_ends(tmp_path: Path, text: str) -> None:
    """A mark ends a sentence when a new sentence can start after it."""
    assert counts(tmp_path, f"{text}\n") == [(1, 2), (1, 4)]


@pytest.mark.parametrize(
    "text",
    [
        "Trap: the first answer is wrong.",
        "The formats, e.g. a tape, differ.",
        "Use No. 25 of 1990.",
        "He asked “why?” and left again.",
        "It ends. [the next](https://example.org) one starts.",
    ],
)
def test_a_mark_before_a_small_letter_or_a_digit_does_not_end_a_sentence(
    tmp_path: Path, text: str
) -> None:
    """The text after the mark is a part of the same sentence."""
    assert counts(tmp_path, f"{text}\n") == [(1, len(text.split()))]
