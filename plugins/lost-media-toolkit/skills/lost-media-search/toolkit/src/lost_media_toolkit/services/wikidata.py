"""The item of Wikidata for a person or a work: its names and its external IDs."""

import re
from typing import Any

from lost_media_toolkit.client import http, terminal
from lost_media_toolkit.models.errors import InvalidInputError, ToolkitError
from lost_media_toolkit.services import wiki_api

API = "https://www.wikidata.org/w/api.php"
PAGE = "https://www.wikidata.org/wiki/"
ITEM = re.compile(r"[Qq][1-9][0-9]*")
LABEL_LANGUAGES = ("en", "mul")
MOST_MATCHES = 5
MOST_PROPERTIES = 50
CACHE_NAME = "wikidata-properties.json"
FIELDS = "labels|aliases|descriptions|claims"
NO_ITEM = "no-such-entity"
HOST = "www.wikidata.org"
# The title of a work, the native label, and the name of a person in the own language.
ORIGINAL = ("P1476", "P1705", "P1559")

type Row = dict[str, Any]


def item(client: http.Client, name: str, host: str) -> Row:
    """Give the item of an article or of a Q number, or the items that can fit.

    `host` is the wiki that has the article.
    """
    params = {"action": "wbgetentities", "props": FIELDS}
    language = LABEL_LANGUAGES[0]
    if ITEM.fullmatch(name):
        params["ids"] = name.upper()
    else:
        wiki = wiki_api.open_wiki(client, host)
        if not wiki_api.is_wikimedia(wiki.name):
            message = f"Wikidata has no articles of {wiki.name}."
            raise InvalidInputError(
                message,
                not_done="the command did not look for the item.",
                next_step="give --wiki with a Wikipedia, such as ja.wikipedia.org, or "
                "give a Q number.",
                code="invalid_input",
            )
        language = wiki.language
        params |= {"sites": wiki.site, "titles": name, "normalize": "1"}
    answer = wiki_api.ask(client, API, params, allow=(NO_ITEM,))
    for entity in answer.get("entities", {}).values():
        if "missing" not in entity:
            return _facts(client, entity, language)
    return {
        "wiki": HOST,
        "id": None,
        "url": None,
        "label": None,
        "description": None,
        "names": [],
        "external_ids": [],
        "matches": _matches(client, name, language),
    }


def _facts(client: http.Client, entity: Row, language: str) -> Row:
    labels, others = entity["labels"], entity["aliases"]
    names = [
        {**_text(claim["mainsnak"]["datavalue"]["value"]), "kind": "original"}
        for number in ORIGINAL
        for claim in entity["claims"].get(number, [])
        if "datavalue" in claim["mainsnak"]
    ]
    names += [{**label, "kind": "label"} for label in labels.values()]
    names += [{**name, "kind": "alias"} for each in others.values() for name in each]
    found = [
        (claim["mainsnak"]["property"], claim["mainsnak"]["datavalue"]["value"])
        for claims in entity["claims"].values()
        for claim in claims
        if claim["mainsnak"].get("datatype") == "external-id"
        and "datavalue" in claim["mainsnak"]
    ]
    # The oldest properties have the low numbers, and they are the large databases.
    found.sort(key=lambda each: int(each[0].removeprefix("P")))
    property_names = _property_names(client, [number for number, _ in found])
    return {
        "wiki": HOST,
        "id": entity["id"],
        "url": f"{PAGE}{entity['id']}",
        "label": _in_a_language(labels, language),
        "description": _in_a_language(entity["descriptions"], language),
        "names": names,
        "external_ids": [
            {"property": number, "name": property_names.get(number), "value": value}
            for number, value in found
        ],
        "matches": [],
    }


def _text(value: Row) -> Row:
    return {"language": value["language"], "value": value["text"]}


def _in_a_language(texts: dict[str, Row], language: str) -> str | None:
    """Give a text in English, in the given language, or else in any language."""
    for each in (*LABEL_LANGUAGES, language, *texts):
        if each in texts:
            return texts[each]["value"]
    return None


def _property_names(client: http.Client, numbers: list[str]) -> dict[str, str]:
    """Give the name of each property.

    The state folder keeps the names, because they are the same for each item.
    """
    names = wiki_api.read_kept(CACHE_NAME)
    new = [number for number in dict.fromkeys(numbers) if number not in names]
    try:
        for start in range(0, len(new), MOST_PROPERTIES):
            params = {
                "action": "wbgetentities",
                "ids": "|".join(new[start : start + MOST_PROPERTIES]),
                "props": "labels",
                "languages": "|".join(LABEL_LANGUAGES),
            }
            data = wiki_api.ask(client, API, params)
            for number, entity in data["entities"].items():
                name = _in_a_language(entity["labels"], LABEL_LANGUAGES[0])
                if name is not None:
                    names[number] = name
    except ToolkitError as error:
        terminal.warn(
            f"some IDs have no name of their database: {error.message} "
            f"{PAGE}Property:<number> gives each name."
        )
    if new:
        wiki_api.write_kept(CACHE_NAME, names)
    return names


def _matches(client: http.Client, name: str, language: str) -> list[Row]:
    params = {
        "action": "wbsearchentities",
        "search": name,
        "language": language,
        "uselang": LABEL_LANGUAGES[0],
        "limit": str(MOST_MATCHES),
    }
    return [
        {
            "id": match["id"],
            "url": f"{PAGE}{match['id']}",
            "label": match.get("label"),
            "description": match.get("description"),
        }
        for match in wiki_api.ask(client, API, params)["search"]
    ]
