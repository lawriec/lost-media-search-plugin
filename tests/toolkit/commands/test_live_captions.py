"""The command `lmt captions` on the published captions of a public NASA video."""

import json
from itertools import pairwise
from pathlib import Path

import pytest
from click.testing import CliRunner
from lost_media_toolkit.client import http
from lost_media_toolkit.commands.cli import main

pytestmark = pytest.mark.live

ITEM = "https://archive.org/download/nasa_tv-Living_It_Up_Together/"
MANY = 100


@pytest.mark.parametrize("ending", ["en.vtt", "en.asr.srt"])
def test_published_captions_become_text_with_no_repeated_line(
    tmp_path: Path, ending: str
) -> None:
    """The VTT file rolls, and the SRT file comes from the archive itself."""
    source = tmp_path / f"video.{ending}"
    with http.Client() as client:
        client.download(f"{ITEM}Living_It_Up_Together.{ending}", source)

    result = CliRunner().invoke(main, ["captions", str(source), "--json"])

    assert result.exit_code == 0, result.stdout
    path = Path(json.loads(result.stdout)["result"]["path"])
    lines = path.read_text(encoding="utf-8").splitlines()
    words = [line.partition("] ")[2] for line in lines]
    assert len(words) > MANY
    assert all("<" not in text for text in words)
    assert [one for one, two in pairwise(words) if one == two] == []
