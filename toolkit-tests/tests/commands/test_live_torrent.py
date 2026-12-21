"""The torrent commands in the real swarm, with a free film.

Sintel is an open film of the Blender Foundation, under the licence CC BY.
"""

import json
from pathlib import Path

import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main
from lost_media_toolkit.services import torrent

pytestmark = pytest.mark.live

SINTEL = "magnet:?xt=urn:btih:08ada5a7a6183aae1e09d831df6748d566095a10&dn=Sintel"
SUBTITLES = "Sintel/Sintel.en.srt"


def envelope_of(*args: str) -> dict:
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
        "get", SINTEL, "--files", str(row["index"]), "--dest", str(dest)
    )

    assert envelope["ok"], envelope["error"]
    assert envelope["result"]["stopped_reason"] == "complete"
    assert (dest / SUBTITLES).stat().st_size == row["size"]
    assert sorted(path.name for path in dest.rglob("*")) == sorted(
        [torrent.STATE_FILE, "Sintel", Path(SUBTITLES).name]
    )
