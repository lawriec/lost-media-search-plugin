"""The requests of `lmt wiki`, and the three wiki checks of `lmt doctor`.

The subjects do not change much. On the Lost Media Wiki, an old title of the article
on "The Day the Clown Cried" is a redirect, and the titles with "existence
unconfirmed" have many old titles. Wikipedia deleted the article "Heat Melts Cube".
The Lost Media Archive is on Fandom: its search is a different engine, it has no plain
text, lostmedia.fandom.com redirects to it, and a wrong path of its API gives no JSON.
"""

import re
from collections.abc import Mapping

import httpx
from lost_media_toolkit.services.wiki import CHECKED
from lost_media_toolkit.services.wiki_api import POLICY

from tests.toolkit.recorded import Recorder, Request

LOST = "https://lostmediawiki.com/w/api.php"
FANDOM = "https://lostmediaarchive.fandom.com/api.php"
WIKIPEDIA = "https://en.wikipedia.org/w/api.php"
WIKIDATA = "https://www.wikidata.org/w/api.php"
FORM = {"format": "json", "formatversion": "2"}
OLD_TITLE = (
    "The Day the Clown Cried (partially found unreleased Jerry Lewis film; 1972)"
)
OLD_TITLES = '"existence unconfirmed" commercial'
DELETED = "Heat Melts Cube"
FILM = "The Day the Clown Cried"
FIRST_REVISION = "20954246"
FANDOM_PAGE = "Chuckles The Clown"
CATEGORY = "Category:Existence unconfirmed"
NEWEST = {"prop": "revisions", "rvprop": "ids|timestamp|size", "rvslots": "main"}
WITH_TEXT = {**NEWEST, "rvprop": "ids|timestamp|size|content"}
PARTS = "wikitext|sections|externallinks|langlinks|revid"
REVISIONS = {
    "prop": "revisions|info",
    "rvprop": "ids|timestamp|user|comment|size",
    "rvlimit": "3",
}
LOG = "type|timestamp|user|comment|details"
SITE = {"meta": "siteinfo", "siprop": "general|namespaces"}
OLD_STATUSES = "redirect"
SPANISH = "https://lostmedia.fandom.com/es/api.php"
RENAMED_TWICE = (
    "Fire Emblem: Maiden of Darkness (Cancelled Nintendo 64DD game; 1997-2000)"
)
FIELDS = "labels|aliases|descriptions|claims"

# The name of a user of a wiki, also in the comment of a move.
USER = re.compile(r'("user":\s*")(?:[^"\\]|\\.)*')
MOVER = re.compile(r'("comment":\s*")[^"\\]*(?= moved page )')


def _ask(name: str, api: str, action: str, **params: str) -> Request:
    return Request(name, api, {"action": action, **params, **FORM})


def _search(name: str, api: str, words: str, what: str, limit: str) -> Request:
    return _ask(
        name,
        api,
        "query",
        list="search",
        srsearch=words,
        srwhat=what,
        srnamespace="0",
        srprop="size|timestamp|snippet|redirecttitle",
        srlimit=limit,
    )


def _current_status(answers: Mapping[str, httpx.Response]) -> Request:
    found = answers["search-old-status"].json()["query"]["search"]
    ids = "|".join(
        str(page["pageid"]) for page in found if page["snippet"].startswith("#")
    )
    return _ask("current-status", LOST, "query", pageids=ids, redirects="1", **NEWEST)


def _current_titles(answers: Mapping[str, httpx.Response]) -> Request:
    found = answers["search-titles"].json()["query"]["search"]
    ids = "|".join(str(page["pageid"]) for page in found)
    return _ask("current-titles", LOST, "query", pageids=ids, redirects="1", **NEWEST)


def _next_members(answers: Mapping[str, httpx.Response]) -> Request:
    place = answers["category"].json()["continue"]
    return _ask("category-next", LOST, "query", **_members("2"), **place)


def _members(limit: str) -> dict[str, str]:
    return {
        "list": "categorymembers",
        "cmtitle": CATEGORY,
        "cmprop": "ids|title",
        "cmlimit": limit,
    }


def _member_texts(answers: Mapping[str, httpx.Response]) -> Request:
    found = answers["category"].json()["query"]["categorymembers"]
    ids = "|".join(str(page["pageid"]) for page in found)
    return _ask("category-texts", LOST, "query", pageids=ids, **WITH_TEXT)


def _properties(answers: Mapping[str, httpx.Response]) -> Request:
    [entity] = answers["item"].json()["entities"].values()
    numbers = "|".join(
        number
        for number, claims in entity["claims"].items()
        if claims[0]["mainsnak"]["datatype"] == "external-id"
    )
    return _ask(
        "item-properties",
        WIKIDATA,
        "wbgetentities",
        ids=numbers,
        props="labels",
        languages="en|mul",
    )


RECORDER = Recorder(
    service="Wikis",
    folder="wiki",
    policy=POLICY,
    hidden=(USER, MOVER),
    requests=(
        _ask("site-lost-media", LOST, "query", **SITE),
        _ask(
            "site-wrong-path",
            "https://lostmediaarchive.fandom.com/w/api.php",
            "query",
            **SITE,
        ),
        _ask("site-fandom", FANDOM, "query", **SITE),
        _ask(
            "site-moved",
            "https://lostmedia.fandom.com/api.php",
            "query",
            **SITE,
        ),
        _ask("site-spanish", SPANISH, "query", **SITE),
        _ask("site-wikipedia", WIKIPEDIA, "query", **SITE),
        _search("search-text", LOST, "clown cried", "text", "3"),
        _search("search-titles", LOST, OLD_TITLES, "title", "5"),
        _current_titles,
        _search("search-old-status", LOST, OLD_STATUSES, "text", "3"),
        _current_status,
        _search("search-fandom", FANDOM, "clown", "text", "3"),
        _search("search-operator", LOST, "intitle:clown", "text", "50"),
        _search("search-operator-fandom", FANDOM, "intitle:clown", "text", "50"),
        _search("search-no-titles", FANDOM, "clown", "title", "3"),
        _ask(
            "search-prefix",
            FANDOM,
            "query",
            list="allpages",
            apprefix="Chuckles",
            apnamespace="0",
            aplimit="50",
        ),
        _ask(
            "search-categories",
            "https://lostdubbing.fandom.com/api.php",
            "query",
            list="allcategories",
            acprefix="Lost Mandarin",
            aclimit="50",
        ),
        _ask(
            "page-redirected",
            LOST,
            "parse",
            page=OLD_TITLE,
            prop=PARTS,
            redirects="1",
        ),
        _ask("page-many-links", WIKIPEDIA, "parse", page=FILM, prop=PARTS),
        _ask("page-missing", WIKIPEDIA, "parse", page=DELETED, prop=PARTS),
        _ask("page-section", WIKIPEDIA, "parse", page=FILM, prop=PARTS, section="3"),
        _ask("page-revision", WIKIPEDIA, "parse", oldid=FIRST_REVISION, prop=PARTS),
        _ask("page-fandom", FANDOM, "parse", page=FANDOM_PAGE, prop=PARTS),
        _ask(
            "page-plain",
            WIKIPEDIA,
            "query",
            prop="extracts",
            explaintext="1",
            titles=FILM,
        ),
        _ask(
            "page-no-plain",
            FANDOM,
            "query",
            prop="extracts",
            explaintext="1",
            titles=FANDOM_PAGE,
        ),
        _ask(
            "pages",
            LOST,
            "query",
            titles=f"{OLD_TITLE}|{DELETED}|Lost Media Wiki:About",
            redirects="1",
            **WITH_TEXT,
        ),
        _ask(
            "pages-renamed-twice",
            LOST,
            "query",
            titles=RENAMED_TWICE,
            redirects="1",
            **WITH_TEXT,
        ),
        _ask(
            "pages-of-another-wiki",
            WIKIPEDIA,
            "query",
            titles="fr:Paris",
            redirects="1",
            **WITH_TEXT,
        ),
        _ask("history", WIKIPEDIA, "query", titles=FILM, rvdir="newer", **REVISIONS),
        _ask(
            "history-redirect",
            LOST,
            "query",
            titles=OLD_TITLE,
            rvdir="older",
            **REVISIONS,
        ),
        _ask(
            "history-period",
            WIKIPEDIA,
            "query",
            titles=FILM,
            rvdir="older",
            rvstart="2006-12-31T23:59:59Z",
            rvend="2006-01-01T00:00:00Z",
            **REVISIONS,
        ),
        _ask(
            "history-empty-period",
            WIKIPEDIA,
            "query",
            titles=FILM,
            rvdir="newer",
            rvstart="1990-01-01T00:00:00Z",
            rvend="1990-06-30T23:59:59Z",
            **REVISIONS,
        ),
        _ask("history-missing", WIKIPEDIA, "query", titles=DELETED, **REVISIONS),
        _ask(
            "log",
            WIKIPEDIA,
            "query",
            list="logevents",
            letitle=DELETED,
            leprop=LOG,
            lelimit="50",
        ),
        _ask(
            "log-period",
            WIKIPEDIA,
            "query",
            list="logevents",
            letitle=DELETED,
            leprop=LOG,
            lestart="2024-11-01T23:59:59Z",
            leend="2024-11-01T00:00:00Z",
            lelimit="50",
        ),
        _ask(
            "log-move",
            LOST,
            "query",
            list="logevents",
            letitle=OLD_TITLE,
            leprop=LOG,
            lelimit="1",
        ),
        _ask("category", LOST, "query", **_members("2")),
        _next_members,
        _member_texts,
        _ask(
            "item",
            WIKIDATA,
            "wbgetentities",
            props=FIELDS,
            sites="enwiki",
            titles=FILM,
            normalize="1",
        ),
        _properties,
        _ask(
            "item-no-article",
            WIKIDATA,
            "wbgetentities",
            props=FIELDS,
            sites="enwiki",
            titles="Jim Hensen puppeteer",
            normalize="1",
        ),
        _ask("item-no-number", WIKIDATA, "wbgetentities", ids="Q99999999999"),
        _ask(
            "item-matches",
            WIKIDATA,
            "wbsearchentities",
            search="Jim Henson",
            language="en",
            uselang="en",
            limit="5",
        ),
        *(
            _ask(
                f"check-{name.lower().replace(' ', '-')}",
                api,
                "query",
                list="search",
                srsearch="cartoon",
                srlimit="1",
                srprop="",
            )
            for name, api in CHECKED.items()
        ),
    ),
)
