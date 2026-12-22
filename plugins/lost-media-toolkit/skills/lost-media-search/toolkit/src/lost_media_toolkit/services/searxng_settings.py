"""The settings of the local SearXNG: its engines, its time limit and its plugins.

An engine is on when it needs no key and helps to find lost media, and when its
answers go with the query. The engines of a region are on only for that region.
"""

from typing import Any

# The code of each of these engines solves the captcha or the challenge of its site.
# A captcha is a refusal, so the toolkit does not load them.
CHALLENGE_ENGINES = (
    "ayo",
    "duckduckgo web",
    "magnific",
    "mojeek",
    "mojeek images",
    "mojeek news",
    "seekninja",
    "startpage",
    "startpage images",
    "startpage news",
    "tiger",
    "tiger news",
)
# These indexes have pages of the full web. When none of them answers, an empty
# result does not show that the web has no page.
LARGE_INDEXES = ("google cse", "yahoo", "duckduckgo", "qwant", "yandex")
# DuckDuckGo, Yahoo and Qwant share the index of Bing, so only one of them counts more.
HEAVY = ("google cse", "yahoo", "yandex")
# These engines also give pages that have only one word of the query.
LIGHT = (
    *("bilibili", "encyclosearch", "fynd", "neocities", "purili", "wiby"),
    "yahoo news",
)
WEIGHTS = {**dict.fromkeys(HEAVY, 2.0), **dict.fromkeys(LIGHT, 0.2)}
# SearXNG has the engines of these lists, and does not ask them by default.
LARGE_WEB = ("yahoo", "qwant", "yandex", "keenable", "xprivo", "mwmbl", "readerfunded")
OTHER_WEB = ("fynd", "luxxle", "purili", "zapmeta")
OLD_AND_SMALL_WEB = ("wiby", "neocities", "rawweb", "searchmysite", "unobtanium")
FORUMS_AND_BOOKS = ("boardreader", "encyclosearch", "openlibrary")
VIDEOS = (
    *("bilibili", "bitchute", "odysee", "rumble"),
    *("findfiles videos", "luxxle videos", "qwant videos"),
)
FILES = ("1337x", "btdigg", "findfiles", "nyaa", "tokyotoshokan")
IMAGES = (
    *("artstation", "deviantart", "flickr", "imgur", "ipernity", "openverse"),
    *("findfiles images", "luxxle images", "qwant images", "yandex images"),
)
NEWS_AND_MUSIC = ("luxxle news", "qwant news", "yahoo news", "findfiles music")
MORE_ENGINES = (
    *(*LARGE_WEB, *OTHER_WEB, *OLD_AND_SMALL_WEB, *FORUMS_AND_BOOKS),
    *(*VIDEOS, *FILES, *IMAGES, *NEWS_AND_MUSIC),
)
CHINESE = (
    *("360search", "baidu", "quark", "sogou"),
    *("360search videos", "acfun", "iqiyi", "sogou videos"),
    *("baidu images", "quark images", "chinaso news", "sina", "sogou wechat"),
)
GERMAN = ("fastbot", "mediathekviewweb", "reloado", "tagesschau")
REGION_ENGINES = {
    "at": GERMAN,
    "ch": GERMAN,
    "cn": CHINESE,
    "cz": ("seznam",),
    "de": GERMAN,
    "fr": ("ina",),
    "hk": CHINESE,
    "it": ("ansa", "il post"),
    "jp": ("pixiv",),
    "kr": ("naver", "naver images", "naver news"),
    "no": ("abcnyheter",),
    "ru": ("yandex music",),
    "tw": CHINESE,
}
OFF = (
    # These engines are for words and money, which are no web search.
    *("currency", "dictzone", "lingva", "mymemory translated"),
    # The answers of Bing have no relation to the query.
    "bing",
    # Brave gives a redirect with no host in place of the address of each page.
    "brave",
    # The site has a new form, and the engine finds nothing in it.
    "solidtorrents",
)
# The engine of SearXNG for INA leaves out the first page. The next pages have another
# form, so this one reads only the first page.
INA = {
    "engine": "xpath",
    "categories": "videos",
    "search_url": "https://www.ina.fr/ajax/recherche?q={query}&espace=1"
    "&sort=pertinence&order=desc&offset=0&modified=size",
    "results_xpath": '//div[contains(@class, "js-search-hits")]',
    "url_xpath": ".//a/@href",
    "title_xpath": './/div[contains(@class, "title-bloc-small")]',
    "content_xpath": './/div[contains(@class, "sous-titre-fonction")]',
}


def _engines() -> list[dict[str, Any]]:
    engines: dict[str, dict[str, Any]] = {
        name: {"disabled": False, "inactive": False} for name in MORE_ENGINES
    }
    for names in REGION_ENGINES.values():
        engines |= {name: {"disabled": True, "inactive": False} for name in names}
    engines |= {name: {"disabled": True} for name in OFF}
    engines |= {name: {"inactive": True} for name in CHALLENGE_ENGINES}
    # Radio Browser looks up a host name at the start, around the proxy of a region.
    engines["radio browser"] = {"inactive": True}
    engines["ina"] |= INA
    # By default, these engines give a box for a web page, and nothing in the results.
    engines |= {name: {"display_type": ["list"]} for name in ("wikipedia", "wikidata")}
    return [{"name": name, **values} for name, values in engines.items()]


# A search waits for its slowest engine. Some engines need 3 to 7 seconds, and an
# engine that needs more than this limit stays out of the answer.
TIME_LIMIT = 8.0
SETTINGS: dict[str, Any] = {
    "search": {"formats": ["html", "json"]},
    "outgoing": {"request_timeout": TIME_LIMIT, "max_request_timeout": TIME_LIMIT},
    # One plugin removes parts of an address that an old forum needs, and the others
    # give answers that are no result, such as a time or a sum.
    "plugins": {},
    "engines": _engines(),
}
