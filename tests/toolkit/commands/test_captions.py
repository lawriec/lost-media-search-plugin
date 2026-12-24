"""The command `lmt captions`.

The YouTube files are made by hand in the form that YouTube and yt-dlp give:
the licence of a real one is not certain.
"""

import json
from collections.abc import Mapping
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.models.errors import InvalidInputError, ServiceFailedError

from tests.toolkit.make_media import make

JSON3 = {
    "wireMagic": "pb3",
    "events": [
        {"tStartMs": 0, "dDurationMs": 9000, "id": 1, "wpWinPosId": 1},
        {
            "tStartMs": 1520,
            "dDurationMs": 4000,
            "wWinId": 1,
            "segs": [{"utf8": "good"}, {"utf8": " evening", "tOffsetMs": 240}],
        },
        {"tStartMs": 3429, "wWinId": 1, "aAppend": 1, "segs": [{"utf8": "\n"}]},
        {
            "tStartMs": 3661000,
            "dDurationMs": 2000,
            "segs": [{"utf8": "this is\nthe news"}],
        },
    ],
}


def run(*args: str) -> Result:
    """Run `lmt captions` with these arguments."""
    return CliRunner().invoke(main, ["captions", *args])


def convert(tmp_path: Path, name: str, text: str) -> list[str]:
    """Write a caption file, run the command, and give the lines of its text file."""
    source = tmp_path / name
    source.write_text(text, encoding="utf-8")
    result = run(str(source), "--json")
    envelope = json.loads(result.stdout)
    assert result.exit_code == 0, envelope["error"]
    lines = Path(envelope["result"]["path"]).read_text(encoding="utf-8").splitlines()
    assert envelope["result"]["lines"] == len(lines)
    return lines


def error_of(result: Result) -> Mapping[str, object]:
    """Give the error of a command that ran with --json."""
    return json.loads(result.stdout)["error"]


def test_json3_becomes_one_line_for_each_event_with_text(tmp_path: Path) -> None:
    """An event joins its words, and an event with only a line end gives no line."""
    lines = convert(tmp_path, "clip.en.json3", json.dumps(JSON3))

    assert lines == ["[00:00:01] good evening", "[01:01:01] this is the news"]


def test_the_result_names_the_source_the_format_and_the_file(tmp_path: Path) -> None:
    """The text always goes to a file of the investigation folder."""
    source = tmp_path / "clip.en.json3"
    source.write_text(json.dumps(JSON3), encoding="utf-8")

    envelope = json.loads(run(str(source), "--json").stdout)

    path = Path(envelope["result"]["path"])
    assert envelope["result"] == {
        "source": str(source),
        "format": "json3",
        "lines": 2,
        "path": str(path),
    }
    assert envelope["files"] == [str(path)]
    assert path.parent == tmp_path / "files"
    assert path.name.endswith("-captions-clip-en-json3.txt")
    assert list(path.parent.iterdir()) == [path]


VTT = """WEBVTT
Kind: captions
Language: en

STYLE
::cue { color: white }

NOTE a note is not a caption

intro
00:01.000 --> 00:03.000 align:start position:0%
<v Anna><i>Good evening</i>, Q&amp;A&nbsp;
starts now

01:00:04.500 --> 01:00:06.000
No, no.

01:00:06.000 --> 01:00:08.000
No, no.
"""
# The start of DuckandC1951.asr.srt, the published transcript of a public-domain film.
ARCHIVE_SRT = """1
00:00:32,57 --> 00:00:39,50
You sure are

2
00:00:39,50 --> 00:00:43,29
a member of what Bert the turtle just
good friends because every one of us must

3
00:00:43,29 --> 00:00:46,86
remember to do the same thing
that's what this film is all about

"""
SRT = """1
00:00:01,000 --> 00:00:03,000
{\\an8}<font color="#fff">Good evening</font>,
2 < 3

2
00:00:04,500 --> 00:00:06,000
1984

the text after an empty line

3
100:00:06,000 --> 100:00:08,000
"""


def test_vtt_gives_the_text_of_each_cue_with_no_tags(tmp_path: Path) -> None:
    """The header, the style and the notes are not captions.

    A line that a person repeats is a new cue, so it stays.
    """
    assert convert(tmp_path, "clip.vtt", VTT) == [
        "[00:00:01] Good evening, Q&A starts now",
        "[01:00:04] No, no.",
        "[01:00:06] No, no.",
    ]


def test_srt_gives_the_text_of_each_cue_with_no_tags(tmp_path: Path) -> None:
    """The cue numbers are not text, and a cue with no text gives no line.

    A number in the text, a `<` in the text and the text after an empty line stay.
    """
    assert convert(tmp_path, "clip.SRT", SRT) == [
        "[00:00:01] Good evening, 2 < 3",
        "[00:00:04] 1984 the text after an empty line",
    ]


def test_a_time_with_two_digits_after_the_comma_is_in_hundredths(
    tmp_path: Path,
) -> None:
    """The speech captions of the Internet Archive have such times."""
    lines = convert(tmp_path, "film.asr.srt", ARCHIVE_SRT)

    assert lines[0] == "[00:00:32] You sure are"
    assert [line[1:9] for line in lines] == ["00:00:32", "00:00:39", "00:00:43"]


@pytest.mark.parametrize(
    ("first", "second", "gap"),
    [
        ("1\n", "2\n", ""),
        ("1\n", " \n2\n", ""),
        ("1\n\n", "\n2\n\n", "\n"),
        ("", "", ""),
    ],
    ids=["no empty line", "a space", "too many empty lines", "no numbers"],
)
def test_an_srt_file_with_other_empty_lines_keeps_each_cue(
    tmp_path: Path, first: str, second: str, gap: str
) -> None:
    """A cue does not go into the text of the cue before it."""
    text = (
        f"{first}00:00:01,000 --> 00:00:02,000\n{gap}Hello\n"
        f"{second}00:00:03,000 --> 00:00:04,000\n{gap}Bye\n"
    )

    lines = convert(tmp_path, "clip.srt", text)

    assert lines == ["[00:00:01] Hello", "[00:00:03] Bye"]


def test_a_character_that_is_not_complete_becomes_a_question_mark(
    tmp_path: Path,
) -> None:
    """JSON can hold one half of a pair, which has no form in UTF-8."""
    events = [{"tStartMs": 0, "segs": [{"utf8": "a \ud83d"}]}]

    lines = convert(tmp_path, "clip.json3", json.dumps({"events": events}))

    assert lines == ["[00:00:00] a ?"]


def test_line_ends_and_a_byte_order_mark_of_windows_are_read(tmp_path: Path) -> None:
    """Many caption files come from Windows programs."""
    source = tmp_path / "clip.vtt"
    source.write_bytes(
        b"\xef\xbb\xbfWEBVTT\r\n\r\n00:01.000 --> 00:02.000\r\nOne\r\n\r\n"
        b"00:03.000 --> 00:04.000\r\nTwo\r\n"
    )
    out = tmp_path / "new" / "clip.txt"

    result = run(str(source), "--out", str(out))

    assert out.read_text(encoding="utf-8") == "[00:00:01] One\n[00:00:03] Two\n"
    assert result.stdout == f"2 lines of captions from clip.vtt are in:\n{out}\n"


ROLLING = """WEBVTT
Kind: captions
Language: en

00:00:08.639 --> 00:00:11.669 align:start position:0%
\x20
and<00:00:08.880><c> that's</c><00:00:09.120><c> good</c>

00:00:11.669 --> 00:00:11.679 align:start position:0%
and that's good
\x20

00:00:11.679 --> 00:00:13.270 align:start position:0%
and that's good
no<00:00:12.000><c> no</c>

00:00:13.270 --> 00:00:13.280 align:start position:0%
no no
\x20

00:00:13.280 --> 00:00:15.430 align:start position:0%
no no
no<00:00:13.679><c> no</c>

00:00:15.430 --> 00:00:15.440 align:start position:0%
no no
\x20

00:00:15.440 --> 00:00:16.000 align:start position:0%
no no
well

00:00:16.000 --> 00:00:16.010 align:start position:0%
well
\x20

00:00:20.000 --> 00:00:21.000 align:start position:0%
\x20
well
"""
ROLLING_LINES = [
    "[00:00:08] and that's good",
    "[00:00:11] no no",
    "[00:00:13] no no",
    "[00:00:15] well",
    "[00:00:20] well",
]


def test_rolling_auto_captions_give_each_line_one_time(tmp_path: Path) -> None:
    """An auto caption shows the line before above each new line.

    "no no" and "well" are in the speech two times, so each one stays two times.
    A new line of one word has no time tag.
    """
    assert convert(tmp_path, "clip.en.vtt", ROLLING) == ROLLING_LINES


def test_rolling_captions_that_a_program_changed_to_srt_give_the_same_lines(
    tmp_path: Path,
) -> None:
    """The change to SRT removes the time tags, but the cues of 10 ms stay."""
    source = tmp_path / "clip.en.vtt"
    source.write_text(ROLLING, encoding="utf-8")
    srt = make(tmp_path / "changed.srt", "-i", str(source), seconds=60)
    text = srt.read_text(encoding="utf-8")
    assert "<" not in text

    assert convert(tmp_path, "clip.en.srt", text) == ROLLING_LINES


def test_time_tags_alone_show_that_the_captions_roll(tmp_path: Path) -> None:
    """A program can remove the cues of 10 ms and keep the tags."""
    text = (
        "WEBVTT\n\n00:01.000 --> 00:03.000\ngood<00:01.500><c> evening</c>\n\n"
        "00:03.000 --> 00:05.000\ngood evening\nthis<00:03.500><c> is</c>\n"
    )

    lines = convert(tmp_path, "clip.en.vtt", text)

    assert lines == ["[00:00:01] good evening", "[00:00:03] this is"]


def test_a_file_with_no_captions_gives_an_empty_text_file(tmp_path: Path) -> None:
    """A video with no speech has a correct caption file with no text."""
    assert convert(tmp_path, "clip.json3", '{"wireMagic": "pb3"}') == []
    assert convert(tmp_path, "clip.vtt", "WEBVTT\n") == []


@pytest.mark.parametrize("name", ["clip.ttml", "clip"])
def test_an_unknown_format_is_a_usage_error(tmp_path: Path, name: str) -> None:
    """The name of the file gives its format."""
    source = tmp_path / name
    source.write_text("1", encoding="utf-8")

    result = run(str(source), "--json")

    assert result.exit_code == InvalidInputError.exit_code
    assert error_of(result)["code"] == "unknown_format"


@pytest.mark.parametrize(
    ("name", "data"),
    [
        ("a.json3", b"<html>"),
        ("b.json3", b"[1]"),
        ("j.json3", b'{"error": "not found"}'),
        ("c.json3", b'{"events": [{"segs": [{"utf8": "no time"}]}]}'),
        ("d.json3", b'{"events": [{"tStartMs": 1, "segs": [5]}]}'),
        ("e.vtt", b"<html>\n\n00:01.000 --> 00:02.000\nOne\n"),
        ("f.vtt", b"WEBVTT\n\n00:01 --> 00:02\nOne\n"),
        ("g.srt", b"<html>an error page</html>"),
        ("h.srt", b""),
        ("i.srt", b"1\n00:00:01,000 --> 00:00:02,000\n\xcf\xf0\xe8\xe2\xe5\xf2\n"),
    ],
    ids=lambda value: value if isinstance(value, str) else "",
)
def test_a_file_that_does_not_parse_stops_with_exit_code_4(
    tmp_path: Path, name: str, data: bytes
) -> None:
    """A page of an error, a damaged time or an old character set is not captions."""
    source = tmp_path / name
    source.write_bytes(data)

    result = run(str(source), "--json")

    assert result.exit_code == ServiceFailedError.exit_code
    assert error_of(result)["code"] == "captions_not_read"
    assert list(tmp_path.glob("files/*")) == []
