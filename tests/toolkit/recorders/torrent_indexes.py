"""The requests of `lmt torrent search`: two for each index, and page 2 of two.

The subject is the free film Sintel of the Blender Foundation. The other word is in no
torrent, and it is one word, because Filemood changes a word with a hyphen.
"""

import re

from lost_media_toolkit.services.torrent_indexes import INDEXES

from tests.toolkit.recorded import Recorder, Request

FILM = "sintel"
NOTHING = "lmtnoresult9f3b1c7d2a"

RECORDER = Recorder(
    service="Torrent indexes",
    folder="torrent-indexes",
    requests=tuple(
        Request(f"{index.name}-{name}", index.url, {**index.params, "q": words})
        for name, words in (("film", FILM), ("nothing", NOTHING))
        for index in INDEXES.values()
    )
    + tuple(
        Request(
            f"{index.name}-film-2", index.url, {**index.params, "q": FILM, **turn(2)}
        )
        for index in INDEXES.values()
        if (turn := index.turn)
    ),
    hidden=(
        # The person who uploaded a torrent, in the answer of The Pirate Bay.
        re.compile(r'("username":\s*")[^"]+'),
        # The ID of the request that Cloudflare puts into a page of Filemood.
        re.compile(r"(__CF\$cv\$params=\{r:'|\?ray=)[0-9a-f]+"),
        # The key of Bitsearch for its counter of visits.
        re.compile(r'(data-api-key=")[^"]+'),
    ),
)
