"""The `harness pr-body` command."""

from click.testing import CliRunner

from harness.commands.cli import main

COMPLETE = """## Summary

Add a check.

## Changes

- A new check.

## Testing

`task test` passed.

## Living docs

None required, because no behaviour changed.

## Glossary

None.

## Review

No findings.
"""


def test_a_body_with_text_in_each_section_passes() -> None:
    """Each section of the template has text."""
    result = CliRunner().invoke(main, ["pr-body", "-"], input=COMPLETE)

    assert result.exit_code == 0
    assert result.output == ""


def test_a_section_with_only_the_template_comment_fails() -> None:
    """A Review section that holds only the comment of the template is empty."""
    body = COMPLETE.replace(
        "No findings.\n", "<!-- Each finding of your review, and what you did. -->\n"
    )

    result = CliRunner().invoke(main, ["pr-body", "-"], input=body)

    assert result.exit_code == 1
    assert result.output == "Review: this section of the pull request has no text\n"


def test_a_missing_section_fails() -> None:
    """A body with no Living docs heading fails."""
    body = COMPLETE.replace(
        "## Living docs\n\nNone required, because no behaviour changed.\n\n", ""
    )

    result = CliRunner().invoke(main, ["pr-body", "-"], input=body)

    assert result.exit_code == 1
    assert (
        result.output == "Living docs: this section of the pull request has no text\n"
    )
