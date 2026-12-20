"""The plugin contents rule: the plugin folder holds only what ships to a user."""

lazy from collections.abc import Collection
lazy from pathlib import Path

from harness.models.finding import Finding

DEVELOPER_INSTRUCTION_FILES = frozenset({"AGENTS.md", "CLAUDE.md", "CLAUDE.local.md"})


def check_plugin_contents(plugin: Path, allowed: Collection[str]) -> list[Finding]:
    """Return a finding for each entry of `plugin` that must not ship.

    A top-level entry must be in `allowed`.
    An instruction file for developers is not permitted at any depth.
    """
    findings = [
        Finding(str(entry), "not a permitted entry of the plugin folder")
        for entry in sorted(plugin.iterdir())
        if entry.name not in allowed
    ]
    findings.extend(
        Finding(str(path), "an instruction file for developers must not ship")
        for path in sorted(plugin.rglob("*"))
        if path.name in DEVELOPER_INSTRUCTION_FILES
    )
    return findings
