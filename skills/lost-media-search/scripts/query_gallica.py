# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx"]
# ///
"""
Query the Gallica (BnF) SRU API for French national library records.

Handles CQL query construction, XML (SRU) response parsing, and IIIF manifest
retrieval. Use this instead of raw WebFetch calls to Gallica.

Usage:
    uv run query_gallica.py search --title "journal television"
    uv run query_gallica.py search --creator "Victor Hugo" --date 1862
    uv run query_gallica.py search --cql 'dc.title all "journal" and dc.date="1950"'
    uv run query_gallica.py iiif ark:/12148/bpt6k1234567
"""

import argparse
import json
import logging
import sys
import time
import xml.etree.ElementTree as ET

import httpx

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    stream=sys.stderr,
)
log = logging.getLogger(__name__)

SRU_URL = "https://gallica.bnf.fr/SRU"
IIIF_BASE = "https://gallica.bnf.fr/iiif"
USER_AGENT = "lost-media-research/1.0 (github.com/lawriec/lost-media-search-plugin)"

# SRU/XML namespaces
NS = {
    "srw": "http://www.loc.gov/zing/srw/",
    "dc": "http://purl.org/dc/elements/1.1/",
    "oai_dc": "http://www.openarchives.org/OAI/2.0/oai_dc/",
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


def build_cql(
    title: str | None,
    creator: str | None,
    date: str | None,
    subject: str | None,
    doc_type: str | None,
    raw_cql: str | None,
) -> str:
    """Build a CQL query from convenience flags, or pass through raw CQL."""
    if raw_cql:
        return raw_cql

    clauses = []
    if title:
        clauses.append(f'dc.title all "{title}"')
    if creator:
        clauses.append(f'dc.creator all "{creator}"')
    if date:
        clauses.append(f'dc.date="{date}"')
    if subject:
        clauses.append(f'dc.subject all "{subject}"')
    if doc_type:
        clauses.append(f'dc.type all "{doc_type}"')

    if not clauses:
        log.error("No search criteria provided. Use --title, --creator, --date, --subject, --type, or --cql.")
        sys.exit(1)

    return " and ".join(clauses)


def parse_sru_response(xml_text: str) -> dict:
    """Parse an SRU XML response into structured JSON."""
    root = ET.fromstring(xml_text)

    num_records = root.findtext("srw:numberOfRecords", "0", NS)
    records_el = root.findall(".//srw:record", NS)

    records = []
    for rec_el in records_el:
        record_data = rec_el.find(".//oai_dc:dc", NS)
        if record_data is None:
            continue

        record = {}
        for field in [
            "title",
            "creator",
            "date",
            "type",
            "description",
            "identifier",
            "subject",
            "publisher",
            "language",
            "format",
            "source",
            "rights",
            "relation",
            "coverage",
        ]:
            elements = record_data.findall(f"dc:{field}", NS)
            values = [el.text.strip() for el in elements if el.text and el.text.strip()]
            if len(values) == 1:
                record[field] = values[0]
            elif len(values) > 1:
                record[field] = values

        # Extract ARK identifier and Gallica URL if present
        identifiers = record.get("identifier", [])
        if isinstance(identifiers, str):
            identifiers = [identifiers]
        for ident in identifiers:
            if "ark:" in ident:
                # Extract just the ark portion
                ark_start = ident.find("ark:")
                record["ark"] = ident[ark_start:]
                record["gallica_url"] = f"https://gallica.bnf.fr/{record['ark']}"
                break

        records.append(record)

    # Check for diagnostics (errors)
    diagnostics = root.findall(".//srw:diagnostic", NS)
    errors = []
    for diag in diagnostics:
        msg = diag.findtext("srw:message", "", NS)
        detail = diag.findtext("srw:details", "", NS)
        if msg:
            errors.append(f"{msg}: {detail}" if detail else msg)

    return {
        "total_count": int(num_records),
        "returned_count": len(records),
        "records": records,
        "errors": errors if errors else None,
    }


def do_search(client: httpx.Client, cql: str, start_record: int, max_records: int, max_pages: int) -> dict:
    """Search Gallica via SRU, optionally paginating."""
    all_records = []
    total_count = None
    current_start = start_record

    for page in range(max_pages):
        params = {
            "version": "1.2",
            "operation": "searchRetrieve",
            "query": cql,
            "startRecord": str(current_start),
            "maximumRecords": str(max_records),
        }

        rate_limiter.wait()
        log.info("SRU query: %s (start=%d, max=%d)", cql, current_start, max_records)
        resp = client.get(SRU_URL, params=params)
        resp.raise_for_status()

        parsed = parse_sru_response(resp.text)

        if total_count is None:
            total_count = parsed["total_count"]

        all_records.extend(parsed["records"])
        log.info("Page %d: got %d records (total: %d)", page + 1, parsed["returned_count"], total_count)

        if parsed.get("errors"):
            log.warning("SRU errors: %s", parsed["errors"])

        # Stop if we've retrieved all results or this page was short
        if parsed["returned_count"] < max_records or current_start + parsed["returned_count"] > total_count:
            break

        current_start += max_records

    return {
        "query": cql,
        "total_count": total_count or 0,
        "returned_count": len(all_records),
        "records": all_records,
    }


def do_iiif(client: httpx.Client, ark: str) -> dict:
    """Fetch the IIIF manifest for a Gallica document."""
    # Normalize ARK - ensure it starts with ark:/
    if not ark.startswith("ark:"):
        ark = f"ark:/{ark}"

    url = f"{IIIF_BASE}/{ark}/manifest.json"
    rate_limiter.wait()
    log.info("Fetching IIIF manifest: %s", url)
    resp = client.get(url)
    resp.raise_for_status()

    manifest = resp.json()

    # Extract key info from the IIIF manifest
    label = manifest.get("label", "")
    metadata = {}
    for item in manifest.get("metadata", []):
        key = item.get("label", "")
        val = item.get("value", "")
        if key:
            metadata[key] = val

    sequences = manifest.get("sequences", [])
    page_count = 0
    if sequences:
        canvases = sequences[0].get("canvases", [])
        page_count = len(canvases)

    return {
        "ark": ark,
        "label": label,
        "metadata": metadata,
        "page_count": page_count,
        "manifest_url": url,
    }


def format_markdown(data: dict) -> str:
    """Convert JSON output to human-readable markdown."""
    lines = []

    if "records" in data:
        lines.append("# Gallica Search")
        lines.append(f"**CQL Query:** `{data['query']}`")
        lines.append(f"**Results:** {data['returned_count']} of {data['total_count']}")
        lines.append("")
        for i, rec in enumerate(data["records"], 1):
            title = rec.get("title", "?")
            if isinstance(title, list):
                title = title[0]
            creator = rec.get("creator", "")
            if isinstance(creator, list):
                creator = "; ".join(creator)
            date = rec.get("date", "")
            url = rec.get("gallica_url", "")

            lines.append(f"### {i}. {title}")
            if creator:
                lines.append(f"**Creator:** {creator}")
            if date:
                lines.append(f"**Date:** {date}")
            if url:
                lines.append(f"**URL:** [{url}]({url})")

            desc = rec.get("description", "")
            if desc:
                if isinstance(desc, list):
                    desc = " | ".join(desc[:3])
                lines.append(f"**Description:** {desc[:300]}")

            doc_type = rec.get("type", "")
            if doc_type:
                if isinstance(doc_type, list):
                    doc_type = ", ".join(doc_type)
                lines.append(f"**Type:** {doc_type}")
            lines.append("")
    elif "manifest_url" in data:
        lines.append("# Gallica IIIF Manifest")
        lines.append(f"**ARK:** `{data['ark']}`")
        lines.append(f"**Label:** {data['label']}")
        lines.append(f"**Pages:** {data['page_count']}")
        lines.append(f"**Manifest:** [{data['manifest_url']}]({data['manifest_url']})")
        if data.get("metadata"):
            lines.append("")
            lines.append("## Metadata")
            for k, v in data["metadata"].items():
                lines.append(f"- **{k}:** {v}")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Query the Gallica (BnF) SRU API.",
    )
    parser.add_argument(
        "--format",
        choices=["json", "markdown"],
        default="json",
        help="Output format (default: json)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search Gallica via SRU/CQL")
    p_search.add_argument("--title", help="Search by title (dc.title)")
    p_search.add_argument("--creator", help="Search by creator (dc.creator)")
    p_search.add_argument("--date", help="Filter by date (dc.date)")
    p_search.add_argument("--subject", help="Search by subject (dc.subject)")
    p_search.add_argument("--type", dest="doc_type", help="Filter by document type (dc.type)")
    p_search.add_argument("--cql", help="Raw CQL query (overrides other flags)")
    p_search.add_argument("--start", type=int, default=1, help="Starting record (default: 1)")
    p_search.add_argument("--max-records", type=int, default=10, help="Records per page (default: 10)")
    p_search.add_argument("--max-pages", type=int, default=1, help="Max pages to fetch (default: 1)")

    p_iiif = sub.add_parser("iiif", help="Fetch IIIF manifest for a document")
    p_iiif.add_argument("ark", help="ARK identifier (e.g., ark:/12148/bpt6k1234567)")

    args = parser.parse_args()

    with httpx.Client(
        headers={"User-Agent": USER_AGENT},
        timeout=30.0,
    ) as client:
        if args.command == "search":
            cql = build_cql(args.title, args.creator, args.date, args.subject, args.doc_type, args.cql)
            result = do_search(client, cql, args.start, args.max_records, args.max_pages)
        elif args.command == "iiif":
            result = do_iiif(client, args.ark)
        else:
            parser.print_help()
            sys.exit(1)

    if args.format == "markdown":
        print(format_markdown(result))
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
