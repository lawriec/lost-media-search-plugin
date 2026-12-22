"""The `harness pr-body` command."""

from click.testing import CliRunner

from harness.commands.cli import main

COMPLETE = """## Summary

Add a check.

## Changes

- A new check.

## Testing

`task test` passed.

## Docs

None required, because no behaviour changed.

## Review

No findings.
"""


def test_a_body_with_text_in_each_section_passes() -> None:
    """Each section of the template has text."""
    result = CliRunner().invoke(main, ["pr-body", "-"], input=COMPLETE)

    assert result.exit_code == 0
    assert result.output == ""


def test_a_section_that_the_template_does_not_have_is_permitted() -> None:
    """A contributor can add a section, for example a list of screenshots."""
    body = COMPLETE + "\n## Screenshots\n\nNone.\n"

    result = CliRunner().invoke(main, ["pr-body", "-"], input=body)

    assert result.exit_code == 0
    assert result.output == ""


def test_a_section_with_only_the_template_comment_fails() -> None:
    """A Docs section that holds only the comment of the template is empty."""
    body = COMPLETE.replace(
        "None required, because no behaviour changed.\n",
        "<!-- The docs that you changed, or the reason for no change. -->\n",
    )

    result = CliRunner().invoke(main, ["pr-body", "-"], input=body)

    assert result.exit_code == 1
    assert result.output == "Docs: this section of the pull request has no text\n"


def test_a_missing_section_fails() -> None:
    """A body with no Testing heading fails."""
    body = COMPLETE.replace("## Testing\n\n`task test` passed.\n\n", "")

    result = CliRunner().invoke(main, ["pr-body", "-"], input=body)

    assert result.exit_code == 1
    assert result.output == "Testing: this section of the pull request has no text\n"


def test_a_body_with_no_review_section_fails() -> None:
    """A body that does not give the result of the review fails."""
    body = COMPLETE.replace("\n## Review\n\nNo findings.\n", "")

    result = CliRunner().invoke(main, ["pr-body", "-"], input=body)

    assert result.exit_code == 1
    assert result.output == "Review: this section of the pull request has no text\n"
