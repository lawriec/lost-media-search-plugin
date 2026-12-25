"""The command `lmt text`, with pages that are written by hand."""

import gzip
import json
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.commands.cli import main

INVALID = 2
PAGE = """<html><head><title>Lost tapes</title></head><body>
<h1>Lost <i>tapes</i></h1><a href="list.html">The list</a></body></html>"""
MHTML = b"""MIME-Version: 1.0
Content-Type: multipart/related;
 boundary="x"

--x
"""
RUSSIAN = "<html><title>Мультики</title><p>Утраченные серии мультфильмов"


def run(*args: str) -> Result:
    """Run `lmt text` with these arguments."""
    return CliRunner().invoke(main, ["text", *args])


def envelope_of(*args: str) -> dict[str, Any]:
    """Run `lmt text --json`, and give its envelope."""
    result = run(*args, "--json")
    envelope = json.loads(result.stdout)
    assert result.exit_code == (0 if envelope["ok"] else envelope["error"]["exit"])
    return envelope


def error_of(*args: str) -> dict[str, Any]:
    """Run a command that must stop because of its input, and give its error."""
    error = envelope_of(*args)["error"]
    assert error["exit"] == INVALID
    return error


def test_the_file_has_the_title_the_text_and_the_links() -> None:
    """A page has no address of its own, so a relative link stays relative."""
    Path("page.asp").write_text(PAGE, encoding="utf-8")

    envelope = envelope_of("page.asp")

    [page] = envelope["result"]["pages"]
    path = Path(page["path"])
    assert path.parent == Path("files").resolve()
    assert path.read_text(encoding="utf-8") == (
        "Lost tapes\n\nLost tapes\nThe list\n\nLinks:\nlist.html  The list\n"
    )
    assert page == {
        "file": "page.asp",
        "title": "Lost tapes",
        "charset": "ascii",
        "characters": len("Lost tapes\nThe list"),
        "link_count": 1,
        "frames": [],
        "path": str(path),
    }
    assert envelope["result"]["skipped"] == []
    assert envelope["files"] == [str(path)]
    assert envelope["warnings"] == []


def test_a_base_element_gives_the_address_of_each_link() -> None:
    """A browser can write this element when it saves a page."""
    base = '<base href="http://a.com/tv/">'
    Path("page").write_text(f"{base}<p><a href=x.html>x</a>", encoding="utf-8")

    run("page", "--out", "out.txt")

    text = Path("out.txt").read_text(encoding="utf-8")
    assert "http://a.com/tv/x.html  x" in text


def test_a_page_with_frames_names_each_frame() -> None:
    """The content of the page is then in other files."""
    frames = "<frameset><frame src=menu.html><frame src=main.html></frameset>"
    Path("index.html").write_text(f"<title>TV</title>{frames}", encoding="utf-8")

    envelope = envelope_of("index.html", "--out", "out.txt")
    shown = run("index.html", "--out", "out.txt").stdout

    assert envelope["result"]["pages"][0]["frames"] == ["menu.html", "main.html"]
    [warning] = envelope["warnings"]
    assert "lmt archive get" in warning
    text = Path("out.txt").read_text(encoding="utf-8")
    assert text.startswith(
        "TV\n\nThe text of these frames of the page is not in this file:\n"
        "menu.html\nmain.html\n\nLinks:\n"
    )
    assert "TV (ascii, 0 characters, 2 links, 2 frames)" in shown


def test_a_text_file_keeps_its_lines() -> None:
    """An address in angle brackets is no element of HTML."""
    text = "Tape list\n\nFrom:  <ann@example.com>\nPilot, 1987\n"
    Path("list.txt").write_text(text, encoding="utf-8")

    shown = run("list.txt", "--out", "out.txt").stdout

    assert Path("out.txt").read_text(encoding="utf-8") == (
        "Tape list\nFrom: <ann@example.com>\nPilot, 1987\n"
    )
    assert "list.txt (ascii" in shown


@pytest.mark.parametrize("args", [(), ("--charset", "windows-1251")])
def test_a_page_that_names_no_charset_is_readable(args: tuple[str, ...]) -> None:
    """The command detects the charset, or takes the one of the user."""
    Path("page.html").write_bytes(RUSSIAN.encode("windows-1251"))

    [page] = envelope_of("page.html", *args)["result"]["pages"]

    assert page["title"] == "Мультики"
    assert page["charset"] == "windows-1251"


def test_the_charset_of_the_user_wins_over_the_one_of_the_page() -> None:
    """A page can name a wrong charset that decodes each byte."""
    page = f'<meta charset="iso-8859-1">{RUSSIAN}'
    Path("page.html").write_bytes(page.encode("koi8-r"))

    wrong = envelope_of("page.html")["result"]["pages"][0]["title"]
    right = envelope_of("page.html", "--charset", "koi8-r")["result"]["pages"][0]

    assert wrong != "Мультики"
    assert (right["title"], right["charset"]) == ("Мультики", "koi8-r")


def test_a_charset_that_gives_damaged_text_gives_a_warning() -> None:
    """The user can then give another one."""
    Path("page.html").write_bytes(RUSSIAN.encode("windows-1251"))

    [warning] = envelope_of("page.html", "--charset", "utf-8")["warnings"]

    assert "page.html are damaged in the charset utf-8" in warning


def test_one_bad_file_does_not_stop_the_others() -> None:
    """Each file with no text has its reason."""
    Path("page.html").write_text(PAGE, encoding="utf-8")
    bad = {
        "empty.html": (b" \n", "empty"),
        "page.html.gz": (gzip.compress(PAGE.encode(), mtime=1), "gzip"),
        "logo.html": (b"\x89PNG\r\n\x1a\n" + bytes(20), "image/png"),
        "page.webarchive": (b"bplist00" + PAGE.encode(), "Safari"),
        "page.mhtml": (MHTML, "MHTML"),
    }
    for name, (body, _word) in bad.items():
        Path(name).write_bytes(body)

    result = envelope_of(*bad, "page.html")["result"]
    shown = run(*bad, "page.html").stdout

    assert [page["file"] for page in result["pages"]] == ["page.html"]
    assert [each["file"] for each in result["skipped"]] == list(bad)
    for each, (_body, word) in zip(result["skipped"], bad.values(), strict=True):
        assert word in each["reason"]
    assert "Skipped empty.html: the file is empty." in shown


@pytest.mark.parametrize("mtime", [0, 1, 256])
def test_a_gzip_file_is_no_page_with_each_time_in_its_header(mtime: int) -> None:
    """Many servers write the time 0, and the bytes then look like UTF-16."""
    Path("page.html").write_bytes(gzip.compress(PAGE.encode(), mtime=mtime))

    assert "gzip" in error_of("page.html")["message"]


def test_a_file_that_is_no_page_gives_an_error() -> None:
    """The message has the reason, and no text file is there."""
    Path("scan.htm").write_bytes(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n1 0 obj")

    error = error_of("scan.htm")

    assert error["code"] == "unsupported_format"
    assert "application/pdf" in error["message"]
    assert list(Path("files").iterdir()) == []


def test_with_more_files_out_is_a_folder() -> None:
    """Two files with one name get two texts, and no source changes."""
    sources = ["a/index.html", "b/index.html", "out/index.html.txt"]
    for number, name in enumerate(sources):
        Path(name).parent.mkdir()
        Path(name).write_text(f"<p>page {number}", encoding="utf-8")

    result = envelope_of(*sources, "--out", "out")["result"]

    paths = [Path(page["path"]) for page in result["pages"]]
    assert [path.name for path in paths] == [
        "index.html-2.txt",
        "index.html-3.txt",
        "index.html.txt.txt",
    ]
    assert {path.parent for path in paths} == {Path("out").resolve()}
    for number, path in enumerate(paths):
        assert f"page {number}\n" in path.read_text(encoding="utf-8")
        assert Path(sources[number]).read_text() == f"<p>page {number}"


@pytest.mark.parametrize(
    ("args", "code"),
    [
        (("page.html", "--charset", "windows-9999"), "invalid_input"),
        (("page.html", "--out", "page.html"), "invalid_input"),
        (("page.html", "missing.html"), "no_file"),
        (("page.html", "large.html"), "too_large"),
        (("page.html", "--out", "page.html/out.txt"), "not_writable"),
    ],
)
def test_a_wrong_input_stops_before_the_work(args: tuple[str, ...], code: str) -> None:
    """The command writes no file, and the page does not change."""
    Path("page.html").write_text(PAGE, encoding="utf-8")
    with Path("large.html").open("wb") as large:
        large.truncate(20_000_001)

    assert error_of(*args)["code"] == code
    assert Path("page.html").read_text(encoding="utf-8") == PAGE
    assert not Path("files").exists()


def test_a_place_that_cannot_be_written_keeps_the_texts_before_it() -> None:
    """The partial result names the texts that are complete."""
    for name in ("a.html", "b.html"):
        Path(name).write_text(PAGE, encoding="utf-8")
    Path("out", "b.html.txt").mkdir(parents=True)

    envelope = envelope_of("a.html", "b.html", "--out", "out")

    assert envelope["error"]["code"] == "not_writable"
    assert [page["file"] for page in envelope["result"]["pages"]] == ["a.html"]
    assert envelope["files"] == [str(Path("out", "a.html.txt").resolve())]


def test_with_a_charset_of_the_user_a_short_odd_text_is_a_page() -> None:
    """The end mark of an old DOS file makes a short text look like data."""
    Path("page.html").write_bytes(b"<p>tape</p>\x1a")
    Path("photo.html").write_bytes(b"\xff\xd8\xff\xe0\x00\x10JFIF" + bytes(50))

    page = envelope_of("page.html", "--charset", "windows-1252")["result"]["pages"][0]
    refused = error_of("photo.html", "--charset", "windows-1252")

    assert "tape" in Path(page["path"]).read_text(encoding="utf-8")
    assert "image/jpeg" in refused["message"]
