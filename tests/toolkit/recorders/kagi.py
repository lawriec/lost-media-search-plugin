"""The requests of `lmt search`, as the command sends them.

The subjects are the missing episodes of Doctor Who, and the Japanese cartoon
`黄金バット` for the region. The word of the empty list is on no page. The requests for
images and podcasts have the field `limit`, which the command does not send: the first
gives about 280 rows, and the texts of the second hold mail addresses of people.
One recording costs about 0.13 USD. The key comes from KAGI_API_KEY.
"""

import dataclasses
from collections.abc import Mapping

import httpx
from lost_media_toolkit.models import config
from lost_media_toolkit.models.search import IMAGES, NEWS, PODCASTS, VIDEOS, Query
from lost_media_toolkit.models.site_sets import SITE_SETS
from lost_media_toolkit.services import kagi

from tests.toolkit.recorded import Recorder, Request, Step

EPISODES = Query("Doctor Who missing episodes")
NO_PAGE = Query('"lmt-no-result-9f3b1c7d2a"')
IMAGE_ROWS, PODCAST_ROWS = 25, 5


def _request(name: str, query: Query, key: str | None = None, **more: object) -> Step:
    """Give the step of one request. With no key, it sends nothing."""

    def step(_: Mapping[str, httpx.Response]) -> Request:
        headers = {"Authorization": f"Bearer {key or config.require_kagi_key()}"}
        body = {**kagi.request_body(query), **more}
        return Request(name, kagi.URL, headers=headers, body=body)

    return step


def _episodes(**changes: object) -> Query:
    return dataclasses.replace(EPISODES, **changes)


RECORDER = Recorder(
    service="Kagi",
    folder="kagi",
    requests=(
        _request("web", EPISODES),
        _request("web-page-2", _episodes(page=2)),
        _request("images", _episodes(kind=IMAGES), limit=IMAGE_ROWS),
        _request("videos", _episodes(kind=VIDEOS)),
        _request("podcasts", _episodes(kind=PODCASTS), limit=PODCAST_ROWS),
        _request("news", _episodes(kind=NEWS)),
        _request("region", Query("黄金バット", region="JP")),
        _request("sites", _episodes(sites=SITE_SETS["wikis"].hosts)),
        _request("empty", NO_PAGE),
        _request("bad-region", _episodes(region="ZZ")),
        _request("bad-key", EPISODES, key="lmt-wrong-key"),
    ),
)
