"""The command `lmt game-names`, with made game files."""

import json
import lzma
import struct
import zipfile
import zlib
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.commands.cli import main

NAMES = ["http://a.example/b.php?id=3", "level2.swf", "snd/boss.mp3"]
NOISE = np.random.default_rng(4).bytes(500)
BODY = b"\0level2.swf\0http://a.example/b.php?id=3\0snd/boss.mp3\0" + NOISE
MORE_THAN_THE_LIMIT = 201_000_000


def run(*args: str) -> Result:
    """Run `lmt game-names` with these arguments."""
    result = CliRunner().invoke(main, ["game-names", *args])
    assert result.exit_code == 0, result.output
    return result


def envelope_of(*args: str) -> Mapping[str, Any]:
    """Give the JSON envelope of the command."""
    return json.loads(run(*args, "--json").stdout)


def swf(kind: str, body: bytes) -> bytes:
    """Give a SWF file: LZMA has other fields in its header than an LZMA file."""
    head = kind.encode() + b"\x0d" + struct.pack("<I", len(body) + 8)
    if kind == "FWS":
        return head + body
    if kind == "CWS":
        return head + zlib.compress(body)
    packed = lzma.compress(body, format=lzma.FORMAT_ALONE)
    return head + struct.pack("<I", len(packed) - 13) + packed[:5] + packed[13:]


def shockwave(mark: bytes, *parts: bytes) -> bytes:
    """Give a Shockwave file with one zlib stream for each part."""
    body = b"FGDM" + b"\0x\x01no stream\0".join(zlib.compress(part) for part in parts)
    return mark + struct.pack(">I" if mark == b"RIFX" else "<I", len(body)) + body


@pytest.mark.parametrize("cut", [0, 40])
@pytest.mark.parametrize("kind", ["FWS", "CWS", "ZWS"])
def test_the_names_come_from_each_kind_of_swf(kind: str, cut: int) -> None:
    """The names are also there when the end of the file is missing."""
    data = swf(kind, BODY)
    Path("game.swf").write_bytes(data[: len(data) - cut])

    envelope = envelope_of("game.swf")

    [file] = envelope["result"]["files"]
    assert file == {"file": "game.swf", "format": kind, "complete": not cut}
    assert [row["name"] for row in envelope["result"]["names"]] == NAMES
    assert [row["kind"] for row in envelope["result"]["names"]] == [
        "address",
        "file",
        "file",
    ]
    assert {row["file"] for row in envelope["result"]["names"]} == {"game.swf"}
    assert bool(cut) == ("its end is missing" in " ".join(envelope["warnings"]))


@pytest.mark.parametrize("mark", [b"RIFX", b"XFIR"])
def test_the_names_come_from_each_stream_of_a_shockwave_file(mark: bytes) -> None:
    """Data between two streams can look like the start of a stream."""
    data = shockwave(mark, b"\0one.dcr\0", b"\0two.cct\0")
    Path("game.dcr").write_bytes(data)
    Path("cut.dcr").write_bytes(data[:-12])

    result = envelope_of("game.dcr", "cut.dcr")["result"]

    assert [(row["format"], row["complete"]) for row in result["files"]] == [
        ("other", True),
        ("other", False),
    ]
    assert [(row["name"], row["file"]) for row in result["names"]][:2] == [
        ("one.dcr", "game.dcr"),
        ("two.cct", "game.dcr"),
    ]


def test_the_names_come_from_the_plain_text_of_a_class_file() -> None:
    """The plain text shows one line for each name."""
    data = b"\xca\xfe\xba\xbe\0\0\0\x2d\x01\0\x09level.dat\x01\0\x08HELP.GIF"
    Path("Game.class").write_bytes(data)

    shown = run("Game.class").stdout

    assert shown.splitlines() == ["2 names in Game.class:", "HELP.GIF", "level.dat"]


def test_the_names_of_the_files_of_a_java_game_are_there() -> None:
    """A word such as "ui.audio" or "java.class.path" is no name of a file."""
    names = ["Ship.class", "game.jar", "snd/a.wav", "snd/b.au", "snd/c.MID"]
    text = "\0".join([*names, "ui.audio", "a.middle", "java.class.path"])
    Path("Game.class").write_bytes(b"\xca\xfe\xba\xbe" + text.encode() + b"\0")

    result = envelope_of("Game.class")["result"]

    assert [row["name"] for row in result["names"]] == names


def test_the_list_of_a_jar_file_gives_each_name() -> None:
    """The next entry starts with `PK`, directly after a name."""
    names = [f"Ship{number}.class" for number in range(9)]
    with zipfile.ZipFile("game.jar", "w", zipfile.ZIP_DEFLATED) as jar:
        for name in names:
            jar.writestr(name, name * 9)

    result = envelope_of("game.jar")["result"]

    assert [row["name"] for row in result["names"]] == names


@pytest.mark.parametrize("kind", ["CWS", "ZWS", "Shockwave"])
def test_the_names_before_damaged_data_are_there(kind: str) -> None:
    """The file is not complete, because the data after the damage is not read."""
    noise = np.random.default_rng(5).bytes(100_000)
    body = BODY + noise + b"\0last.swf\0"
    data = bytearray(
        shockwave(b"RIFX", body) if kind == "Shockwave" else swf(kind, body)
    )
    data[50_000:50_100] = b"\xff" * 100
    Path("game.swf").write_bytes(data)

    envelope = envelope_of("game.swf")

    assert not envelope["result"]["files"][0]["complete"]
    assert set(NAMES) <= {row["name"] for row in envelope["result"]["names"]}
    assert "damaged" in envelope["warnings"][0]


@pytest.mark.parametrize("kind", ["CWS", "ZWS"])
def test_other_data_after_the_packed_data_is_no_damage(kind: str) -> None:
    """A program can add its own data at the end of a file."""
    Path("game.swf").write_bytes(swf(kind, BODY) + bytes(9000) + b"\0more.xml\0")

    result = envelope_of("game.swf")["result"]

    assert result["files"][0]["complete"]
    assert {row["name"] for row in result["names"]} == {*NAMES, "more.xml"}


def test_a_size_that_looks_like_packed_data_is_no_damage() -> None:
    """The bytes of the size 0x9C78 are also the start of a zlib stream."""
    body = BODY.ljust(0x9C78 - 8, b"\0")
    Path("game.swf").write_bytes(swf("CWS", body))

    result = envelope_of("game.swf")["result"]

    assert result["files"][0]["complete"]
    assert [row["name"] for row in result["names"]] == NAMES


def test_a_swf_whose_packed_data_is_not_there_gives_no_name() -> None:
    """The head alone is a file whose end is missing."""
    Path("game.swf").write_bytes(swf("CWS", BODY)[:8])

    result = envelope_of("game.swf")["result"]

    assert result["files"] == [{"file": "game.swf", "format": "CWS", "complete": False}]
    assert result["names"] == []


@pytest.mark.parametrize("kind", ["CWS", "ZWS"])
def test_a_file_that_unpacks_to_a_very_large_size_stops_at_the_limit(kind: str) -> None:
    """A small file can fill the memory, so the command reads only its first part."""
    body = b"\0first.swf\0" + bytes(MORE_THAN_THE_LIMIT) + b"\0last.swf\0"
    Path("game.swf").write_bytes(swf(kind, body))

    envelope = envelope_of("game.swf")

    assert [row["name"] for row in envelope["result"]["names"]] == ["first.swf"]
    assert not envelope["result"]["files"][0]["complete"]
    assert "more than 200 MB" in envelope["warnings"][0]


def test_no_name_is_an_empty_result_with_the_next_step() -> None:
    """The names of a game can be in a form that only a program shows."""
    Path("game.swf").write_bytes(swf("FWS", NOISE))

    shown = run("game.swf").stdout
    envelope = envelope_of("game.swf")

    assert "0 names in game.swf. Next: the user can open the file" in shown
    assert envelope["result"]["names"] == []
    assert "Next: the user can open the file" in envelope["summary"]


def test_a_line_names_its_file_when_there_are_several() -> None:
    """The same name can be in two files."""
    for name in ("a.swf", "b.swf"):
        Path(name).write_bytes(swf("FWS", b"\0x.xml\0"))

    shown = run("a.swf", "b.swf").stdout

    assert shown.splitlines() == [
        "2 names in 2 files:",
        "x.xml  [a.swf]",
        "x.xml  [b.swf]",
    ]
