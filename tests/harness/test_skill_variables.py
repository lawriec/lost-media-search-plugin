"""The rule of the `harness skill` command for the variables of one harness.

A skill works in each harness, so it does not use a variable that only one harness sets.
"""

from pathlib import Path

from tests.harness.skill_folder import BODY, make_skill, run_skill


def test_a_skill_with_only_shell_variables_passes(tmp_path: Path) -> None:
    """A variable that each shell sets is permitted."""
    skill = make_skill(tmp_path, body=BODY + "\nRun `echo $HOME` and `cd ${PWD}`.\n")

    assert run_skill(skill) == (0, "")


def test_each_variable_of_one_harness_fails_also_in_a_code_block(
    tmp_path: Path,
) -> None:
    """The variables and the shell injection of Claude Code skills are not portable."""
    skill = make_skill(
        tmp_path,
        body=BODY
        + "\nThe date is !`date`, and the request is $ARGUMENTS.\n"
        + "```bash\n"
        + 'uv run --directory "${CLAUDE_PLUGIN_ROOT}/toolkit" lmt\n'
        + "echo $CLAUDE_PROJECT_DIR ${user_config.api_key}\n"
        + "```\n",
    )
    reference = skill / "sources" / "web.md"
    reference.write_text("# The web\n\nThe key is ${CLAUDE_SKILL_DIR}.\n", "utf-8")
    skill_md = skill / "SKILL.md"

    assert run_skill(skill) == (
        1,
        (
            f"{skill_md}:18: a variable of one harness: !`\n"
            f"{skill_md}:18: a variable of one harness: $ARGUMENTS\n"
            f"{skill_md}:20: a variable of one harness: ${{CLAUDE_PLUGIN_ROOT}}\n"
            f"{skill_md}:21: a variable of one harness: $CLAUDE_PROJECT_DIR\n"
            f"{skill_md}:21: a variable of one harness: ${{user_config.api_key}}\n"
            f"{reference}:3: a variable of one harness: ${{CLAUDE_SKILL_DIR}}\n"
        ),
    )
