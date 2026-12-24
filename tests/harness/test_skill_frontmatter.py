"""The frontmatter rule of the `harness skill` command."""

from pathlib import Path

import pytest

from tests.harness.skill_folder import make_skill, run_skill


def test_a_complete_skill_passes(tmp_path: Path) -> None:
    """A skill with valid frontmatter and a complete routing table passes."""
    assert run_skill(make_skill(tmp_path)) == (0, "")


@pytest.mark.parametrize("frontmatter", ["", "---\nname: search\n"])
def test_a_skill_md_with_no_frontmatter_fails(tmp_path: Path, frontmatter: str) -> None:
    """The frontmatter starts with a `---` line and ends at the next `---` line."""
    skill = make_skill(tmp_path, frontmatter=frontmatter)

    assert run_skill(skill) == (
        1,
        f"{skill / 'SKILL.md'}: no frontmatter between two lines '---'\n",
    )


@pytest.mark.parametrize(
    ("frontmatter", "message"),
    [
        ("---\nname: [search\n---\n", "the frontmatter is not valid YAML"),
        ("---\n- search\n---\n", "the frontmatter is not a YAML mapping"),
    ],
)
def test_frontmatter_that_is_not_a_yaml_mapping_fails(
    tmp_path: Path, frontmatter: str, message: str
) -> None:
    """The frontmatter must parse as YAML, and the YAML must be a mapping."""
    skill = make_skill(tmp_path, frontmatter=frontmatter)

    assert run_skill(skill) == (1, f"{skill / 'SKILL.md'}: {message}\n")


def test_each_field_with_a_problem_fails(tmp_path: Path) -> None:
    """A field outside the standard, a wrong name and no description fail.

    A claude.ai upload refuses a field that is not in the Agent Skills standard.
    """
    skill = make_skill(
        tmp_path, frontmatter="---\nname: find\nversion: 1\nuser-invocable: true\n---\n"
    )
    where = skill / "SKILL.md"

    assert run_skill(skill) == (
        1,
        (
            f"{where}: the field 'user-invocable' is not in the Agent Skills standard\n"
            f"{where}: the field 'version' is not in the Agent Skills standard\n"
            f"{where}: the name must be the name of the folder, 'search'\n"
            f"{where}: the description is missing or empty\n"
        ),
    )


def test_an_empty_description_and_a_long_compatibility_fail(tmp_path: Path) -> None:
    """The compatibility field has a limit of 500 characters."""
    compatibility = "x" * 501
    skill = make_skill(
        tmp_path,
        frontmatter=(
            f"---\nname: search\ndescription: ''\ncompatibility: {compatibility}\n---\n"
        ),
    )
    where = skill / "SKILL.md"

    assert run_skill(skill) == (
        1,
        (
            f"{where}: the description is missing or empty\n"
            f"{where}: the compatibility field has 501 characters, the limit is 500\n"
        ),
    )


def test_a_description_over_the_limit_fails(tmp_path: Path) -> None:
    """The description has a limit of 1024 characters."""
    skill = make_skill(
        tmp_path, frontmatter=f"---\nname: search\ndescription: {'x' * 1025}\n---\n"
    )

    assert run_skill(skill) == (
        1,
        (
            f"{skill / 'SKILL.md'}: "
            "the description has 1025 characters, the limit is 1024\n"
        ),
    )


def test_each_field_of_the_standard_at_its_limit_passes(tmp_path: Path) -> None:
    """The standard permits six fields."""
    skill = make_skill(
        tmp_path,
        frontmatter=(
            "---\n"
            "name: search\n"
            f"description: {'x' * 1024}\n"
            "license: MIT\n"
            f"compatibility: {'x' * 500}\n"
            "metadata:\n  author: mooseplant\n"
            "allowed-tools: Bash Read\n"
            "---\n"
        ),
    )

    assert run_skill(skill) == (0, "")


def test_a_folder_with_no_skill_md_fails(tmp_path: Path) -> None:
    """With no SKILL.md, the other rules have nothing to check."""
    skill = make_skill(tmp_path)
    (skill / "SKILL.md").unlink()

    assert run_skill(skill) == (1, f"{skill / 'SKILL.md'}: the skill has no SKILL.md\n")
