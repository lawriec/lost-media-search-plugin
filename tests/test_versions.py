"""The `harness versions` command."""

import json
lazy from pathlib import Path

from click.testing import CliRunner

from harness.commands.cli import main


def write_manifest(path: Path, version: str) -> Path:
    """Write a plugin manifest that has `version`."""
    path.write_text(json.dumps({"name": "toolkit", "version": version}), "utf-8")
    return path


def write_marketplace(path: Path, versions: dict[str, str]) -> Path:
    """Write a marketplace file with one plugin entry for each name in `versions`."""
    plugins = [{"name": name, "version": v} for name, v in versions.items()]
    path.write_text(json.dumps({"name": "market", "plugins": plugins}), "utf-8")
    return path


def write_package(path: Path, version: str) -> Path:
    """Write a `pyproject.toml` that has `version` in its project table."""
    path.write_text(f'[project]\nname = "toolkit"\nversion = "{version}"\n', "utf-8")
    return path


def test_files_with_one_version_pass(tmp_path: Path) -> None:
    """A manifest, a marketplace file and a package with the same version pass."""
    files = [
        write_manifest(tmp_path / "plugin.json", "1.2.1"),
        write_marketplace(tmp_path / "marketplace.json", {"toolkit": "1.2.1"}),
        write_package(tmp_path / "pyproject.toml", "1.2.1"),
    ]

    result = CliRunner().invoke(main, ["versions", *map(str, files)])

    assert result.exit_code == 0
    assert result.output == ""


def test_each_version_that_differs_from_the_first_file_fails(tmp_path: Path) -> None:
    """The report names each other version, and the version of the first file."""
    manifest = write_manifest(tmp_path / "plugin.json", "1.2.1")
    package = write_package(tmp_path / "pyproject.toml", "1.3.0")

    result = CliRunner().invoke(main, ["versions", str(manifest), str(package)])

    assert result.exit_code == 1
    assert result.output == f"{package}: version 1.3.0, but {manifest} has 1.2.1\n"


def test_each_plugin_entry_of_a_marketplace_file_is_a_separate_version(
    tmp_path: Path,
) -> None:
    """The report names the marketplace file and the plugin of the other version."""
    manifest = write_manifest(tmp_path / "plugin.json", "1.2.1")
    market = write_marketplace(
        tmp_path / "marketplace.json", {"toolkit": "1.2.1", "extra": "1.0.0"}
    )

    result = CliRunner().invoke(main, ["versions", str(manifest), str(market)])

    assert result.exit_code == 1
    assert (
        result.output == f"{market} (extra): version 1.0.0, but {manifest} has 1.2.1\n"
    )


def test_a_file_with_no_version_fails(tmp_path: Path) -> None:
    """A manifest, a package and a marketplace with no plugin entry have no version.

    The first file that has a version is the reference for the other files.
    """
    manifest = tmp_path / "plugin.json"
    manifest.write_text('{"name": "toolkit"}', "utf-8")
    package = tmp_path / "pyproject.toml"
    package.write_text("[tool.ruff]\nline-length = 88\n", "utf-8")
    market = write_marketplace(tmp_path / "marketplace.json", {})
    other = write_manifest(tmp_path / "other.json", "1.2.1")

    result = CliRunner().invoke(
        main, ["versions", str(manifest), str(package), str(market), str(other)]
    )

    assert result.exit_code == 1
    assert result.output == (
        f"{manifest}: no version\n{package}: no version\n{market}: no version\n"
    )


def test_a_file_that_is_not_json_or_toml_has_no_version(tmp_path: Path) -> None:
    """Only a JSON file and a TOML file can give a version."""
    notes = tmp_path / "VERSION"
    notes.write_text("1.2.1\n", "utf-8")

    result = CliRunner().invoke(main, ["versions", str(notes)])

    assert result.exit_code == 1
    assert result.output == f"{notes}: no version\n"
