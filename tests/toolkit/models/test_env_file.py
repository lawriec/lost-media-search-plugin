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
        "\ufeffKAGI_API_KEY=s-1",
        "# a comment\n\nKAGI_API_KEY=s-1\nGEMINI_API_KEY=",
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


@pytest.mark.parametrize(
    ("text", "words"),
    [
        ("s-secret", "line 1 is not NAME=value"),
        ("KAGI_KEY=s-secret", "the toolkit does not read KAGI_KEY there"),
    ],
)
def test_a_wrong_line_is_a_failure_that_shows_no_value(
    file: Path, text: str, words: str
) -> None:
    """A wrong line can be a key with no name."""
    write(file, text)

    check = local_setup.check_env_file()

    assert check.state == "fail"
    assert words in check.detail
    assert "s-secret" not in f"{check}{env_file.read()}"


def test_a_file_that_cannot_be_read_is_a_failure(file: Path) -> None:
    """The commands then work as with no file."""
    file.write_bytes(b"\xff\xfe\x00")
    assert config.kagi_key() is None

    assert "not a text file in UTF-8" in local_setup.check_env_file().detail


def test_a_folder_in_the_place_of_the_file_is_a_failure(file: Path) -> None:
    """The system gives the reason."""
    file.mkdir()

    check = local_setup.check_env_file()

    assert check.state == "fail"
    assert f"cannot read {file}" in check.detail
