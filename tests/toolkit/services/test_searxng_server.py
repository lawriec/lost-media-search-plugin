"""The install, the settings and the processes of the local SearXNG."""

import errno
import io
import shutil
import sys
import tarfile
from concurrent.futures import ThreadPoolExecutor, wait
from pathlib import Path

import certifi
import httpx
import pytest
from lost_media_toolkit.client import state
from lost_media_toolkit.models.errors import ServiceFailedError, SetupMissingError
from lost_media_toolkit.services import searxng_server

from tests.toolkit.fake_searxng import (
    FIRST_PORT,
    FakePrograms,
    only_the_user_reads,
    settings_of,
)
from tests.toolkit.fake_web import FakeWeb
from tests.toolkit.recorders.searxng import RECORDER

ARCHIVE = "github.com/searxng/searxng/archive/"
PROXY = "socks5h://me:s3cret@127.0.0.1:1080"


@pytest.fixture
def programs(monkeypatch: pytest.MonkeyPatch) -> FakePrograms:
    """Give fake programs, with no real process."""
    return FakePrograms.install(monkeypatch)


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web that has the source of SearXNG."""
    web = FakeWeb.install(monkeypatch, tmp_path / "state")
    web.add(ARCHIVE, source_archive())
    return web


def source_archive(*names: str) -> httpx.Response:
    """Give a small archive in the form of GitHub: one folder with the commit.

    The test makes the archive by hand, because the real one has 7 MB.
    """
    body = io.BytesIO()
    with tarfile.open(fileobj=body, mode="w:gz") as archive:
        for name in names or ("requirements.txt",):
            info = tarfile.TarInfo(f"searxng-{searxng_server.COMMIT}/{name}")
            archive.addfile(info, io.BytesIO())
    return httpx.Response(200, content=body.getvalue())


def folder() -> Path:
    """Give the folder of SearXNG in the state folder."""
    return state.state_dir() / "searxng"


@pytest.mark.usefixtures("web")
def test_the_first_start_installs_searxng_at_its_commit(
    programs: FakePrograms, capsys: pytest.CaptureFixture[str]
) -> None:
    """The source comes from GitHub, and uv installs its locked packages."""
    port = searxng_server.ensure("default", None)

    source = folder() / "src" / searxng_server.COMMIT
    assert port == FIRST_PORT
    assert (source / "requirements.txt").is_file()
    make, install = programs.commands
    assert make[:2] == ["uv", "venv"]
    assert make[-1] == str(folder() / "venv")
    assert install[:3] == ["uv", "pip", "install"]
    assert install[-1] == str(source / "requirements.txt")
    assert make[make.index("--python") + 1] == "3.13"
    limit = install[install.index("--exclude-newer") + 1]
    assert limit == searxng_server.PACKAGES_UNTIL
    started = programs.started[0]
    assert str(started["args"]).endswith("-m searx.webapp")
    assert started["cwd"] == str(source)
    assert "about one minute" in capsys.readouterr().err


@pytest.mark.usefixtures("programs")
def test_the_second_search_uses_the_process_that_runs(web: FakeWeb) -> None:
    """The install and the start run one time."""
    first = searxng_server.ensure("default", None)

    assert searxng_server.ensure("default", None) == first
    assert len(web.requests) == 1


@pytest.mark.usefixtures("web")
@pytest.mark.parametrize(
    "name", ["HTTPS_PROXY", "all_proxy", "NO_PROXY", "SSL_CERT_FILE", "SSL_CERT_DIR"]
)
def test_a_change_of_a_network_variable_starts_the_process_again(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    """A process keeps the environment of its start."""
    monkeypatch.delenv(name, raising=False)
    searxng_server.ensure("default", None)
    monkeypatch.setenv(name, "127.0.0.1")

    searxng_server.ensure("default", None)
    searxng_server.ensure("default", None)

    starts = ["the first start", "the start after the change"]
    assert len(programs.started) == len(starts)


@pytest.mark.usefixtures("web", "programs")
def test_the_settings_of_the_default_process() -> None:
    """The process listens on 127.0.0.1, gives JSON, and has a secret key."""
    searxng_server.ensure("default", None)

    settings = settings_of("default")
    assert settings["use_default_settings"] is True
    assert settings["server"]["bind_address"] == "127.0.0.1"
    assert settings["server"]["limiter"] is False
    assert len(settings["server"]["secret_key"]) >= len("0123456789abcdef")
    assert settings["search"]["formats"] == ["html", "json"]
    assert settings["valkey"] == {"url": False}
    assert "outgoing" not in settings
    engines = {engine.pop("name"): engine for engine in settings["engines"]}
    assert engines["yahoo"] == {"disabled": False}
    assert engines["bing"] == engines["currency"] == {"disabled": True}
    assert engines["radio browser"] == {"inactive": True}


@pytest.mark.usefixtures("web")
def test_a_region_process_has_the_proxy_for_each_engine(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """NO_PROXY sends a request around the proxy, so the process does not see it."""
    monkeypatch.setenv("NO_PROXY", "*")
    monkeypatch.setenv("no_proxy", "*")

    default = searxng_server.ensure("default", None)
    region = searxng_server.ensure("jp", PROXY)

    assert region != default
    assert settings_of("jp")["outgoing"] == {"proxies": {"all://": [PROXY]}}
    assert only_the_user_reads("jp.yml")
    assert only_the_user_reads("jp.json")
    assert "NO_PROXY" not in programs.started[0]
    assert programs.started[1]["NO_PROXY"] is None
    assert programs.started[1]["no_proxy"] is None


@pytest.mark.usefixtures("web")
def test_the_process_does_not_get_the_secrets_of_the_user(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """SearXNG is the code of other people, and it needs no key."""
    monkeypatch.setenv("GEMINI_API_KEY", "k-1")
    monkeypatch.setenv("LMT_PROXY_JP", PROXY)

    searxng_server.ensure("default", None)

    assert programs.started[0]["GEMINI_API_KEY"] is None
    assert programs.started[0]["LMT_PROXY_JP"] is None


@pytest.mark.usefixtures("web")
def test_a_searxng_variable_of_the_user_has_no_effect(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Such a variable replaces a value of the settings, for example the address."""
    monkeypatch.setenv("SEARXNG_BIND_ADDRESS", "192.0.2.1")
    monkeypatch.setenv("SEARXNG_SETTINGS_PATH", "/etc/other.yml")

    searxng_server.ensure("default", None)

    assert programs.started[0]["SEARXNG_BIND_ADDRESS"] is None
    assert programs.started[0]["SEARXNG_SETTINGS_PATH"] == str(folder() / "default.yml")


@pytest.mark.usefixtures("web")
@pytest.mark.parametrize(
    ("system", "python", "stand_in"),
    [
        ("win32", "Scripts/python.exe", "Lib/site-packages/pwd.py"),
        ("linux", "bin/python", None),
        ("darwin", "bin/python", None),
    ],
)
def test_the_environment_of_each_system(
    programs: FakePrograms,
    monkeypatch: pytest.MonkeyPatch,
    system: str,
    python: str,
    stand_in: str | None,
) -> None:
    """SearXNG imports the module pwd, which Python on Windows does not have."""
    monkeypatch.setattr(sys, "platform", system)

    searxng_server.ensure("default", None)

    environment = folder() / "venv"
    [_, install] = programs.commands
    assert install[install.index("--python") + 1] == str(environment / python)
    assert str(programs.started[0]["args"]).startswith(str(environment / python))
    found = [path.relative_to(environment) for path in environment.rglob("pwd.py")]
    assert found == ([] if stand_in is None else [Path(stand_in)])


def test_only_the_program_comes_out_of_the_archive(
    web: FakeWeb, programs: FakePrograms
) -> None:
    """The folder `utils` has a link, and names with a colon, which Windows refuses."""
    web.routes.clear()
    web.add(
        ARCHIVE,
        source_archive(
            "requirements.txt", "searx/webapp.py", "utils/searxng.conf:socket"
        ),
    )

    searxng_server.ensure("default", None)

    source = Path(str(programs.started[0]["cwd"]))
    assert {path.name for path in source.iterdir()} == {"requirements.txt", "searx"}
    assert (source / "searx" / "webapp.py").is_file()


@pytest.mark.usefixtures("web")
def test_the_log_is_utf_8_on_each_system(programs: FakePrograms) -> None:
    """The log can hold a query in each script, and the toolkit reads it as UTF-8."""
    searxng_server.ensure("default", None)

    assert programs.started[0]["PYTHONIOENCODING"] == "utf-8"


@pytest.mark.usefixtures("web")
def test_a_python_variable_of_the_user_has_no_effect(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Such a variable can hide the source or put other packages first.

    With PYTHONUTF8, the network library on Windows writes the path of its CA file
    in a form that the system does not read.
    """
    names = ("PYTHONPATH", "PYTHONHOME", "PYTHONSAFEPATH", "PYTHONUTF8")
    for name in names:
        monkeypatch.setenv(name, "1")

    searxng_server.ensure("default", None)

    assert [programs.started[0][name] for name in names] == [None] * len(names)


@pytest.mark.usefixtures("web", "programs")
def test_a_recording_has_no_contact_address(monkeypatch: pytest.MonkeyPatch) -> None:
    """SearXNG gives the address in `/config`, and the recordings are public."""
    monkeypatch.setenv("LMT_CONTACT", "me@example.org")

    assert RECORDER.start is not None
    RECORDER.start()

    assert "general" not in settings_of("default")


CA_VARIABLES = ("SSL_CERT_FILE", "CURL_CA_BUNDLE", "REQUESTS_CA_BUNDLE")


@pytest.mark.usefixtures("web")
def test_on_windows_the_path_of_the_ca_file_has_no_user_name(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The network library cannot open a path that the code page does not have."""
    monkeypatch.setattr(sys, "platform", "win32")
    for name in CA_VARIABLES:
        monkeypatch.delenv(name, raising=False)

    searxng_server.ensure("default", None)

    started = programs.started[0]
    path = Path(str(started["SSL_CERT_FILE"]))
    assert not path.is_absolute()
    packages = folder() / "venv" / "Lib" / "site-packages"
    found = Path(str(started["cwd"])) / path
    assert found.resolve() == (packages / "certifi" / "cacert.pem").resolve()


@pytest.mark.usefixtures("web")
@pytest.mark.parametrize("name", CA_VARIABLES)
def test_the_ca_file_of_the_user_stays(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    """A company network can need its own CA file."""
    monkeypatch.setattr(sys, "platform", "win32")
    for each in CA_VARIABLES:
        monkeypatch.delenv(each, raising=False)
    monkeypatch.setenv(name, certifi.where())

    searxng_server.ensure("default", None)

    assert "SSL_CERT_FILE" not in programs.started[0]


@pytest.mark.usefixtures("web")
def test_an_old_source_that_stays_does_not_stop_the_install(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Windows does not delete a folder that another program uses."""
    old = folder() / "src" / "old"
    old.mkdir(parents=True)
    monkeypatch.setattr(shutil, "rmtree", lambda *_args, **_options: None)

    searxng_server.ensure("default", None)

    assert old.is_dir()
    assert programs.alive == {1}


@pytest.mark.usefixtures("web", "programs")
def test_a_disk_error_in_the_install_does_not_blame_the_network(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A virus scanner can keep a new file open, or the disk can be full."""

    def refuse(_source: Path, _target: Path) -> Path:
        raise PermissionError(errno.EACCES, "Access is denied")

    monkeypatch.setattr(Path, "replace", refuse)

    with pytest.raises(SetupMissingError) as caught:
        searxng_server.ensure("default", None)

    assert caught.value.code == "searxng_not_installed"
    assert "github.com" not in caught.value.next_step
    assert str(folder()) in caught.value.next_step


@pytest.mark.usefixtures("web")
def test_with_no_contact_address_the_settings_have_none(
    programs: FakePrograms,
) -> None:
    """The toolkit gives no address of a person or a project by itself."""
    searxng_server.ensure("default", None)

    assert "general" not in settings_of("default")
    assert len(programs.started) == 1


@pytest.mark.usefixtures("web")
def test_the_contact_address_of_the_user_goes_into_the_settings(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A process that runs with no address starts again with it."""
    searxng_server.ensure("default", None)
    monkeypatch.setenv("LMT_CONTACT", "me@example.org")

    searxng_server.ensure("default", None)

    assert programs.alive == {2}
    settings = settings_of("default")
    assert settings["general"] == {"contact_url": "me@example.org"}
    engines = {engine.pop("name"): engine for engine in settings["engines"]}
    assert engines["wikipedia"] == engines["wikidata"] == {"display_type": ["list"]}


@pytest.mark.usefixtures("web")
def test_two_commands_at_the_same_time_start_one_process(
    programs: FakePrograms,
) -> None:
    """One lock covers the install and the start."""
    with ThreadPoolExecutor() as pool:
        with state.held("searxng"):
            ports = [
                pool.submit(searxng_server.ensure, "default", None) for _ in range(2)
            ]
            _, waiting = wait(ports, timeout=0.3)
            assert len(waiting) == len(ports)
            assert programs.started == []

        assert {port.result() for port in ports} == {FIRST_PORT}

    assert len(programs.started) == 1


@pytest.mark.usefixtures("web")
def test_a_change_of_the_engines_starts_the_process_again(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A process reads its settings one time, and its log starts again."""
    searxng_server.ensure("default", None)
    monkeypatch.setattr(searxng_server, "ENGINES", [])

    searxng_server.ensure("default", None)

    assert programs.alive == {2}
    log = (folder() / "default.log").read_text(encoding="utf-8")
    assert log == "the last line of the log"


@pytest.mark.usefixtures("web")
def test_each_process_has_its_own_temporary_folder(programs: FakePrograms) -> None:
    """SearXNG keeps a cache there, and another user can own the shared one."""
    searxng_server.ensure("default", None)

    temporary = Path(str(programs.started[0]["TMPDIR"]))
    assert temporary == folder() / "default.tmp"
    assert temporary.is_dir()
    assert programs.started[0]["TEMP"] == programs.started[0]["TMP"] == str(temporary)


@pytest.mark.usefixtures("web")
def test_a_new_proxy_starts_the_region_process_again(programs: FakePrograms) -> None:
    """The old process would still use the old proxy."""
    searxng_server.ensure("jp", PROXY)
    searxng_server.ensure("jp", "http://127.0.0.1:3128")

    assert programs.alive == {2}
    proxies = settings_of("jp")["outgoing"]["proxies"]
    assert proxies == {"all://": ["http://127.0.0.1:3128"]}


@pytest.mark.usefixtures("web")
def test_a_process_that_ended_or_does_not_listen_starts_again(
    programs: FakePrograms,
) -> None:
    """A restart of the computer ends the process, and its record stays."""
    searxng_server.ensure("default", None)
    programs.alive.clear()
    second = searxng_server.ensure("default", None)
    programs.dead_ports[second] = "Connection refused"

    third = searxng_server.ensure("default", None)

    assert third not in {FIRST_PORT, second}
    assert programs.alive == {3}


def test_a_new_commit_stops_each_process_and_installs_again(
    web: FakeWeb, programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """All processes share one environment, so none can run while it changes."""
    searxng_server.ensure("default", None)
    searxng_server.ensure("jp", PROXY)
    old = searxng_server.COMMIT
    monkeypatch.setattr(searxng_server, "COMMIT", "f" * 40)
    web.add(ARCHIVE, source_archive())

    searxng_server.ensure("default", None)

    assert programs.alive == {3}
    assert not (folder() / "src" / old).exists()
    assert (folder() / "src" / ("f" * 40)).is_dir()


@pytest.mark.usefixtures("web")
def test_an_install_that_fails_gives_exit_code_3_and_runs_again(
    programs: FakePrograms,
) -> None:
    """The next step names the hosts, and a half install is not used."""
    programs.fail = ServiceFailedError(
        "'uv pip install' stopped with exit code 2: no route to pypi.org",
        not_done="x.",
        next_step="x.",
    )
    with pytest.raises(SetupMissingError) as caught:
        searxng_server.ensure("default", None)

    assert caught.value.code == "searxng_not_installed"
    assert "no route to pypi.org" in caught.value.message
    assert "github.com and pypi.org" in caught.value.next_step
    assert caught.value.not_done == "no search was sent."

    programs.fail = None
    assert searxng_server.ensure("default", None) == FIRST_PORT


def test_a_damaged_archive_is_an_install_failure(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A page of a sandbox can come in place of the archive.

    The test makes the answer by hand, because GitHub does not give it.
    """
    web = FakeWeb.install(monkeypatch, tmp_path / "state")
    web.add(ARCHIVE, httpx.Response(200, content=b"<html>blocked</html>"))

    with pytest.raises(SetupMissingError) as caught:
        searxng_server.ensure("default", None)

    assert caught.value.code == "searxng_not_installed"
    assert programs.commands == []


@pytest.mark.usefixtures("web")
def test_with_no_uv_the_next_step_is_the_install_of_uv(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The error of the missing program goes to the user as it is."""
    missing = SetupMissingError(
        "the program 'uv' is not on PATH.",
        not_done="x.",
        next_step="install uv.",
        code="program_missing",
    )
    monkeypatch.setattr(programs, "fail", missing)

    with pytest.raises(SetupMissingError) as caught:
        searxng_server.ensure("default", None)

    assert caught.value.code == "program_missing"


@pytest.mark.usefixtures("web")
def test_a_process_that_stops_at_once_gives_its_log(programs: FakePrograms) -> None:
    """The log tells why the process does not start."""
    programs.stops_at_once = True

    with pytest.raises(ServiceFailedError) as caught:
        searxng_server.ensure("default", None)

    assert caught.value.code == "searxng_not_started"
    assert "the last line of the log" in caught.value.message
    assert caught.value.not_done == "no search was sent."


@pytest.mark.usefixtures("web")
def test_a_process_that_never_listens_is_stopped(
    programs: FakePrograms, monkeypatch: pytest.MonkeyPatch
) -> None:
    """After the time limit, no process stays."""
    clock = iter(range(0, 1000, 50))
    monkeypatch.setattr(searxng_server.time, "monotonic", lambda: next(clock))
    monkeypatch.setattr(searxng_server.time, "sleep", programs.waits.append)
    programs.never_listens = True

    with pytest.raises(ServiceFailedError) as caught:
        searxng_server.ensure("default", None)

    assert caught.value.code == "searxng_not_started"
    assert "120 s" in caught.value.message
    assert programs.alive == set()
    assert programs.waits


@pytest.mark.usefixtures("web")
def test_stop_ends_each_process_and_removes_its_settings(
    programs: FakePrograms,
) -> None:
    """The settings of a region hold the password of its proxy."""
    searxng_server.ensure("default", None)
    searxng_server.ensure("jp", PROXY)

    assert searxng_server.stop() == ["default", "jp"]

    assert programs.alive == set()
    assert not (folder() / "jp.yml").exists()
    assert not (folder() / "jp.json").exists()
    assert searxng_server.stop() == []


@pytest.mark.usefixtures("web")
def test_stop_does_not_name_a_process_that_ended(programs: FakePrograms) -> None:
    """Only a process that ran is in the list."""
    searxng_server.ensure("default", None)
    programs.alive.clear()

    assert searxng_server.stop() == []


@pytest.mark.usefixtures("web")
def test_a_damaged_record_is_no_process(programs: FakePrograms) -> None:
    """A record that does not parse, or has other fields, starts a new process."""
    searxng_server.ensure("default", None)
    (folder() / "default.json").write_text('{"pid": "x"}', encoding="utf-8")

    searxng_server.ensure("default", None)

    assert programs.started[1:]
