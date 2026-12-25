"""The torrent commands in the real swarm, with a free film.

Sintel is an open film of the Blender Foundation, under the licence CC BY.
"""

import json
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.services import torrent, torrent_indexes

pytestmark = pytest.mark.live

SINTEL = "magnet:?xt=urn:btih:08ada5a7a6183aae1e09d831df6748d566095a10&dn=Sintel"
SUBTITLES = "Sintel/Sintel.en.srt"


def envelope_of(*args: str) -> dict[str, Any]:
    """Run `lmt torrent` with --json, and give the envelope."""
    result = CliRunner().invoke(main, ["torrent", *args, "--json"])
    return json.loads(result.stdout)


def test_info_reads_the_file_list_of_a_magnet_and_downloads_nothing() -> None:
    """The DHT gives the metadata of a magnet with no tracker."""
    envelope = envelope_of("info", SINTEL)

    assert envelope["ok"], envelope["error"]
    result = envelope["result"]
    assert result["metadata"] is True
    assert SUBTITLES in [row["path"] for row in result["files"]]
    assert result["downloaded"] == 0


def test_get_downloads_one_small_file_and_stops(tmp_path: Path) -> None:
    """The command stops at completion, and only the selected file stays."""
    files = envelope_of("info", SINTEL)["result"]["files"]
    [row] = [row for row in files if row["path"] == SUBTITLES]
    dest = tmp_path / "dest"

    envelope = envelope_of(
        "get", SINTEL, "--files", str(row["index"]), "--out", str(dest)
    )

    assert envelope["ok"], envelope["error"]
    assert envelope["result"]["stopped_reason"] == "complete"
    assert (dest / SUBTITLES).stat().st_size == row["size"]
    assert sorted(path.name for path in dest.rglob("*")) == sorted(
        [torrent.STATE_FILE, "Sintel", Path(SUBTITLES).name]
    )


def test_search_gives_a_magnet_that_info_takes_with_no_change() -> None:
    """Two indexes or more answer, with one row for each info hash."""
    envelope = envelope_of("search", "sintel")

    assert envelope["ok"], envelope["error"]
    answered = [row for row in envelope["result"]["indexes"] if row["state"] == "ok"]
    assert len(answered) > 1, envelope["warnings"]
    [path] = envelope["files"]
    rows = json.loads(Path(path).read_text(encoding="utf-8"))["torrents"]
    hashes = [row["infohash"] for row in rows]
    assert len(set(hashes)) == len(hashes) == envelope["result"]["count"]
    best = max(rows, key=lambda row: row["seeders"] or 0)
    facts = envelope_of("info", best["magnet"])
    assert facts["ok"], facts["error"]
    assert facts["result"]["metadata"] is True
    assert facts["result"]["infohash"] == best["infohash"]


def test_search_reads_the_second_page_of_an_index() -> None:
    """Bitsearch has many torrents of the film, and its page 2 gives new ones."""
    envelope = envelope_of("search", "sintel", "--index", "bitsearch", "--pages", "2")

    assert envelope["ok"], envelope["error"]
    [index] = envelope["result"]["indexes"]
    assert index["reason"] is None
    assert index["total"] > index["count"] > torrent_indexes.PAGE_ROWS
    assert index["more"] is True
