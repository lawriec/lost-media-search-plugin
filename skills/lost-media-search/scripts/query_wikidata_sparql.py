# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx"]
# ///
"""
Query the Wikidata SPARQL endpoint with pre-built templates for lost media research.

Handles SPARQL query execution, timeout/retry logic, and provides common query
templates. For simple entity lookups (wbsearchentities, wbgetentities), use
WebFetch directly instead.

Usage:
    uv run query_wikidata_sparql.py template films-by-director "Stanley Kubrick"
    uv run query_wikidata_sparql.py template works-by-performer "Radiohead"
    uv run query_wikidata_sparql.py template tv-series-by-network "BBC"
    uv run query_wikidata_sparql.py template entity-details Q200874
    uv run query_wikidata_sparql.py template media-by-year-country "1985" "Japan" "film"
    uv run query_wikidata_sparql.py query "SELECT ?item ?label WHERE { ... }"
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

SPARQL_URL = "https://query.wikidata.org/sparql"
USER_AGENT = "lost-media-research/1.0 (github.com/lawriec/lost-media-search-plugin)"

# SPARQL templates for common lost media research patterns.
# Placeholders use {0}, {1}, {2} for positional args.
TEMPLATES = {
    "films-by-director": {
        "description": "All films directed by a person. Arg: director name.",
        "args": ["director_name"],
        "sparql": """
SELECT ?film ?filmLabel ?date ?productionCompanyLabel WHERE {{
  ?director rdfs:label "{0}"@en .
  ?film wdt:P57 ?director ;
        wdt:P31 wd:Q11424 .
  OPTIONAL {{ ?film wdt:P577 ?date . }}
  OPTIONAL {{ ?film wdt:P272 ?productionCompany . }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,ja,de,fr,es,ru,zh" . }}
}}
ORDER BY ?date
LIMIT 200
""",
    },
    "works-by-performer": {
        "description": "All works performed by an artist/band. Arg: performer name.",
        "args": ["performer_name"],
        "sparql": """
SELECT ?work ?workLabel ?date ?typeLabel WHERE {{
  ?performer rdfs:label "{0}"@en .
  ?work wdt:P175 ?performer .
  OPTIONAL {{ ?work wdt:P577 ?date . }}
  OPTIONAL {{ ?work wdt:P31 ?type . }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,ja,de,fr,es,ru,zh" . }}
}}
ORDER BY ?date
LIMIT 200
""",
    },
    "tv-series-by-network": {
        "description": "TV series that aired on a network. Arg: network name.",
        "args": ["network_name"],
        "sparql": """
SELECT ?series ?seriesLabel ?startDate ?endDate ?episodes WHERE {{
  ?network rdfs:label "{0}"@en .
  ?series wdt:P449 ?network ;
          wdt:P31/wdt:P279* wd:Q5398426 .
  OPTIONAL {{ ?series wdt:P580 ?startDate . }}
  OPTIONAL {{ ?series wdt:P582 ?endDate . }}
  OPTIONAL {{ ?series wdt:P1113 ?episodes . }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,ja,de,fr,es,ru,zh" . }}
}}
ORDER BY ?startDate
LIMIT 200
""",
    },
    "entity-details": {
        "description": "Full property dump for a Wikidata entity. Arg: Q-ID (e.g., Q200874).",
        "args": ["qid"],
        "sparql": """
SELECT ?property ?propertyLabel ?value ?valueLabel WHERE {{
  wd:{0} ?predicate ?value .
  ?property wikibase:directClaim ?predicate .
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,ja,de,fr,es,ru,zh" . }}
}}
LIMIT 200
""",
    },
    "media-by-year-country": {
        "description": "Media of a type from a year and country. Args: year, country name, media type (film/tv/game/song).",
        "args": ["year", "country_name", "media_type"],
        "sparql": """
SELECT ?item ?itemLabel ?date ?directorLabel ?performerLabel WHERE {{
  VALUES ?mediaClass {{
    {MEDIA_CLASSES}
  }}
  ?country rdfs:label "{1}"@en .
  ?item wdt:P31/wdt:P279* ?mediaClass ;
        wdt:P495 ?country .
  OPTIONAL {{ ?item wdt:P577 ?date . }}
  OPTIONAL {{ ?item wdt:P57 ?director . }}
  OPTIONAL {{ ?item wdt:P175 ?performer . }}
  FILTER(YEAR(?date) = {0})
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,ja,de,fr,es,ru,zh" . }}
}}
ORDER BY ?itemLabel
LIMIT 200
""",
    },
    "games-by-developer": {
        "description": "Video games by a developer. Arg: developer name.",
        "args": ["developer_name"],
        "sparql": """
SELECT ?game ?gameLabel ?date ?platformLabel ?publisherLabel WHERE {{
  ?developer rdfs:label "{0}"@en .
  ?game wdt:P178 ?developer ;
        wdt:P31 wd:Q7889 .
  OPTIONAL {{ ?game wdt:P577 ?date . }}
  OPTIONAL {{ ?game wdt:P400 ?platform . }}
  OPTIONAL {{ ?game wdt:P123 ?publisher . }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,ja,de,fr,es,ru,zh" . }}
}}
ORDER BY ?date
LIMIT 200
""",
    },
    "commercials-by-brand": {
        "description": "TV commercials or advertisements by a brand/company. Arg: brand name.",
        "args": ["brand_name"],
        "sparql": """
SELECT ?item ?itemLabel ?date ?countryLabel WHERE {{
  ?brand rdfs:label "{0}"@en .
  ?item wdt:P31/wdt:P279* wd:Q39911 ;
        wdt:P176 ?brand .
  OPTIONAL {{ ?item wdt:P577 ?date . }}
  OPTIONAL {{ ?item wdt:P495 ?country . }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,ja,de,fr,es,ru,zh" . }}
}}
ORDER BY ?date
LIMIT 200
""",
    },
}

# Media type mapping for the media-by-year-country template
MEDIA_TYPE_CLASSES = {
    "film": "wd:Q11424",
    "movie": "wd:Q11424",
    "tv": "wd:Q5398426",
    "television": "wd:Q5398426",
    "game": "wd:Q7889",
    "videogame": "wd:Q7889",
    "song": "wd:Q7366",
    "music": "wd:Q7366",
    "album": "wd:Q482994",
    "commercial": "wd:Q39911",
    "animation": "wd:Q11424 wd:Q25110269",
}


class RateLimiter:
    def __init__(self, min_interval: float = 2.0):
        self.min_interval = min_interval
        self.last_request = 0.0

    def wait(self):
        elapsed = time.monotonic() - self.last_request
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self.last_request = time.monotonic()


rate_limiter = RateLimiter()


def escape_sparql(value: str) -> str:
    """Escape a string value for safe inclusion in SPARQL."""
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def execute_sparql(client: httpx.Client, sparql: str, retries: int = 2) -> dict:
    """Execute a SPARQL query against the Wikidata endpoint."""
    for attempt in range(retries + 1):
        rate_limiter.wait()
        log.info("SPARQL query (attempt %d/%d): %s...", attempt + 1, retries + 1,
                 sparql.strip()[:100])
        try:
            resp = client.get(
                SPARQL_URL,
                params={"query": sparql},
                headers={"Accept": "application/sparql-results+json"},
            )

            if resp.status_code == 429:
                wait = int(resp.headers.get("Retry-After", 30))
                log.warning("Rate limited. Waiting %ds...", wait)
                time.sleep(wait)
                continue

            if resp.status_code == 500 and attempt < retries:
                log.warning("Server error (500). Retrying in 5s...")
                time.sleep(5)
                continue

            resp.raise_for_status()
            return resp.json()

        except httpx.TimeoutException:
            if attempt < retries:
                log.warning("Timeout. Retrying in 10s...")
                time.sleep(10)
                continue
            raise

    return {}


def parse_sparql_results(data: dict) -> list[dict]:
    """Convert SPARQL JSON results into a flat list of dicts."""
    results = []
    bindings = data.get("results", {}).get("bindings", [])

    for binding in bindings:
        row = {}
        for key, val in binding.items():
            val_type = val.get("type", "")
            value = val.get("value", "")

            if val_type == "uri" and value.startswith("http://www.wikidata.org/entity/"):
                # Extract Q-ID from entity URI
                row[key + "_qid"] = value.split("/")[-1]

            row[key] = value
        results.append(row)

    return results


def do_query(client: httpx.Client, sparql: str) -> dict:
    """Execute a raw SPARQL query."""
    data = execute_sparql(client, sparql)
    results = parse_sparql_results(data)
    variables = data.get("head", {}).get("vars", [])

    return {
        "query": sparql.strip(),
        "variables": variables,
        "result_count": len(results),
        "results": results,
    }


def do_template(client: httpx.Client, template_name: str, args: list[str]) -> dict:
    """Execute a pre-built SPARQL template."""
    if template_name not in TEMPLATES:
        available = ", ".join(sorted(TEMPLATES.keys()))
        return {"error": f"Unknown template '{template_name}'. Available: {available}"}

    template = TEMPLATES[template_name]
    expected_args = template["args"]

    if len(args) < len(expected_args):
        return {
            "error": f"Template '{template_name}' requires {len(expected_args)} arg(s): "
                     f"{', '.join(expected_args)}. Got {len(args)}.",
        }

    # Escape args for SPARQL injection safety
    escaped = [escape_sparql(a) for a in args]

    sparql = template["sparql"]

    # Handle special case for media-by-year-country template
    if template_name == "media-by-year-country" and len(escaped) >= 3:
        media_type = escaped[2].lower()
        classes = MEDIA_TYPE_CLASSES.get(media_type, "wd:Q11424")
        sparql = sparql.replace("{MEDIA_CLASSES}", classes)

    # Substitute positional args
    for i, val in enumerate(escaped):
        sparql = sparql.replace(f"{{{i}}}", val)

    data = execute_sparql(client, sparql)
    results = parse_sparql_results(data)
    variables = data.get("head", {}).get("vars", [])

    return {
        "template": template_name,
        "template_description": template["description"],
        "args": dict(zip(expected_args, args)),
        "variables": variables,
        "result_count": len(results),
        "results": results,
    }


def format_markdown(data: dict) -> str:
    """Convert JSON output to human-readable markdown."""
    lines = []

    if "error" in data:
        lines.append(f"**Error:** {data['error']}")
        return "\n".join(lines)

    if "template" in data:
        lines.append(f"# Wikidata SPARQL: {data['template']}")
        lines.append(f"*{data['template_description']}*")
        args_str = ", ".join(f"{k}={v}" for k, v in data["args"].items())
        lines.append(f"**Args:** {args_str}")
    else:
        lines.append("# Wikidata SPARQL Query")

    lines.append(f"**Results:** {data['result_count']}")
    lines.append("")

    results = data.get("results", [])
    if not results:
        lines.append("*No results found.*")
        return "\n".join(lines)

    # Render as a table if results are uniform
    if results:
        # Use the label columns preferentially
        columns = data.get("variables", list(results[0].keys()))
        # Prefer *Label columns for display
        display_cols = []
        for col in columns:
            if col + "Label" in columns:
                continue  # Skip the raw column if a Label version exists
            display_cols.append(col)

        # Table header
        headers = [c.replace("Label", "").replace("_qid", " (QID)") for c in display_cols]
        lines.append("| " + " | ".join(headers) + " |")
        lines.append("| " + " | ".join(["---"] * len(headers)) + " |")

        for row in results[:50]:
            cells = []
            for col in display_cols:
                val = row.get(col, "")
                # Truncate long values
                if len(str(val)) > 80:
                    val = str(val)[:77] + "..."
                cells.append(str(val))
            lines.append("| " + " | ".join(cells) + " |")

        if len(results) > 50:
            lines.append(f"\n*... and {len(results) - 50} more results (showing first 50)*")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Query the Wikidata SPARQL endpoint.",
    )
    parser.add_argument(
        "--format", choices=["json", "markdown"], default="json",
        help="Output format (default: json)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_query = sub.add_parser("query", help="Execute a raw SPARQL query")
    p_query.add_argument("sparql", help="SPARQL query string")

    p_template = sub.add_parser("template", help="Execute a pre-built template")
    p_template.add_argument("name", help="Template name")
    p_template.add_argument("args", nargs="*", help="Template arguments")

    p_list = sub.add_parser("list", help="List available templates")

    args = parser.parse_args()

    if args.command == "list":
        for name, tmpl in sorted(TEMPLATES.items()):
            args_str = ", ".join(tmpl["args"])
            print(f"  {name} ({args_str})")
            print(f"    {tmpl['description']}")
            print()
        return

    with httpx.Client(
        headers={"User-Agent": USER_AGENT},
        timeout=60.0,
    ) as client:
        if args.command == "query":
            result = do_query(client, args.sparql)
        elif args.command == "template":
            result = do_template(client, args.name, args.args or [])
        else:
            parser.print_help()
            sys.exit(1)

    if args.format == "markdown":
        print(format_markdown(result))
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
