# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx"]
# ///
"""
Query the MusicBrainz API for music metadata.

Handles Lucene query syntax, enforced 1 req/sec rate limiting, pagination, and
search-to-detail chaining. Use this instead of raw WebFetch calls to MusicBrainz.

Usage:
    uv run query_musicbrainz.py search recording "artist:radiohead AND recording:creep"
    uv run query_musicbrainz.py search release "release:abbey road AND artist:beatles"
    uv run query_musicbrainz.py search artist "led zeppelin"
    uv run query_musicbrainz.py lookup <mbid> --type recording --includes artists,releases
    uv run query_musicbrainz.py chain "artist:radiohead AND recording:creep" --type recording --includes artists,releases
"""

import argparse
import json
import logging
import sys
import time

import httpx

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s",
    stream=sys.stderr,
)
log = logging.getLogger(__name__)

BASE_URL = "https://musicbrainz.org/ws/2"
USER_AGENT = "lost-media-research/1.0 (github.com/lawriec/lost-media-search-plugin)"
VALID_ENTITIES = ["recording", "release", "artist", "release-group", "work", "label"]
VALID_INCLUDES = [
    "artists", "releases", "recordings", "release-groups", "labels",
    "works", "tags", "ratings", "media", "isrcs", "artist-credits",
    "aliases", "annotation", "url-rels", "artist-rels", "release-rels",
    "recording-rels", "work-rels", "label-rels",
]


class RateLimiter:
    """Enforce minimum interval between requests."""

    def __init__(self, min_interval: float = 1.1):
        self.min_interval = min_interval
        self.last_request = 0.0

    def wait(self):
        elapsed = time.monotonic() - self.last_request
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self.last_request = time.monotonic()


rate_limiter = RateLimiter()


def make_request(client: httpx.Client, url: str, params: dict) -> dict:
    """Make a rate-limited request to MusicBrainz, returning parsed JSON."""
    params["fmt"] = "json"
    rate_limiter.wait()
    log.info("GET %s %s", url, {k: v for k, v in params.items() if k != "fmt"})
    resp = client.get(url, params=params)

    if resp.status_code == 429:
        retry_after = int(resp.headers.get("Retry-After", 5))
        log.warning("Rate limited. Waiting %ds...", retry_after)
        time.sleep(retry_after)
        rate_limiter.wait()
        resp = client.get(url, params=params)

    if resp.status_code == 503:
        log.warning("Service unavailable. Waiting 10s...")
        time.sleep(10)
        rate_limiter.wait()
        resp = client.get(url, params=params)

    resp.raise_for_status()
    return resp.json()


def do_search(client: httpx.Client, entity: str, query: str,
              limit: int, offset: int, max_pages: int) -> dict:
    """Search MusicBrainz, optionally paginating through multiple pages."""
    url = f"{BASE_URL}/{entity}"
    all_results = []
    total_count = None
    current_offset = offset

    for page in range(max_pages):
        params = {"query": query, "limit": limit, "offset": current_offset}
        data = make_request(client, url, params)

        # The response key varies by entity type
        key = entity + "s" if not entity.endswith("s") else entity
        # MusicBrainz uses plural forms and hyphenated keys
        key_map = {
            "recording": "recordings",
            "release": "releases",
            "artist": "artists",
            "release-group": "release-groups",
            "work": "works",
            "label": "labels",
        }
        results_key = key_map.get(entity, entity + "s")
        items = data.get(results_key, [])

        if total_count is None:
            total_count = data.get("count", len(items))

        all_results.extend(items)
        log.info("Page %d: got %d results (total: %d)", page + 1, len(items), total_count)

        # Stop if we've retrieved all results or this page was short
        if len(items) < limit or current_offset + len(items) >= total_count:
            break

        current_offset += limit

    return {
        "query": query,
        "entity_type": entity,
        "total_count": total_count,
        "returned_count": len(all_results),
        "results": all_results,
    }


def do_lookup(client: httpx.Client, mbid: str, entity: str,
              includes: list[str] | None) -> dict:
    """Look up a MusicBrainz entity by MBID with optional includes."""
    url = f"{BASE_URL}/{entity}/{mbid}"
    params = {}
    if includes:
        params["inc"] = "+".join(includes)
    data = make_request(client, url, params)
    return {"mbid": mbid, "entity_type": entity, "data": data}


def do_chain(client: httpx.Client, query: str, entity: str,
             includes: list[str] | None, limit: int) -> dict:
    """Search, take the top result, and fetch its full detail."""
    search_result = do_search(client, entity, query, limit=limit, offset=0, max_pages=1)
    results = search_result.get("results", [])

    if not results:
        return {
            "query": query,
            "entity_type": entity,
            "error": "No results found",
            "search": search_result,
        }

    top = results[0]
    mbid = top.get("id")
    score = top.get("score", "?")
    log.info("Top result: %s (score: %s) — fetching detail...", mbid, score)

    detail = do_lookup(client, mbid, entity, includes)

    return {
        "query": query,
        "entity_type": entity,
        "search_score": score,
        "search_result_count": search_result["total_count"],
        "top_match_summary": _summarize(top, entity),
        "detail": detail["data"],
    }


def _summarize(item: dict, entity: str) -> dict:
    """Extract a brief summary from a search result item."""
    summary = {"id": item.get("id"), "score": item.get("score")}
    if entity == "recording":
        summary["title"] = item.get("title")
        credits = item.get("artist-credit", [])
        summary["artist"] = " ".join(c.get("name", "") + c.get("joinphrase", "")
                                     for c in credits).strip() if credits else None
        first_release = (item.get("releases") or [{}])[0] if item.get("releases") else {}
        summary["first_release"] = first_release.get("title")
        summary["first_release_date"] = first_release.get("date")
    elif entity == "release":
        summary["title"] = item.get("title")
        credits = item.get("artist-credit", [])
        summary["artist"] = " ".join(c.get("name", "") + c.get("joinphrase", "")
                                     for c in credits).strip() if credits else None
        summary["date"] = item.get("date")
        summary["country"] = item.get("country")
        summary["status"] = item.get("status")
    elif entity == "artist":
        summary["name"] = item.get("name")
        summary["sort_name"] = item.get("sort-name")
        summary["type"] = item.get("type")
        summary["country"] = item.get("country")
        summary["disambiguation"] = item.get("disambiguation")
        life_span = item.get("life-span", {})
        summary["begin"] = life_span.get("begin")
        summary["end"] = life_span.get("end")
    elif entity == "release-group":
        summary["title"] = item.get("title")
        summary["primary_type"] = item.get("primary-type")
        credits = item.get("artist-credit", [])
        summary["artist"] = " ".join(c.get("name", "") + c.get("joinphrase", "")
                                     for c in credits).strip() if credits else None
        summary["first_release_date"] = item.get("first-release-date")
    else:
        summary["name"] = item.get("name") or item.get("title")
    return summary


def format_markdown(data: dict) -> str:
    """Convert JSON output to human-readable markdown."""
    lines = []

    if "error" in data:
        lines.append(f"**Error:** {data['error']}")
        return "\n".join(lines)

    if "results" in data:
        # Search results
        lines.append(f"# MusicBrainz Search: {data['entity_type']}")
        lines.append(f"**Query:** `{data['query']}`")
        lines.append(f"**Results:** {data['returned_count']} of {data['total_count']}")
        lines.append("")
        for i, item in enumerate(data["results"], 1):
            name = item.get("title") or item.get("name") or "?"
            score = item.get("score", "?")
            mbid = item.get("id", "?")
            lines.append(f"{i}. **{name}** (score: {score}) `{mbid}`")
            credits = item.get("artist-credit", [])
            if credits:
                artist = " ".join(c.get("name", "") + c.get("joinphrase", "")
                                  for c in credits).strip()
                lines.append(f"   Artist: {artist}")
    elif "detail" in data:
        # Chain result
        lines.append(f"# MusicBrainz Chain: {data['entity_type']}")
        lines.append(f"**Query:** `{data['query']}`")
        lines.append(f"**Top match score:** {data['search_score']} "
                     f"(of {data['search_result_count']} results)")
        lines.append("")
        lines.append("## Summary")
        for k, v in data["top_match_summary"].items():
            if v is not None:
                lines.append(f"- **{k}:** {v}")
        lines.append("")
        lines.append("## Full Detail")
        lines.append("```json")
        lines.append(json.dumps(data["detail"], indent=2, ensure_ascii=False))
        lines.append("```")
    elif "data" in data:
        # Lookup result
        lines.append(f"# MusicBrainz Lookup: {data['entity_type']}")
        lines.append(f"**MBID:** `{data['mbid']}`")
        lines.append("")
        lines.append("```json")
        lines.append(json.dumps(data["data"], indent=2, ensure_ascii=False))
        lines.append("```")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Query the MusicBrainz API for music metadata.",
    )
    parser.add_argument(
        "--format", choices=["json", "markdown"], default="json",
        help="Output format (default: json)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    # search
    p_search = sub.add_parser("search", help="Search MusicBrainz entities")
    p_search.add_argument("entity", choices=VALID_ENTITIES, help="Entity type to search")
    p_search.add_argument("query", help="Lucene search query")
    p_search.add_argument("--limit", type=int, default=10, help="Results per page (default: 10)")
    p_search.add_argument("--offset", type=int, default=0, help="Starting offset (default: 0)")
    p_search.add_argument("--max-pages", type=int, default=1, help="Max pages to fetch (default: 1)")

    # lookup
    p_lookup = sub.add_parser("lookup", help="Look up an entity by MBID")
    p_lookup.add_argument("mbid", help="MusicBrainz ID")
    p_lookup.add_argument("--type", dest="entity", required=True, choices=VALID_ENTITIES,
                          help="Entity type")
    p_lookup.add_argument("--includes", help="Comma-separated include params (e.g., artists,releases)")

    # chain
    p_chain = sub.add_parser("chain", help="Search then fetch top result detail")
    p_chain.add_argument("query", help="Lucene search query")
    p_chain.add_argument("--type", dest="entity", required=True, choices=VALID_ENTITIES,
                         help="Entity type to search")
    p_chain.add_argument("--includes", help="Comma-separated include params for detail lookup")
    p_chain.add_argument("--limit", type=int, default=5, help="Search results to consider (default: 5)")

    args = parser.parse_args()

    includes = None
    if hasattr(args, "includes") and args.includes:
        includes = [i.strip() for i in args.includes.split(",")]
        invalid = [i for i in includes if i not in VALID_INCLUDES]
        if invalid:
            log.warning("Unknown include param(s): %s. Valid: %s",
                        ", ".join(invalid), ", ".join(VALID_INCLUDES))

    with httpx.Client(
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        timeout=30.0,
    ) as client:
        if args.command == "search":
            result = do_search(client, args.entity, args.query,
                               args.limit, args.offset, args.max_pages)
        elif args.command == "lookup":
            result = do_lookup(client, args.mbid, args.entity, includes)
        elif args.command == "chain":
            result = do_chain(client, args.query, args.entity, includes, args.limit)
        else:
            parser.print_help()
            sys.exit(1)

    if args.format == "markdown":
        print(format_markdown(result))
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
