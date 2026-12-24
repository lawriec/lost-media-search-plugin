"""The `.env` file: its form, its place after the environment, and its secrets."""

from pathlib import Path

import pytest
from lost_media_toolkit.client import state
from lost_media_toolkit.models import config, env_file
from lost_media_toolkit.models.errors import SetupMissingError
from lost_media_toolkit.services import gemini, kagi, local_setup


@pytest.fixture(autouse=True)
def file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Give the path of the file of this test, with no variable in the environment."""
    for name in config.FILE_VARIABLES:
        monkeypatch.delenv(name, raising=False)
    return tmp_path / "keys.env"


def write(file: Path, text: str) -> None:
    """Write the file with the mode that a careful user gives it."""
    file.write_text(text, encoding="utf-8")
    file.chmod(0o600)


@pytest.mark.parametrize(
    "line",
    [
        "KAGI_API_KEY=s-1",
        "KAGI_API_KEY = s-1  ",
        "export KAGI_API_KEY='s-1'",
        'KAGI_API_KEY="s-1"',
        'KAGI_API_KEY="s-1" # a note',
        "KAGI_API_KEY=s-1 # a note",
        "\ufeffKAGI_API_KEY=s-1",
        "# a comment\n\nKAGI_API_KEY=s-1\nGEMINI_API_KEY=",
        "KAGI_API_KEY=s-1\nGEMINI_API_KEY= # no key",
    ],
)
def test_the_file_gives_a_key(file: Path, line: str) -> None:
    """The usual forms of such a file work, also with the mark of a Windows editor."""
    write(file, line)

    assert config.require_kagi_key() == "s-1"
    assert config.gemini_key() is None


def test_the_environment_wins_and_the_two_keys_stay_secret(
    file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The doctor tells where each key comes from."""
    write(file, "KAGI_API_KEY=in-file\nGEMINI_API_KEY=g-file\n")
    monkeypatch.setenv("KAGI_API_KEY", "in-shell")

    assert config.kagi_key() == "in-shell"
    assert config.redact("in-file in-shell g-file") == "*** *** ***"
    assert "is set, from the environment." in kagi.check_key().detail
    assert f"is set, from {file}." in gemini.check_key().detail


def test_the_file_also_gives_the_model_and_the_state_folder(
    file: Path, tmp_path: Path
) -> None:
    """These two are variables of the toolkit alone."""
    write(file, f"LMT_GEMINI_MODEL=gemini-other\nLMT_HOME={tmp_path / 'other'}\n")

    assert config.model() == "gemini-other"
    assert state.state_dir() == (tmp_path / "other").resolve()


def test_the_usual_place_is_in_the_home_folder(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A file in the current folder is never read."""
    monkeypatch.delenv("LMT_ENV_FILE")
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("USERPROFILE", str(tmp_path / "home"))
    write(Path(".env"), "KAGI_API_KEY=s-1")

    expected = tmp_path / "home" / ".config" / "lost-media-toolkit" / ".env"
    assert env_file.path() == expected
    assert config.kagi_key() is None


def test_a_bad_key_names_its_place(file: Path) -> None:
    """The user then knows which of the two places to correct."""
    write(file, "KAGI_API_KEY=two words")

    with pytest.raises(SetupMissingError) as caught:
        config.require_kagi_key()

    assert str(file) in caught.value.next_step


def test_with_no_file_the_check_is_good() -> None:
    """The file is optional."""
    check = local_setup.check_env_file()

    assert check.state == "ok"
    assert "It is optional" in check.detail


def test_the_doctor_tells_which_variables_the_file_gives(file: Path) -> None:
    """A variable with no value is not in the list."""
    write(file, "KAGI_API_KEY=s-1\nGEMINI_API_KEY=\n")

    check = local_setup.check_env_file()

    assert (check.state, check.detail) == ("ok", f"{file} gives KAGI_API_KEY.")


@pytest.mark.skipif("os.name != 'posix'", reason="Windows has no such file mode")
def test_the_doctor_tells_when_other_users_can_read_the_file(file: Path) -> None:
    """The keys still work, so it is no failure."""
    write(file, "")
    file.chmod(0o644)

    check = local_setup.check_env_file()

    assert check.state == "ok"
    assert "gives no value. Other users" in check.detail
    assert f"chmod 600 {file}" in check.detail


@pytest.mark.parametrize("line", ["s-secret", "OTHER_NAME=secret", "s_secret=="])
def test_a_wrong_line_is_named_only_by_its_number(file: Path, line: str) -> None:
    """A wrong line can be a key with no name, also one with `=` at its end."""
    write(file, f"KAGI_API_KEY=s-1\n{line}\n")

    check = local_setup.check_env_file()

    assert check.state == "skip"
    assert check.detail == f"{file} has a wrong line: 2."
    assert "secret" not in f"{check}{env_file.read()}"
    assert config.kagi_key() == "s-1"


def test_a_hash_inside_a_value_is_no_comment(file: Path) -> None:
    """A comment starts after a space or a quote."""
    write(file, "LMT_GEMINI_MODEL=a#b\nKAGI_API_KEY='c #d'\n")

    assert (config.model(), config.kagi_key()) == ("a#b", "c #d")


def test_a_file_that_cannot_be_read_stops_no_command(file: Path) -> None:
    """The remedy for a missing key then also gives the problem of the file."""
    file.write_bytes(b"\xff\xfe\x00")
    assert config.kagi_key() is None

    check = local_setup.check_env_file()

    assert check.state == "skip"
    assert "not a text file in UTF-8" in check.detail
    assert f"to the file {file}. The toolkit cannot read it now" in config.kagi_remedy()


def test_a_folder_in_the_place_of_the_file_is_a_problem(file: Path) -> None:
    """The system gives the reason."""
    file.mkdir()

    assert f"cannot read {file}" in local_setup.check_env_file().detail


def test_a_computer_with_no_home_folder_has_no_file(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A command then works with the environment."""

    def no_home(_path: Path) -> Path:
        message = "Could not determine home directory."
        raise RuntimeError(message)

    monkeypatch.delenv("LMT_ENV_FILE")
    monkeypatch.setattr(Path, "expanduser", no_home)

    assert config.kagi_key() is None
    assert "gives no home folder" in local_setup.check_env_file().detail
