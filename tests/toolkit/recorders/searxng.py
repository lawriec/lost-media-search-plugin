"""The requests of the local SearXNG, as the command sends them.

The recorder starts the SearXNG of the toolkit, so the first run installs it in
the state folder. The subjects are the missing episodes of Doctor Who and the film
of 1974 from Japan with the title `ノストラダムスの大予言`. The engines
change their answers, and an engine can refuse a request at any time, so a test
reads the names of the engines from the file. The engine brave gives addresses
with no host. The engine google cse has 5 pages, so SearXNG sends it no request
for page 6. SearXNG computes the sum of the query `sum 41`, and asks no engine.
"""

import os

from lost_media_toolkit.client import ports
from lost_media_toolkit.services import searxng_server

from tests.toolkit.recorded import Recorder, Request

QUERY = "Doctor Who missing episodes"
FILM = "ノストラダムスの大予言 1974"
NO_RESULT = "lmt-no-result-9f3b1c7d2a"


def _start() -> str:
    # SearXNG gives the contact address of the user in `/config`.
    os.environ.pop("LMT_CONTACT", None)
    port = searxng_server.ensure(searxng_server.DEFAULT, None)
    return f"http://{ports.LOCAL}:{port}"


def _search(name: str, query: str, **params: str) -> Request:
    sent = {"q": query, "format": "json", "language": "all", "pageno": "1", **params}
    return Request(name, "/search", sent)


RECORDER = Recorder(
    service="SearXNG",
    folder="searxng",
    start=_start,
    requests=(
        Request("config", "/config"),
        # The next search with this engine gives another reason: it is suspended.
        _search("refused", QUERY, engines="qwant"),
        _search("left_out", QUERY, engines="google cse", pageno="6"),
        _search("computed", "sum 41", categories="general"),
        _search("general", QUERY, categories="general"),
        _search("region", FILM, categories="general", language="ja-JP"),
        _search("files", QUERY, categories="files"),
        _search("brave", QUERY, engines="brave"),
        _search("empty", NO_RESULT, engines="wikicommons.files"),
    ),
)
