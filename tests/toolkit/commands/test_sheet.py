"""The command `lmt sheet`, with recorded answers and with made frames."""

import json
from pathlib import Path

import httpx
import numpy as np
import pytest
from click.testing import CliRunner
from lost_media_toolkit.client import contact_sheet
from lost_media_toolkit.commands.cli import main

from tests.toolkit import recorded
from tests.toolkit.fake_web import FakeWeb, json_answer
from tests.toolkit.recorders.internet_archive import CLIPS, FILM
from tests.toolkit.sheet_run import (
    BLUE,
    GREEN,
    RED,
    ROW_OF_TEXT,
    is_colour,
    item,
    jpeg,
    run,
    sheet_of,
    text_at,
    zip_answer,
    zip_file,
)

FRAME = 160
STEP = FRAME + contact_sheet.GAP
TIME = 8


def film(web: FakeWeb) -> None:
    """Add the recorded answers for the item of the NASA film."""
    web.add(f"archive.org/metadata/{FILM}", recorded.answer("internet-archive/film"))
    redirect = recorded.answer("internet-archive/film-redirect")
    web.add(f"archive.org/compress/{FILM}/formats=THUMBNAIL", redirect)
    host = httpx.URL(redirect.headers["location"]).host
    web.add(f"{host}/zip_dir.php", recorded.answer("internet-archive/film-frames"))


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FakeWeb:
    """Give a fake web with no items."""
    return FakeWeb.install(monkeypatch, tmp_path / "state")


def times_of(pixels: np.ndarray, top: int, count: int) -> list[str]:
    """Read the times below a row of frames."""
    return [text_at(pixels, top, n * STEP, TIME) for n in range(count)]


def test_a_real_item_gives_one_sheet_with_its_times(web: FakeWeb) -> None:
    """The sheet has the identifier at the top, and each frame has its time."""
    film(web)

    row, pixels = sheet_of(FILM)

    assert (row["item"], row["frame_count"], row["of"]) == (FILM, 12, 12)
    assert row["videos"] == [
        {"number": 1, "name": "Apollo-Lunar Orbital Rendezvous Technique.mp4"}
    ]
    assert text_at(pixels, 0, 0, len(FILM)) == FILM
    bottom = len(pixels) - ROW_OF_TEXT - contact_sheet.GAP
    row_height = (len(pixels) - ROW_OF_TEXT) // 2
    first = times_of(pixels, bottom - row_height, 10)
    last = times_of(pixels, bottom, 10)
    assert first[:3] == ["00:00:01", "00:01:00", "00:01:30"]
    assert last == ["00:05:27", "00:05:43", *[""] * 8]


def test_an_item_needs_two_requests_at_the_pace_of_the_archive(web: FakeWeb) -> None:
    """One zip file holds all frames, and it comes from another host by a redirect."""
    film(web)

    sheet_of(FILM)

    assert [host for host, _ in web.paced] == ["archive.org", "archive.org"]
    assert [request.url.path for request in web.requests] == [
        f"/metadata/{FILM}",
        f"/compress/{FILM}/formats=THUMBNAIL",
        "/zip_dir.php",
    ]


def test_each_frame_of_an_item_with_more_videos_names_its_video(web: FakeWeb) -> None:
    """The time of a frame is only correct for its own video."""
    answer = recorded.answer("internet-archive/clips")
    names = [
        row["name"] for row in answer.json()["files"] if row["format"] == "Thumbnail"
    ]
    web.add(f"archive.org/metadata/{CLIPS}", answer)
    zip_answer(web, CLIPS, zip_file(dict.fromkeys(names, jpeg())))

    row, pixels = sheet_of(CLIPS)

    assert row["frame_count"] == len(names)
    assert [video["number"] for video in row["videos"]] == [1, 2, 3]
    assert row["videos"][1]["name"] == "80_7-9_***-cf0c0933.mp4"
    top = ROW_OF_TEXT + 120
    assert times_of(pixels, top, 8)[4:] == [
        "00:00:20",
        "00:00:25",
        "00:00:01",
        "00:00:05",
    ]
    assert times_of(pixels, top + ROW_OF_TEXT, 8) == ["#1"] * 6 + ["#2"] * 2


def test_the_text_names_the_file_and_the_videos(web: FakeWeb) -> None:
    """The font does not have each script, so the names are in the text."""
    frames = {"昭和_000001.jpg": jpeg(), "平成_000001.jpg": jpeg()}
    item(web, "tape", frames)

    result = CliRunner().invoke(main, ["sheet", "tape", "--out", "a.png"])

    assert result.stdout.splitlines() == [
        "1 sheet:",
        f"tape: 2 of 2 frames: {Path('a.png').resolve()}",
        "#1 of tape: 平成",
        "#2 of tape: 昭和",
    ]


def test_the_frames_are_in_the_order_of_their_times(web: FakeWeb) -> None:
    """The zip file and the list of files can have another order."""
    frames = {"a_000060.jpg": jpeg(BLUE), "a_000001.jpg": jpeg(RED)}
    item(web, "tape", {**frames, "a_000030.jpg": jpeg(GREEN)})

    _, pixels = sheet_of("tape")

    middle = ROW_OF_TEXT + 60
    for place, colour in enumerate((RED, GREEN, BLUE)):
        assert is_colour(pixels, middle, place * STEP + FRAME // 2, colour)


def test_a_long_tape_gives_frames_at_equal_distances(web: FakeWeb) -> None:
    """The first and the last frame are always there."""
    item(web, "tape", {f"a_{n * 10:06}.jpg": jpeg() for n in range(101)})

    row, pixels = sheet_of("tape", "--limit", "5")

    assert (row["frame_count"], row["of"]) == (5, 101)
    assert times_of(pixels, ROW_OF_TEXT + 120, 5) == [
        "00:00:00",
        "00:04:10",
        "00:08:20",
        "00:12:30",
        "00:16:40",
    ]


def test_a_video_with_no_frame_on_the_sheet_gives_a_warning(web: FakeWeb) -> None:
    """Without it, the agent can think that it saw each video."""
    item(web, "tape", {f"v{n}_000001.jpg": jpeg() for n in range(5)})

    _, envelope = run("tape", "--limit", "2")

    assert envelope["warnings"] == [
        "3 of the videos of tape have no frame on the sheet, because --limit is 2."
    ]
    [sheet] = envelope["result"]["sheets"]
    assert [video["name"] for video in sheet["videos"]] == ["v0", "v4"]


def test_frames_of_different_sizes_fit_on_one_sheet(web: FakeWeb) -> None:
    """A large frame becomes smaller, and a frame keeps its shape."""
    frames = {
        "a_000001.jpg": jpeg(RED, 720, 480),
        "a_000002.jpg": jpeg(GREEN, 100, 300),
        "a_000003.jpg": jpeg(BLUE, 80, 60),
    }
    item(web, "tape", frames)

    _, pixels = sheet_of("tape")

    top = ROW_OF_TEXT
    assert is_colour(pixels, top + 100, 150, RED)
    assert not pixels[top + 120, 10].any()
    assert is_colour(pixels, top + 150, STEP + 45, GREEN)
    assert not pixels[top + 150, STEP + 60].any()
    assert is_colour(pixels, top + 50, 2 * STEP + 70, BLUE)
    assert times_of(pixels, top + FRAME, 3) == ["00:00:01", "00:00:02", "00:00:03"]


def test_fewer_columns_give_a_large_frame_more_of_its_size(web: FakeWeb) -> None:
    """The two frames of 720 points are complete in two columns."""
    frames = {"a_000001.jpg": jpeg(RED, 720, 480), "a_000002.jpg": jpeg(RED, 720, 480)}
    item(web, "tape", {**frames, "a_000003.jpg": jpeg(BLUE, 720, 480)})

    _, pixels = sheet_of("tape", "--columns", "2")

    row = 480 + ROW_OF_TEXT + contact_sheet.GAP
    assert pixels.shape == (ROW_OF_TEXT + 2 * row, 2 * (720 + contact_sheet.GAP), 3)
    assert is_colour(pixels, ROW_OF_TEXT + row + 400, 700, BLUE)


def test_a_damaged_frame_does_not_stop_the_sheet(web: FakeWeb) -> None:
    """A grey field and its time stay in the place of the frame."""
    names = [f"a_00000{n}.jpg" for n in (1, 2, 3)]
    first, second, _missing = [f"tape.thumbs/{name}" for name in names]
    data = zip_file({first: b"damaged", second: jpeg()})
    item(web, "tape", dict.fromkeys(names, jpeg()), data)

    row, pixels = sheet_of("tape")

    level = contact_sheet.GREY
    assert (row["frame_count"], row["of"]) == (1, 3)
    assert is_colour(pixels, ROW_OF_TEXT + 60, 80, (level, level, level))
    assert is_colour(pixels, ROW_OF_TEXT + 60, STEP + 80, RED)
    assert times_of(pixels, ROW_OF_TEXT + 120, 3)[2] == "00:00:03"


def test_a_damaged_frame_gives_a_warning(web: FakeWeb) -> None:
    """The checksum of the zip file finds damaged data."""
    good = jpeg()
    frames = {"a_000001.jpg": good, "a_000002.jpg": good}
    data = zip_file({f"tape.thumbs/{name}": good for name in frames})
    # The first change is in the data of the first frame.
    item(web, "tape", frames, data.replace(good[-9:], b"123456789", 1))

    _, envelope = run("tape")

    [warning] = envelope["warnings"]
    assert warning.startswith("1 of the frames of tape cannot be read")


def test_a_name_in_the_zip_file_is_never_a_path_to_write(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The zip file comes from the network, so it can hold a harmful path."""
    members = {"tape.thumbs/a_000001.jpg": jpeg(), "../harm.txt": b"harm"}
    item(web, "tape", {"a_000001.jpg": jpeg()}, zip_file(members))

    row, _ = sheet_of("tape")

    assert not list(tmp_path.rglob("harm.txt"))
    assert list((tmp_path / "files").iterdir()) == [Path(row["path"])]


@pytest.mark.parametrize(
    "text",
    [
        "https://archive.org/details/tape",
        "http://www.archive.org/details/tape/",
        "archive.org/details/tape?start=3#top",
        "https://archive.org/download/tape/a%20file.mp4",
        "https://archive.org/embed/tape?autoplay=1",
        "https://archive.org/metadata/tape",
    ],
)
def test_an_address_names_its_item(web: FakeWeb, text: str) -> None:
    """The agent has the address of a page and not the identifier."""
    item(web, "tape", {"a_000001.jpg": jpeg()})

    row, _ = sheet_of(text, "tape")

    assert row["item"] == "tape"


@pytest.mark.parametrize(
    "text",
    [
        "two words",
        "..",
        "",
        "tape/a.mp4",
        "https://example.com/details/tape",
        "https://[archive.org/details/tape",
        "https://web.archive.org/web/2005/http://a.org/",
        "https://archive.org/search?query=tape",
        "https://archive.org/details/",
        "https://archive.org/details/@person",
        "https://archive.org/details/..%2Ftape",
    ],
)
def test_an_argument_that_is_no_item_stops_before_the_requests(
    web: FakeWeb, text: str
) -> None:
    """The message gives the two correct forms."""
    code, envelope = run("tape", text)

    assert (code, envelope["error"]["code"]) == (2, "invalid_input")
    assert "https://archive.org/details/DuckandC1951" in envelope["error"]["next"]
    assert web.requests == []


def test_out_is_the_file_of_one_sheet(web: FakeWeb) -> None:
    """The command makes the folder of the file."""
    item(web, "tape", {"a_000001.jpg": jpeg()})

    row, _ = sheet_of("tape", "--out", "new/a.png")

    assert Path(row["path"]) == Path("new/a.png").resolve()


def test_out_is_the_folder_of_more_sheets(web: FakeWeb) -> None:
    """Each file has the identifier of its item as the name."""
    item(web, "tape-1", {"a_000001.jpg": jpeg()})
    item(web, "Tape.2", {"a_000001.jpg": jpeg()})

    result = CliRunner().invoke(
        main, ["sheet", "tape-1", "Tape.2", "--out", "new", "--json"]
    )

    assert result.exit_code == 0
    assert "item 2 of 2: Tape.2" in result.stderr
    assert json.loads(result.stdout)["files"] == [
        str(Path("new/tape-1.png").resolve()),
        str(Path("new/Tape.2.png").resolve()),
    ]


def test_a_place_that_cannot_be_written_stops_before_the_requests(
    web: FakeWeb, tmp_path: Path
) -> None:
    """The archive gets no request for a sheet that has no place."""
    (tmp_path / "file").touch()

    code, envelope = run("tape", "--out", "file/a.png")

    assert (code, envelope["error"]["code"]) == (2, "not_writable")
    assert web.requests == []


def test_an_answer_with_no_files_is_not_an_item_with_no_frames(web: FakeWeb) -> None:
    """The answer is made by hand, because the service does not document this form."""
    web.add("archive.org/metadata/tape", json_answer({"error": "busy"}))

    code, envelope = run("tape")

    assert (code, envelope["error"]["code"]) == (4, "bad_answer")
