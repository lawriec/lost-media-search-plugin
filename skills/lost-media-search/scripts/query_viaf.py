# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx"]
# ///
"""
Query the VIAF (Virtual International Authority File) API.

Searches for authority records and extracts linked identifiers across national
libraries (Library of Congress, BnF, Deutsche Nationalbibliothek, MusicBrainz, etc.).

Usage:
    uv run query_viaf.py search "Stephen King"
    uv run query_viaf.py lookup 97006051
    uv run query_viaf.py links 97006051
"""

import argparse
import json
import logging
import os
import sys
import time

import httpx

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    stream=sys.stderr,
)
log = logging.getLogger(__name__)

BASE_URL = "https://viaf.org/viaf"
USER_AGENT = "lost-media-research/1.0 (github.com/lawriec/lost-media-search-plugin)"

# Mapping of VIAF source codes to human-readable names
SOURCE_NAMES = {
    "LC": "Library of Congress",
    "BNF": "Biblioth\u00e8que nationale de France",
    "DNB": "Deutsche Nationalbibliothek",
    "NKC": "National Library of Czech Republic",
    "BNE": "Biblioteca Nacional de Espa\u00f1a",
    "NLP": "National Library of Poland",
    "NDL": "National Diet Library (Japan)",
    "NLA": "National Library of Australia",
    "NUKAT": "NUKAT (Poland)",
    "SUDOC": "SUDOC (France)",
    "BIBSYS": "BIBSYS (Norway)",
    "NSK": "National and University Library (Croatia)",
    "SELIBR": "National Library of Sweden",
    "ISNI": "ISNI",
    "WKP": "Wikidata",
    "JPG": "J. Paul Getty Research Institute",
    "BLBNB": "British Library",
    "NII": "National Institute of Informatics (Japan)",
    "PTBNP": "Biblioteca Nacional de Portugal",
    "ERRR": "National Library of Estonia",
    "LAC": "Library and Archives Canada",
    "RERO": "RERO (Switzerland)",
    "BAV": "Vatican Library",
    "CAOONL": "Library and Archives Canada (old)",
    "N6I": "National Library of Ireland",
    "SWNL": "Swiss National Library",
    "LNB": "National Library of Latvia",
    "NTA": "National Library of the Netherlands",
    "KRNLK": "National Library of Korea",
    "DE633": "German National Library of Science and Technology",
}


class RateLimiter:
    def __init__(self, min_interval: float = 0.5):
        self.min_interval = min_interval
        self.last_request = 0.0

    def wait(self):
        elapsed = time.monotonic() - self.last_request
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self.last_request = time.monotonic()


rate_limiter = RateLimiter()


def make_request(client: httpx.Client, url: str, params: dict | None = None) -> dict:
    """Make a rate-limited request, returning parsed JSON."""
    rate_limiter.wait()
    log.info("GET %s", url)
    resp = client.get(url, params=params or {})
    resp.raise_for_status()
    return resp.json()


def do_search(client: httpx.Client, name: str, limit: int) -> dict:
    """Search VIAF by name."""
    url = f"{BASE_URL}/search"
    params = {
        "query": f'local.names all "{name}"',
        "maximumRecords": str(limit),
        "startRecord": "1",
        "sortKeys": "holdingscount",
        "httpAccept": "application/json",
    }
    data = make_request(client, url, params)

    # Parse the search response
    search_results = data.get("searchRetrieveResponse", {})
    num_records = int(search_results.get("numberOfRecords", 0))
    records_raw = search_results.get("records", [])

    results = []
    for rec in records_raw:
        record_data = rec.get("record", {}).get("recordData", {})
        viaf_id = record_data.get("viafID")
        # Main headings can be a list or a single dict
        headings = record_data.get("mainHeadings", {}).get("data", [])
        if isinstance(headings, dict):
            headings = [headings]

        name_forms = []
        sources = []
        for h in headings:
            text = h.get("text", "")
            if text and text not in name_forms:
                name_forms.append(text)
            src_list = h.get("sources", {}).get("s", [])
            if isinstance(src_list, str):
                src_list = [src_list]
            elif isinstance(src_list, dict):
                src_list = [src_list.get("#text", src_list.get("", ""))]
            for s in src_list:
                src_code = s if isinstance(s, str) else str(s)
                if src_code and src_code not in sources:
                    sources.append(src_code)

        results.append(
            {
                "viaf_id": viaf_id,
                "name_forms": name_forms[:5],
                "source_count": len(sources),
                "sources": sources,
            }
        )

    return {
        "query": name,
        "total_count": num_records,
        "returned_count": len(results),
        "results": results,
    }


def do_lookup(client: httpx.Client, viaf_id: str) -> dict:
    """Fetch the full VIAF authority record."""
    url = f"{BASE_URL}/{viaf_id}/viaf.json"
    data = make_request(client, url)
    return {"viaf_id": viaf_id, "data": data}


def _extract_source_ids(data: dict) -> dict:
    """Extract linked identifiers from a VIAF record."""
    links = {}

    # Method 1: from the sources array
    sources = data.get("sources", {}).get("source", [])
    if isinstance(sources, dict):
        sources = [sources]
    for src in sources:
        text = src.get("#text", "") if isinstance(src, dict) else str(src)
        if "|" in text:
            parts = text.split("|", 1)
            code = parts[0].strip()
            identifier = parts[1].strip()
            name = SOURCE_NAMES.get(code, code)
            links[code] = {"name": name, "id": identifier}

    # Method 2: from xLinks / justLinks if available
    x_links = data.get("xLinks", {})
    for key, val in x_links.items():
        if key.startswith("xLink") or key == "Wikipedia":
            continue
        if isinstance(val, str) and val.startswith("http"):
            links.setdefault(key, {})["url"] = val
        elif isinstance(val, list):
            for item in val:
                if isinstance(item, str) and item.startswith("http"):
                    links.setdefault(key, {}).setdefault("urls", []).append(item)

    # Extract specific well-known IDs
    well_known = {}
    for code, info in links.items():
        entry = {"source_name": info.get("name", code)}
        if "id" in info:
            entry["id"] = info["id"]
        if "url" in info:
            entry["url"] = info["url"]
        if "urls" in info:
            entry["urls"] = info["urls"]
        well_known[code] = entry

    return well_known


def do_links(client: httpx.Client, viaf_id: str) -> dict:
    """Extract just the linked identifiers from a VIAF record."""
    lookup = do_lookup(client, viaf_id)
    data = lookup["data"]

    # Get the primary heading
    main_headings = data.get("mainHeadings", {}).get("data", [])
    if isinstance(main_headings, dict):
        main_headings = [main_headings]
    primary_name = main_headings[0].get("text", "") if main_headings else ""

    linked_ids = _extract_source_ids(data)

    return {
        "viaf_id": viaf_id,
        "primary_name": primary_name,
        "viaf_url": f"https://viaf.org/viaf/{viaf_id}",
        "linked_identifiers": linked_ids,
        "source_count": len(linked_ids),
    }


def format_markdown(data: dict) -> str:
    """Convert JSON output to human-readable markdown."""
    lines = []

    if "results" in data:
        lines.append(f'# VIAF Search: "{data["query"]}"')
        lines.append(f"**Results:** {data['returned_count']} of {data['total_count']}")
        lines.append("")
        for i, r in enumerate(data["results"], 1):
            names = ", ".join(r["name_forms"]) if r["name_forms"] else "?"
            lines.append(f"{i}. **{names}** (VIAF: {r['viaf_id']}, {r['source_count']} sources)")
    elif "linked_identifiers" in data:
        lines.append(f"# VIAF Links: {data['primary_name']}")
        lines.append(f"**VIAF ID:** [{data['viaf_id']}]({data['viaf_url']})")
        lines.append(f"**Linked sources:** {data['source_count']}")
        lines.append("")
        for code, info in data["linked_identifiers"].items():
            name = info.get("source_name", code)
            ident = info.get("id", "")
            url = info.get("url", "")
            line = f"- **{name}** ({code})"
            if ident:
                line += f": `{ident}`"
            if url:
                line += f" [{url}]({url})"
            lines.append(line)
    elif "data" in data:
        lines.append(f"# VIAF Lookup: {data['viaf_id']}")
        lines.append("```json")
        lines.append(json.dumps(data["data"], indent=2, ensure_ascii=False))
        lines.append("```")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Query the VIAF authority file API.",
    )
    parser.add_argument(
        "--format",
        choices=["json", "markdown"],
        default="json",
        help="Output format (default: json)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search VIAF by name")
    p_search.add_argument("name", help="Name to search for")
    p_search.add_argument("--limit", type=int, default=10, help="Max results (default: 10)")

    p_lookup = sub.add_parser("lookup", help="Fetch full VIAF record")
    p_lookup.add_argument("viaf_id", help="VIAF ID")

    p_links = sub.add_parser("links", help="Extract linked identifiers from VIAF record")
    p_links.add_argument("viaf_id", help="VIAF ID")

    args = parser.parse_args()

    with httpx.Client(
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        timeout=30.0,
    ) as client:
        if args.command == "search":
            result = do_search(client, args.name, args.limit)
        elif args.command == "lookup":
            result = do_lookup(client, args.viaf_id)
        elif args.command == "links":
            result = do_links(client, args.viaf_id)
        else:
            parser.print_help()
            sys.exit(1)

    if args.format == "markdown":
        print(format_markdown(result))
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
