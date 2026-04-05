# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx"]
# ///
"""
Query the National Diet Library (Japan) OpenSearch API.

Handles XML (Atom/OpenSearch) response parsing and Japanese character encoding.
Use this instead of raw WebFetch calls to NDL.

Usage:
    uv run query_ndl.py search --any "テレビ 番組"
    uv run query_ndl.py search --title "失われた"
    uv run query_ndl.py search --creator "宮崎駿"
    uv run query_ndl.py search --any "television program" --title "lost"
"""

import argparse
import json
import logging
import sys
import time
import xml.etree.ElementTree as ET

import httpx

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s",
    stream=sys.stderr,
)
log = logging.getLogger(__name__)

BASE_URL = "https://iss.ndl.go.jp/api/opensearch"
USER_AGENT = "lost-media-research/1.0 (github.com/lawriec/lost-media-search-plugin)"

# XML namespaces used in NDL responses
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "opensearch": "http://a9.com/-/spec/opensearchrss/1.0/",
    "dc": "http://purl.org/dc/elements/1.1/",
    "dcterms": "http://purl.org/dc/terms/",
    "dcndl": "http://ndl.go.jp/dcndl/terms/",
    "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
}


class RateLimiter:
    def __init__(self, min_interval: float = 1.0):
        self.min_interval = min_interval
        self.last_request = 0.0

    def wait(self):
        elapsed = time.monotonic() - self.last_request
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self.last_request = time.monotonic()


rate_limiter = RateLimiter()


def parse_atom_response(xml_text: str) -> dict:
    """Parse an Atom/OpenSearch XML response from NDL."""
    root = ET.fromstring(xml_text)

    # Total results from OpenSearch element
    total_results = root.findtext("opensearch:totalResults", "0", NS)
    # Also check without namespace prefix (NDL sometimes uses channel/item)
    if total_results == "0":
        total_results = root.findtext("{http://a9.com/-/spec/opensearchrss/1.0/}totalResults", "0")

    entries = root.findall("atom:entry", NS)
    # Fallback: try channel/item structure (RSS-like)
    if not entries:
        entries = root.findall(".//item")

    records = []
    for entry in entries:
        record = {}

        # Title
        title = entry.findtext("atom:title", "", NS)
        if not title:
            title = entry.findtext("title", "")
        record["title"] = title.strip() if title else ""

        # Author/creator
        authors = []
        for author_el in entry.findall("atom:author", NS):
            name = author_el.findtext("atom:name", "", NS)
            if name:
                authors.append(name.strip())
        # Also check dc:creator
        for creator_el in entry.findall("dc:creator", NS):
            if creator_el.text and creator_el.text.strip() not in authors:
                authors.append(creator_el.text.strip())
        if authors:
            record["creators"] = authors

        # Links
        links = []
        for link_el in entry.findall("atom:link", NS):
            href = link_el.get("href", "")
            rel = link_el.get("rel", "")
            link_type = link_el.get("type", "")
            if href:
                links.append({"href": href, "rel": rel, "type": link_type})
        # Fallback: guid or link elements
        guid = entry.findtext("guid", "")
        if guid and not links:
            links.append({"href": guid, "rel": "alternate"})
        link_text = entry.findtext("link", "")
        if link_text and not links:
            links.append({"href": link_text, "rel": "alternate"})
        if links:
            record["links"] = links

        # Identifier
        identifier = entry.findtext("atom:id", "", NS)
        if not identifier:
            identifier = entry.findtext("dc:identifier", "", NS)
        if identifier:
            record["identifier"] = identifier.strip()

        # Date
        date = entry.findtext("dc:date", "", NS)
        if not date:
            date = entry.findtext("dcterms:issued", "", NS)
        if not date:
            date = entry.findtext("atom:updated", "", NS)
        if date:
            record["date"] = date.strip()

        # Publisher
        publisher = entry.findtext("dc:publisher", "", NS)
        if publisher:
            record["publisher"] = publisher.strip()

        # Description / summary
        summary = entry.findtext("atom:summary", "", NS)
        if not summary:
            summary = entry.findtext("atom:content", "", NS)
        if not summary:
            summary = entry.findtext("description", "")
        if summary:
            record["description"] = summary.strip()[:500]

        # Subject
        subjects = []
        for subj_el in entry.findall("dc:subject", NS):
            if subj_el.text and subj_el.text.strip():
                subjects.append(subj_el.text.strip())
        if subjects:
            record["subjects"] = subjects

        # Type
        doc_type = entry.findtext("dc:type", "", NS)
        if doc_type:
            record["type"] = doc_type.strip()

        # Language
        lang = entry.findtext("dc:language", "", NS)
        if lang:
            record["language"] = lang.strip()

        # NDL-specific fields
        ndl_id = entry.findtext("dcndl:NDLBibID", "", NS)
        if ndl_id:
            record["ndl_bib_id"] = ndl_id.strip()

        isbn = entry.findtext("dcterms:ISBN", "", NS)
        if isbn:
            record["isbn"] = isbn.strip()

        if record.get("title"):
            records.append(record)

    return {
        "total_count": int(total_results),
        "returned_count": len(records),
        "records": records,
    }


def do_search(client: httpx.Client, any_query: str | None, title: str | None,
              creator: str | None, start: int, count: int,
              max_pages: int) -> dict:
    """Search NDL, optionally paginating."""
    params: dict[str, str] = {}
    if any_query:
        params["any"] = any_query
    if title:
        params["title"] = title
    if creator:
        params["creator"] = creator

    if not params:
        log.error("No search criteria provided. Use --any, --title, or --creator.")
        sys.exit(1)

    query_desc = " AND ".join(f"{k}={v}" for k, v in params.items())
    all_records = []
    total_count = None
    current_start = start

    for page in range(max_pages):
        page_params = {**params, "cnt": str(count), "idx": str(current_start)}

        rate_limiter.wait()
        log.info("NDL search: %s (start=%d, count=%d)", query_desc, current_start, count)
        resp = client.get(BASE_URL, params=page_params)
        resp.raise_for_status()

        parsed = parse_atom_response(resp.text)

        if total_count is None:
            total_count = parsed["total_count"]

        all_records.extend(parsed["records"])
        log.info("Page %d: got %d records (total: %d)", page + 1, parsed["returned_count"], total_count)

        if parsed["returned_count"] < count or current_start + parsed["returned_count"] > total_count:
            break

        current_start += count

    return {
        "query": query_desc,
        "total_count": total_count or 0,
        "returned_count": len(all_records),
        "records": all_records,
    }


def format_markdown(data: dict) -> str:
    """Convert JSON output to human-readable markdown."""
    lines = []
    lines.append("# National Diet Library Search")
    lines.append(f"**Query:** {data['query']}")
    lines.append(f"**Results:** {data['returned_count']} of {data['total_count']}")
    lines.append("")

    for i, rec in enumerate(data["records"], 1):
        title = rec.get("title", "?")
        lines.append(f"### {i}. {title}")

        creators = rec.get("creators", [])
        if creators:
            lines.append(f"**Creator(s):** {'; '.join(creators)}")

        date = rec.get("date", "")
        if date:
            lines.append(f"**Date:** {date}")

        publisher = rec.get("publisher", "")
        if publisher:
            lines.append(f"**Publisher:** {publisher}")

        doc_type = rec.get("type", "")
        if doc_type:
            lines.append(f"**Type:** {doc_type}")

        desc = rec.get("description", "")
        if desc:
            lines.append(f"**Description:** {desc[:200]}")

        links = rec.get("links", [])
        for link in links:
            href = link.get("href", "")
            if href:
                lines.append(f"**Link:** [{href}]({href})")

        isbn = rec.get("isbn", "")
        if isbn:
            lines.append(f"**ISBN:** {isbn}")

        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Query the National Diet Library (Japan) OpenSearch API.",
    )
    parser.add_argument(
        "--format", choices=["json", "markdown"], default="json",
        help="Output format (default: json)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search the National Diet Library")
    p_search.add_argument("--any", dest="any_query", help="Keyword search across all fields")
    p_search.add_argument("--title", help="Search by title")
    p_search.add_argument("--creator", help="Search by creator")
    p_search.add_argument("--start", type=int, default=1, help="Starting index (default: 1)")
    p_search.add_argument("--count", type=int, default=10, help="Results per page (default: 10)")
    p_search.add_argument("--max-pages", type=int, default=1, help="Max pages to fetch (default: 1)")

    args = parser.parse_args()

    with httpx.Client(
        headers={"User-Agent": USER_AGENT},
        timeout=30.0,
    ) as client:
        if args.command == "search":
            result = do_search(client, args.any_query, args.title, args.creator,
                               args.start, args.count, args.max_pages)
        else:
            parser.print_help()
            sys.exit(1)

    if args.format == "markdown":
        print(format_markdown(result))
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
