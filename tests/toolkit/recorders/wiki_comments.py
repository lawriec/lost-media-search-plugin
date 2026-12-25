"""The requests of `lmt wiki comments`.

On the Lost Media Wiki, an old article on Magical Suite Prism Nana has comments with
replies, and a person edited a comment of the article on Noddy. On Fandom, an article on
dubs has some comments, and the one on SpongeBob SquarePants has almost 1,000.
"""

import json
from collections.abc import Mapping

import httpx
from lost_media_toolkit.services.wiki_api import POLICY

from tests.toolkit.recorded import Recorder, Request
from tests.toolkit.trimmed import Members, article_comments, fandom, revisions

LOST = "https://lostmediawiki.com/w/api.php"
ARCHIVE = "https://lostmediaarchive.fandom.com"
SPONGEBOB = "https://spongebob.fandom.com"
ANIME = "Magical Suite Prism Nana (partially found anime OVA series; 2015-2016)"
EDITED = "Noddy (partially lost ITV children's stop-motion series; 1975-1976)"
DUBS = "Mickey Mouse Clubhouse: Mickeys Great Clubhouse Hunt Dubs"
POPULAR = "SpongeBob SquarePants (character)"
NO_ARTICLE = "No such article for lmt"
MEMBERS = Members()
FORM = {"format": "json", "formatversion": "2"}


def _titles(name: str, api: str, *titles: str) -> Request:
    params = {
        "action": "query",
        "prop": "revisions",
        "rvprop": "ids|timestamp|size",
        "rvslots": "main",
        "titles": "|".join(titles),
        "redirects": "1",
        **FORM,
    }
    return Request(name, api, params)


def _pages(name: str, title: str) -> Request:
    query = (
        f"[[Comment on:: {title}]] OR [[Reply to.Comment on:: {title}]]"
        "|?Comment on|?Reply to|?Comment title of|?Creation date"
        "|sort=Creation date|order=asc|limit=500|offset=0"
    )
    params = {"action": "ask", "api_version": "3", "query": query, **FORM}
    return Request(name, LOST, params)


def _names(answer: httpx.Response) -> str:
    results = json.loads(answer.text)["query"]["results"]
    return "|".join(name for row in results for name in row)


def _texts(name: str, found: str, most: int | None = None) -> Request:
    params = {
        "action": "query",
        "prop": "revisions",
        "rvslots": "main",
        "rvprop": "ids|user|timestamp|content",
        "titles": found,
        **FORM,
    }
    return Request(name, LOST, params, trim=revisions(MEMBERS, most))


def _anime_texts(answers: Mapping[str, httpx.Response]) -> Request:
    return _texts("texts", _names(answers["pages"]))


def _edited_texts(answers: Mapping[str, httpx.Response]) -> Request:
    return _texts("edited-texts", _names(answers["edited-pages"]), most=2)


def _first_author(answers: Mapping[str, httpx.Response]) -> Request:
    pages = json.loads(answers["edited-texts"].text)["query"]["pages"]
    title = next(each["title"] for each in pages if each["revisions"][0]["parentid"])
    params = {
        "action": "query",
        "prop": "revisions",
        "rvprop": "user",
        "rvdir": "newer",
        "rvlimit": "1",
        "titles": title,
        **FORM,
    }
    return Request("edited-author", LOST, params, trim=revisions(MEMBERS))


def _fandom(name: str, wiki: str, title: str, page: str, replies: int) -> Request:
    params = {
        "controller": "ArticleCommentsController",
        "method": "getComments",
        "title": title,
        "namespace": "0",
        "hideDeleted": "true",
        "page": page,
    }
    trim = fandom(MEMBERS, article_comments(2, replies))
    return Request(name, f"{wiki}/wikia.php", params, trim=trim)


RECORDER = Recorder(
    service="The comments of wiki articles",
    folder="wiki-comments",
    policy=POLICY,
    requests=(
        _titles("titles", LOST, ANIME, NO_ARTICLE, "Talk:Main Page"),
        _pages("pages", ANIME),
        _anime_texts,
        _titles("edited-title", LOST, EDITED),
        _pages("edited-pages", EDITED),
        _edited_texts,
        _first_author,
        _titles("fandom-titles", f"{ARCHIVE}/api.php", DUBS),
        _fandom("fandom", ARCHIVE, DUBS, "0", 2),
        _fandom("fandom-first", SPONGEBOB, POPULAR, "0", 1),
        _fandom("fandom-last", SPONGEBOB, POPULAR, "48", 1),
        _fandom("fandom-none", ARCHIVE, NO_ARTICLE, "0", 0),
    ),
)
