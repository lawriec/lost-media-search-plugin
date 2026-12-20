"""The `harness plugin-contents` command."""

lazy from pathlib import Path

from click.testing import CliRunner

from harness.commands.cli import main

ALLOW = ["--allow", ".claude-plugin", "--allow", "skills"]


def make_plugin(root: Path) -> Path:
    """Make a plugin folder that has only a manifest."""
    plugin = root / "plugin"
    (plugin / ".claude-plugin").mkdir(parents=True)
    (plugin / ".claude-plugin" / "plugin.json").write_text("{}\n", encoding="utf-8")
    return plugin


def test_a_plugin_with_only_permitted_entries_passes(tmp_path: Path) -> None:
    """A manifest and a skills folder are the permitted entries here."""
    plugin = make_plugin(tmp_path)
    (plugin / "skills").mkdir()

    result = CliRunner().invoke(main, ["plugin-contents", *ALLOW, str(plugin)])

    assert result.exit_code == 0
    assert result.output == ""


def test_an_entry_that_is_not_permitted_fails(tmp_path: Path) -> None:
    """A top-level entry outside the permitted list stops the command."""
    plugin = make_plugin(tmp_path)
    (plugin / "docs").mkdir()

    result = CliRunner().invoke(main, ["plugin-contents", *ALLOW, str(plugin)])

    assert result.exit_code == 1
    assert (
        result.output
        == f"{plugin / 'docs'}: not a permitted entry of the plugin folder\n"
    )


def test_an_instruction_file_for_developers_fails_at_any_depth(tmp_path: Path) -> None:
    """A skill folder is permitted, but an instruction file in it is not."""
    plugin = make_plugin(tmp_path)
    skill = plugin / "skills" / "search"
    skill.mkdir(parents=True)
    rules = skill / "AGENTS.md"
    rules.write_text("# Rules for developers\n", encoding="utf-8")

    result = CliRunner().invoke(main, ["plugin-contents", *ALLOW, str(plugin)])

    assert result.exit_code == 1
    assert (
        result.output == f"{rules}: an instruction file for developers must not ship\n"
    )
