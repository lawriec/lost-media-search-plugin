"""The requests of `lmt sheet` to the Internet Archive.

The film of the NASA about the Apollo missions is in the public domain, and its item has
one video. The item with clips has the licence CC0 and three videos. A test item of the
Internet Archive has only sound, and an item of Yahoo Video has frames that are closed.
"""

import re
from collections.abc import Mapping

import httpx

from tests.toolkit.recorded import Recorder, Request

SITE = "https://archive.org"
FILM = "apollo-lunar-orbital-rendezvous-technique"
CLIPS = "tadabbor-quran-clips-2026-12"
SOUND = "testmp3testfile"
CLOSED = "7d3652e0b189edaf36ed4431926c8bce"
MISSING = "lmt-no-such-item-9f3b1c7d2a"


def _item(name: str, identifier: str) -> Request:
    return Request(name, f"{SITE}/metadata/{identifier}")


def _zip_file(answers: Mapping[str, httpx.Response]) -> Request:
    target = httpx.URL(answers["film-redirect"].headers["location"])
    return Request(
        "film-frames", str(target.copy_with(query=None)), dict(target.params)
    )


RECORDER = Recorder(
    service="Internet Archive",
    folder="internet-archive",
    requests=(
        _item("film", FILM),
        Request("film-redirect", f"{SITE}/compress/{FILM}/formats=THUMBNAIL"),
        _zip_file,
        _item("clips", CLIPS),
        _item("sound", SOUND),
        _item("closed", CLOSED),
        _item("missing", MISSING),
    ),
    # The e-mail address of the person who uploaded an item, and a name in its files.
    hidden=(
        re.compile(r'("(?:uploader|adder)":\s*")[^"]+'),
        re.compile(r"(\d_\d+-\d+_)[a-z]+(?=-[0-9a-f]{8})"),
    ),
)
