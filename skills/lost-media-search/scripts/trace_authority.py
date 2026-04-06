# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx"]
# ///
"""
Cross-reference a creator across authority databases.

Traces identities through VIAF, Library of Congress, MusicBrainz, Wikidata,
and HathiTrust to build a unified authority profile. Start from any identifier
(name, VIAF ID, MusicBrainz ID, or LCCN).

Usage:
    uv run trace_authority.py --name "Stephen King"
    uv run trace_authority.py --viaf 97006051
    uv run trace_authority.py --mbid 8cb78bf0-cb59-481e-b4da-f7c36ea0139a
    uv run trace_authority.py --lccn n79063992
"""

import argparse
import json
import logging
import sys
import time

import httpx

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    stream=sys.stderr,
)
log = logging.getLogger(__name__)

USER_AGENT = "lost-media-research/1.0 (github.com/lawriec/lost-media-search-plugin)"

# Source code to readable name mapping
SOURCE_NAMES = {
    "LC": "Library of Congress",
    "BNF": "Biblioth\u00e8que nationale de France",
    "DNB": "Deutsche Nationalbibliothek",
    "NDL": "National Diet Library (Japan)",
    "NLA": "National Library of Australia",
    "WKP": "Wikidata",
    "ISNI": "ISNI",
    "BLBNB": "British Library",
    "NTA": "National Library of the Netherlands",
    "SUDOC": "SUDOC (France)",
    "BNE": "Biblioteca Nacional de Espa\u00f1a",
    "NKC": "National Library of Czech Republic",
    "SELIBR": "National Library of Sweden",
    "LAC": "Library and Archives Canada",
    "KRNLK": "National Library of Korea",
}


class RateLimiter:
    def __init__(self, min_interval: float = 1.1):
        self.min_interval = min_interval
        self.last_request = 0.0

    def wait(self):
        elapsed = time.monotonic() - self.last_request
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self.last_request = time.monotonic()


rate_limiter = RateLimiter()


def safe_get(client: httpx.Client, url: str, **kwargs) -> httpx.Response | None:
    """Make a rate-limited GET request, returning None on failure."""
    rate_limiter.wait()
    log.info("GET %s", url)
    try:
        resp = client.get(url, **kwargs)
        if resp.status_code == 404:
            log.info("  -> 404 Not Found")
            return None
        resp.raise_for_status()
        return resp
    except (httpx.HTTPStatusError, httpx.TimeoutException) as e:
        log.warning("  -> Failed: %s", e)
        return None


# -----------------------------------------------------------------------
# VIAF
# -----------------------------------------------------------------------


def viaf_search(client: httpx.Client, name: str) -> str | None:
    """Search VIAF by name, return the top VIAF ID."""
    resp = safe_get(
        client,
        "https://viaf.org/viaf/search",
        params={
            "query": f'local.names all "{name}"',
            "maximumRecords": "1",
            "sortKeys": "holdingscount",
            "httpAccept": "application/json",
        },
    )
    if not resp:
        return None
    data = resp.json()
    records = data.get("searchRetrieveResponse", {}).get("records", [])
    if not records:
        return None
    viaf_id = records[0].get("record", {}).get("recordData", {}).get("viafID")
    return viaf_id


def viaf_get_links(client: httpx.Client, viaf_id: str) -> dict:
    """Fetch a VIAF record and extract all linked identifiers."""
    resp = safe_get(client, f"https://viaf.org/viaf/{viaf_id}/viaf.json")
    if not resp:
        return {}
    data = resp.json()

    # Extract primary name
    main_headings = data.get("mainHeadings", {}).get("data", [])
    if isinstance(main_headings, dict):
        main_headings = [main_headings]
    primary_name = main_headings[0].get("text", "") if main_headings else ""

    # Extract all name forms
    name_forms = []
    for h in main_headings:
        text = h.get("text", "")
        if text and text not in name_forms:
            name_forms.append(text)

    # Extract linked source identifiers
    linked = {}
    sources = data.get("sources", {}).get("source", [])
    if isinstance(sources, dict):
        sources = [sources]
    for src in sources:
        text = src.get("#text", "") if isinstance(src, dict) else str(src)
        if "|" in text:
            parts = text.split("|", 1)
            code = parts[0].strip()
            identifier = parts[1].strip()
            linked[code] = identifier

    return {
        "viaf_id": viaf_id,
        "primary_name": primary_name,
        "name_forms": name_forms[:10],
        "linked_ids": linked,
    }


# -----------------------------------------------------------------------
# Library of Congress
# -----------------------------------------------------------------------


def loc_lookup(client: httpx.Client, lccn: str) -> dict | None:
    """Fetch an authority record from the Library of Congress."""
    # Normalize LCCN
    clean_lccn = lccn.strip().replace(" ", "")
    resp = safe_get(client, f"https://id.loc.gov/authorities/names/{clean_lccn}.json")
    if not resp:
        return None

    data = resp.json()
    result = {"lccn": clean_lccn, "url": f"https://id.loc.gov/authorities/names/{clean_lccn}"}

    # Extract useful fields from the JSON-LD response
    for item in data:
        item_id = item.get("@id", "")
        if clean_lccn in item_id and not item_id.endswith(".json"):
            # Main entity
            labels = item.get("http://www.loc.gov/mads/rdf/v1#authoritativeLabel", [])
            for label in labels:
                if "@value" in label:
                    result["name"] = label["@value"]
                    break

            # Birth/death dates
            for field_key, result_key in [
                ("http://www.loc.gov/mads/rdf/v1#birthDate", "birth_date"),
                ("http://www.loc.gov/mads/rdf/v1#deathDate", "death_date"),
            ]:
                for val in item.get(field_key, []):
                    if "@value" in val:
                        result[result_key] = val["@value"]

    return result


# -----------------------------------------------------------------------
# MusicBrainz
# -----------------------------------------------------------------------


def musicbrainz_lookup(client: httpx.Client, mbid: str) -> dict | None:
    """Fetch an artist from MusicBrainz by MBID."""
    resp = safe_get(
        client,
        f"https://musicbrainz.org/ws/2/artist/{mbid}",
        params={"fmt": "json", "inc": "aliases+tags+url-rels"},
    )
    if not resp:
        return None

    data = resp.json()
    result = {
        "mbid": mbid,
        "name": data.get("name"),
        "sort_name": data.get("sort-name"),
        "type": data.get("type"),
        "country": data.get("country"),
        "disambiguation": data.get("disambiguation"),
        "url": f"https://musicbrainz.org/artist/{mbid}",
    }

    life_span = data.get("life-span", {})
    if life_span.get("begin"):
        result["begin"] = life_span["begin"]
    if life_span.get("end"):
        result["end"] = life_span["end"]

    aliases = data.get("aliases", [])
    if aliases:
        result["aliases"] = [a.get("name") for a in aliases[:10] if a.get("name")]

    # Extract external URLs from url-rels
    urls = {}
    for rel in data.get("relations", []):
        if rel.get("type") and rel.get("url", {}).get("resource"):
            urls[rel["type"]] = rel["url"]["resource"]
    if urls:
        result["external_urls"] = urls

    return result


def musicbrainz_search(client: httpx.Client, name: str) -> str | None:
    """Search MusicBrainz for an artist by name, return top MBID."""
    resp = safe_get(
        client,
        "https://musicbrainz.org/ws/2/artist",
        params={"query": f'artist:"{name}"', "fmt": "json", "limit": "1"},
    )
    if not resp:
        return None
    data = resp.json()
    artists = data.get("artists", [])
    return artists[0].get("id") if artists else None


# -----------------------------------------------------------------------
# Wikidata
# -----------------------------------------------------------------------


def wikidata_lookup(client: httpx.Client, qid: str) -> dict | None:
    """Fetch key properties from a Wikidata entity."""
    resp = safe_get(
        client,
        "https://www.wikidata.org/w/api.php",
        params={
            "action": "wbgetentities",
            "ids": qid,
            "format": "json",
            "props": "labels|descriptions|claims|sitelinks",
            "languages": "en|ja|de|fr|es|ru|zh",
        },
    )
    if not resp:
        return None

    data = resp.json()
    entity = data.get("entities", {}).get(qid, {})
    if not entity or "missing" in entity:
        return None

    result = {
        "qid": qid,
        "url": f"https://www.wikidata.org/wiki/{qid}",
    }

    # Labels
    labels = entity.get("labels", {})
    result["labels"] = {lang: v.get("value") for lang, v in labels.items()}

    # Description
    descriptions = entity.get("descriptions", {})
    if "en" in descriptions:
        result["description"] = descriptions["en"].get("value")

    # Key claims (properties)
    claims = entity.get("claims", {})
    key_props = {
        "P31": "instance_of",
        "P106": "occupation",
        "P27": "citizenship",
        "P569": "date_of_birth",
        "P570": "date_of_death",
        "P19": "place_of_birth",
        "P856": "official_website",
        "P345": "imdb_id",
        "P434": "musicbrainz_id",
        "P214": "viaf_id",
        "P244": "lccn",
        "P268": "bnf_id",
        "P227": "gnd_id",
    }
    for prop_id, key in key_props.items():
        if prop_id in claims:
            values = []
            for claim in claims[prop_id][:5]:
                snak = claim.get("mainsnak", {})
                dv = snak.get("datavalue", {})
                if dv.get("type") == "wikibase-entityid":
                    values.append(dv["value"].get("id", ""))
                elif dv.get("type") == "string":
                    values.append(dv["value"])
                elif dv.get("type") == "time":
                    values.append(dv["value"].get("time", ""))
            if len(values) == 1:
                result[key] = values[0]
            elif values:
                result[key] = values

    # Wikipedia sitelinks
    sitelinks = entity.get("sitelinks", {})
    wiki_links = {}
    for site_key, site_data in sitelinks.items():
        if site_key.endswith("wiki") and site_key != "commonswiki":
            lang = site_key.replace("wiki", "")
            wiki_links[lang] = site_data.get("title", "")
    if wiki_links:
        result["wikipedia"] = wiki_links

    return result


def wikidata_search(client: httpx.Client, name: str) -> str | None:
    """Search Wikidata for an entity by name, return top QID."""
    resp = safe_get(
        client,
        "https://www.wikidata.org/w/api.php",
        params={
            "action": "wbsearchentities",
            "search": name,
            "language": "en",
            "format": "json",
            "type": "item",
            "limit": "1",
        },
    )
    if not resp:
        return None
    data = resp.json()
    results = data.get("search", [])
    return results[0].get("id") if results else None


# -----------------------------------------------------------------------
# HathiTrust
# -----------------------------------------------------------------------


def hathitrust_lookup(client: httpx.Client, lccn: str) -> dict | None:
    """Look up HathiTrust holdings by LCCN."""
    clean = lccn.strip().replace(" ", "")
    resp = safe_get(client, f"https://catalog.hathitrust.org/api/volumes/brief/lccn/{clean}.json")
    if not resp:
        return None

    data = resp.json()
    items = data.get("items", [])
    records = data.get("records", {})

    if not items and not records:
        return None

    result = {
        "lccn": clean,
        "record_count": len(records),
        "item_count": len(items),
    }

    # Extract record info
    for _rec_id, rec_data in records.items():
        result["title"] = rec_data.get("titles", [""])[0] if rec_data.get("titles") else ""
        result["oclc"] = rec_data.get("oclcs", [""])[0] if rec_data.get("oclcs") else ""
        result["publisher"] = rec_data.get("publishDates", [""])[0] if rec_data.get("publishDates") else ""
        break

    # Item access status
    access_statuses = [item.get("usRightsString", "") for item in items[:5]]
    result["access_status"] = list(set(s for s in access_statuses if s))

    # Item URLs
    item_urls = [f"https://hdl.handle.net/2027/{item.get('htid', '')}" for item in items[:5]]
    result["item_urls"] = item_urls

    return result


# -----------------------------------------------------------------------
# Main orchestration
# -----------------------------------------------------------------------


def trace(client: httpx.Client, name: str | None, viaf_id: str | None, mbid: str | None, lccn: str | None) -> dict:
    """Trace an authority across multiple databases."""
    profile = {
        "identifiers": {},
        "sources": {},
    }

    # Step 1: Resolve to a VIAF ID if we don't have one
    if viaf_id:
        log.info("Starting from VIAF ID: %s", viaf_id)
    elif name:
        log.info("Searching VIAF for: %s", name)
        viaf_id = viaf_search(client, name)
        if viaf_id:
            log.info("Found VIAF ID: %s", viaf_id)
        else:
            log.warning("No VIAF record found for '%s'", name)
    elif mbid:
        log.info("Starting from MusicBrainz ID: %s", mbid)
        profile["identifiers"]["musicbrainz"] = mbid
    elif lccn:
        log.info("Starting from LCCN: %s", lccn)
        profile["identifiers"]["lccn"] = lccn

    # Step 2: If we have a VIAF ID, fetch all linked identifiers
    viaf_data = None
    if viaf_id:
        viaf_data = viaf_get_links(client, viaf_id)
        if viaf_data:
            profile["identifiers"]["viaf"] = viaf_id
            profile["primary_name"] = viaf_data.get("primary_name", "")
            profile["name_forms"] = viaf_data.get("name_forms", [])
            profile["viaf_url"] = f"https://viaf.org/viaf/{viaf_id}"

            # Map VIAF source codes to our identifier keys
            linked = viaf_data.get("linked_ids", {})
            if "LC" in linked:
                profile["identifiers"]["lccn"] = linked["LC"]
                if not lccn:
                    lccn = linked["LC"]
            if "WKP" in linked:
                wkp_id = linked["WKP"]
                # WKP stores the QID directly or as a Wikipedia page name
                if wkp_id.startswith("Q"):
                    profile["identifiers"]["wikidata"] = wkp_id

            # Store all VIAF-linked sources
            for code, ident in linked.items():
                source_name = SOURCE_NAMES.get(code, code)
                profile["identifiers"][f"viaf_source_{code}"] = ident
                log.info("  VIAF link: %s (%s) = %s", code, source_name, ident)

    # Step 3: Fetch from each system we have an identifier for

    # Library of Congress
    if lccn:
        log.info("Fetching Library of Congress record...")
        loc_data = loc_lookup(client, lccn)
        if loc_data:
            profile["sources"]["library_of_congress"] = loc_data
            if not profile.get("primary_name") and loc_data.get("name"):
                profile["primary_name"] = loc_data["name"]

    # MusicBrainz
    if not mbid and viaf_data:
        # Try to extract MBID from VIAF external URLs or linked data
        # VIAF doesn't always have MB links, so also try searching
        pass
    if mbid:
        log.info("Fetching MusicBrainz record...")
        mb_data = musicbrainz_lookup(client, mbid)
        if mb_data:
            profile["sources"]["musicbrainz"] = mb_data
            if not profile.get("primary_name") and mb_data.get("name"):
                profile["primary_name"] = mb_data["name"]
    elif name and not viaf_id:
        # If we couldn't find VIAF, try MusicBrainz directly
        log.info("Searching MusicBrainz directly...")
        found_mbid = musicbrainz_search(client, name)
        if found_mbid:
            profile["identifiers"]["musicbrainz"] = found_mbid
            mb_data = musicbrainz_lookup(client, found_mbid)
            if mb_data:
                profile["sources"]["musicbrainz"] = mb_data

    # Wikidata
    qid = profile["identifiers"].get("wikidata")
    if not qid and name:
        log.info("Searching Wikidata...")
        qid = wikidata_search(client, name or profile.get("primary_name", ""))
        if qid:
            profile["identifiers"]["wikidata"] = qid
    if qid:
        log.info("Fetching Wikidata record...")
        wd_data = wikidata_lookup(client, qid)
        if wd_data:
            profile["sources"]["wikidata"] = wd_data
            # Extract additional identifiers from Wikidata
            if wd_data.get("musicbrainz_id") and "musicbrainz" not in profile["identifiers"]:
                profile["identifiers"]["musicbrainz"] = wd_data["musicbrainz_id"]
            if wd_data.get("imdb_id"):
                profile["identifiers"]["imdb"] = wd_data["imdb_id"]
            if wd_data.get("gnd_id"):
                profile["identifiers"]["gnd"] = wd_data["gnd_id"]

    # HathiTrust (requires LCCN)
    if lccn:
        log.info("Checking HathiTrust holdings...")
        ht_data = hathitrust_lookup(client, lccn)
        if ht_data:
            profile["sources"]["hathitrust"] = ht_data

    # Clean up internal VIAF source keys
    profile["identifiers"] = {k: v for k, v in profile["identifiers"].items() if not k.startswith("viaf_source_")}

    # Add the VIAF-linked sources as a separate summary
    if viaf_data:
        profile["viaf_linked_sources"] = {
            code: {
                "name": SOURCE_NAMES.get(code, code),
                "id": ident,
            }
            for code, ident in viaf_data.get("linked_ids", {}).items()
        }

    return profile


def format_markdown(data: dict) -> str:
    """Convert the authority profile to human-readable markdown."""
    lines = []
    name = data.get("primary_name", "Unknown")
    lines.append(f"# Authority Profile: {name}")
    lines.append("")

    # Name forms
    name_forms = data.get("name_forms", [])
    if name_forms:
        lines.append("## Name Forms")
        for nf in name_forms:
            lines.append(f"- {nf}")
        lines.append("")

    # Identifiers
    ids = data.get("identifiers", {})
    if ids:
        lines.append("## Identifiers")
        for key, val in ids.items():
            lines.append(f"- **{key}:** `{val}`")
        lines.append("")

    # VIAF linked sources
    viaf_sources = data.get("viaf_linked_sources", {})
    if viaf_sources:
        lines.append("## VIAF Linked Sources")
        for code, info in viaf_sources.items():
            lines.append(f"- **{info['name']}** ({code}): `{info['id']}`")
        lines.append("")

    # Source details
    sources = data.get("sources", {})
    for source_name, source_data in sources.items():
        lines.append(f"## {source_name.replace('_', ' ').title()}")
        if isinstance(source_data, dict):
            for k, v in source_data.items():
                if isinstance(v, (list, dict)):
                    lines.append(f"- **{k}:** {json.dumps(v, ensure_ascii=False)}")
                else:
                    lines.append(f"- **{k}:** {v}")
        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Cross-reference a creator across authority databases.",
    )
    parser.add_argument("--name", help="Search by name")
    parser.add_argument("--viaf", help="Start from VIAF ID")
    parser.add_argument("--mbid", help="Start from MusicBrainz artist ID")
    parser.add_argument("--lccn", help="Start from Library of Congress control number")
    parser.add_argument(
        "--format",
        choices=["json", "markdown"],
        default="json",
        help="Output format (default: json)",
    )

    args = parser.parse_args()

    if not any([args.name, args.viaf, args.mbid, args.lccn]):
        parser.error("At least one of --name, --viaf, --mbid, or --lccn is required.")

    with httpx.Client(
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        timeout=30.0,
        follow_redirects=True,
    ) as client:
        result = trace(client, args.name, args.viaf, args.mbid, args.lccn)

    if args.format == "markdown":
        print(format_markdown(result))
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
