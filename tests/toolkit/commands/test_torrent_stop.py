"""The files of a torrent download that stops before its end."""

import json
from pathlib import Path

import pytest
from click.testing import CliRunner
from lost_media_toolkit.commands.cli import main

from tests.toolkit.swarm import Seeder, make_torrent

pytestmark = pytest.mark.usefixtures("local_network")

# A file that ends with its last piece needs no piece of another file.
FILES = {"a.txt": b"a" * 32768, "b.txt": b"b" * 20000}


def test_a_download_that_stops_names_the_files_that_are_complete(
    tmp_path: Path,
) -> None:
    """The user can use a complete file before the others arrive."""
    made = make_torrent(tmp_path, FILES)
    dest = tmp_path / "dest"
    place = ("--out", str(dest), "--idle-timeout", "1", "--json")
    seeder = Seeder(made)
    CliRunner().invoke(
        main, ["torrent", "get", seeder.magnet, "--files", "0", "--out", str(dest)]
    )
    [complete] = dest.rglob("a.txt")

    result = CliRunner().invoke(
        main, ["torrent", "get", str(made.path), "--files", "0,1", *place]
    )

    answer = json.loads(result.stdout)
    assert answer["error"]["code"] == "no_peers"
    assert answer["files"] == [str(complete)]
