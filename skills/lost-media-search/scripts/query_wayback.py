# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx", "beautifulsoup4"]
# ///
"""
Query the Wayback Machine for archived web pages.

Handles CDX API searches, snapshot availability checks, and content fetching
with automatic retries and exponential backoff. Bypasses robots.txt checks
that cause mcp-server-fetch to fail intermittently.

Usage:
    uv run query_wayback.py cdx "example.com" --from 20200101 --to 20231231 --limit 10
    uv run query_wayback.py cdx "example.com/page" --mime text/html --status 200
    uv run query_wayback.py available "example.com"
    uv run query_wayback.py available "example.com" --timestamp 20220615
    uv run query_wayback.py fetch "example.com" --timestamp 20220615120000
    uv run query_wayback.py fetch "https://web.archive.org/web/20220615120000/example.com"
"""

import argparse
import json
import logging
import re
import sys
import time

import httpx
from bs4 import BeautifulSoup

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    stream=sys.stderr,
)
log = logging.getLogger(__name__)

CDX_URL = "https://web.archive.org/cdx/search/cdx"
AVAILABLE_URL = "https://web.archive.org/wayback/available"
SNAPSHOT_BASE = "https://web.archive.org/web"
USER_AGENT = "lost-media-research/1.0 (github.com/lawriec/lost-media-search-plugin)"
MAX_RETRIES = 3
RETRY_BACKOFF = 2.0  # seconds, doubled each retry


class RateLimiter:
    """Enforce minimum interval between requests."""

    def __init__(self, min_interval: float = 1.5):
        self.min_interval = min_interval
        self.last_request = 0.0

    def wait(self):
        elapsed = time.monotonic() - self.last_request
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self.last_request = time.monotonic()


rate_limiter = RateLimiter()


def make_request(
    client: httpx.Client,
    url: str,
    params: dict | None = None,
    accept: str = "application/json",
) -> httpx.Response:
    """Make a rate-limited request with retries and exponential backoff."""
    headers = {"Accept": accept} if accept else {}

    for attempt in range(MAX_RETRIES):
        rate_limiter.wait()
        log.info("GET %s %s (attempt %d)", url, params or "", attempt + 1)
        try:
            resp = client.get(url, params=params, headers=headers)

            if resp.status_code == 429:
                retry_after = int(resp.headers.get("Retry-After", 10))
                log.warning("Rate limited (429). Waiting %ds...", retry_after)
                time.sleep(retry_after)
                continue

            if resp.status_code == 503:
                wait = RETRY_BACKOFF * (2**attempt)
                log.warning("Service unavailable (503). Waiting %.1fs...", wait)
                time.sleep(wait)
                continue

            if resp.status_code == 522 or resp.status_code == 520:
                wait = RETRY_BACKOFF * (2**attempt)
                log.warning("Cloudflare error (%d). Waiting %.1fs...", resp.status_code, wait)
                time.sleep(wait)
                continue

            return resp

        except (httpx.ConnectError, httpx.ReadTimeout, httpx.ConnectTimeout) as exc:
            wait = RETRY_BACKOFF * (2**attempt)
            log.warning("Connection error: %s. Waiting %.1fs...", exc, wait)
            if attempt < MAX_RETRIES - 1:
                time.sleep(wait)
            else:
                raise

    # Final attempt — let it raise naturally
    rate_limiter.wait()
    resp = client.get(url, params=params, headers=headers)
    resp.raise_for_status()
    return resp


def normalize_url(url: str) -> str:
    """Strip protocol prefix for CDX/availability queries."""
    url = re.sub(r"^https?://", "", url)
    return url


def do_cdx(
    client: httpx.Client,
    url: str,
    from_date: str | None,
    to_date: str | None,
    limit: int,
    offset: int,
    mime_filter: str | None,
    status_filter: str | None,
    collapse: str | None,
    sort: str | None = None,
) -> dict:
    """Query the CDX API for snapshots of a URL."""
    from urllib.parse import urlencode

    params: list[tuple[str, str]] = [
        ("url", normalize_url(url)),
        ("output", "json"),
        ("limit", str(limit)),
    ]

    if offset > 0:
        params.append(("offset", str(offset)))
    if from_date:
        params.append(("from", from_date))
    if to_date:
        params.append(("to", to_date))
    if mime_filter:
        params.append(("filter", f"mimetype:{mime_filter}"))
    if status_filter:
        params.append(("filter", f"statuscode:{status_filter}"))
    if collapse:
        params.append(("collapse", collapse))
    if sort:
        params.append(("sort", sort))

    # Use raw URL to support duplicate keys (e.g. multiple filter params)
    full_url = f"{CDX_URL}?{urlencode(params)}"
    resp = make_request(client, full_url, accept="application/json")
    resp.raise_for_status()

    text = resp.text.strip()
    if not text:
        return {"url": url, "total_count": 0, "snapshots": []}

    rows = json.loads(text)

    if not rows:
        return {"url": url, "total_count": 0, "snapshots": []}

    # First row is the header
    header = rows[0]
    snapshots = []
    for row in rows[1:]:
        entry = dict(zip(header, row))
        entry["snapshot_url"] = f"{SNAPSHOT_BASE}/{entry['timestamp']}/{entry['original']}"
        snapshots.append(entry)

    return {
        "url": url,
        "total_count": len(snapshots),
        "snapshots": snapshots,
    }


def do_available(client: httpx.Client, url: str, timestamp: str | None) -> dict:
    """Check if a snapshot is available for a URL."""
    params: dict = {"url": normalize_url(url)}
    if timestamp:
        params["timestamp"] = timestamp

    resp = make_request(client, AVAILABLE_URL, params)

    if resp.status_code == 404 or resp.status_code == 204:
        return {"url": url, "available": False, "snapshot": None}

    resp.raise_for_status()

    data = resp.json()
    snapshot = data.get("archived_snapshots", {}).get("closest")

    if snapshot:
        return {
            "url": url,
            "available": True,
            "snapshot": {
                "timestamp": snapshot.get("timestamp"),
                "status": snapshot.get("status"),
                "url": snapshot.get("url"),
            },
        }

    return {"url": url, "available": False, "snapshot": None}


def html_to_text(html: str) -> str:
    """Convert HTML to readable text, stripping Wayback Machine toolbar."""
    soup = BeautifulSoup(html, "html.parser")

    # Remove Wayback Machine injected elements
    for element_id in ["wm-ipp-base", "wm-ipp", "wm-ipp-print", "donato", "wm-btm"]:
        tag = soup.find(id=element_id)
        if tag:
            tag.decompose()

    # Remove Wayback Machine script/style injections
    for script in soup.find_all("script"):
        src = script.get("src", "")
        if "archive.org" in src or "web-static" in src:
            script.decompose()
    for style in soup.find_all("style"):
        if style.string and "archive.org" in style.string:
            style.decompose()

    # Extract title
    title = soup.title.get_text(strip=True) if soup.title else ""

    # Extract main text
    body = soup.body if soup.body else soup
    text = body.get_text(separator="\n", strip=True)

    # Collapse excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return f"# {title}\n\n{text}" if title else text


def do_fetch(
    client: httpx.Client,
    url: str,
    timestamp: str | None,
    raw: bool,
    max_length: int,
) -> dict:
    """Fetch the content of a Wayback Machine snapshot."""
    # If user passed a full web.archive.org URL, use it directly
    wayback_pattern = re.match(
        r"https?://web\.archive\.org/web/(\d+)(?:id_)?/(.*)", url
    )
    if wayback_pattern:
        ts = wayback_pattern.group(1)
        original = wayback_pattern.group(2)
        fetch_url = f"{SNAPSHOT_BASE}/{ts}id_/{original}"
    elif timestamp:
        fetch_url = f"{SNAPSHOT_BASE}/{timestamp}id_/{normalize_url(url)}"
    else:
        # Try availability API first, fall back to CDX for latest snapshot
        avail = do_available(client, url, None)
        if avail["available"]:
            ts = avail["snapshot"]["timestamp"]
        else:
            log.info("Availability API returned no result, falling back to CDX...")
            cdx = do_cdx(client, url, None, None, 1, 0, "text/html", "200", None, sort="closest")
            if not cdx["snapshots"]:
                return {
                    "url": url,
                    "error": "No snapshot available for this URL",
                    "suggestion": "Try a broader CDX search without filters",
                }
            ts = cdx["snapshots"][0]["timestamp"]
        fetch_url = f"{SNAPSHOT_BASE}/{ts}id_/{normalize_url(url)}"

    # id_ modifier tells Wayback to return the original page without the toolbar
    resp = make_request(client, fetch_url, accept="")

    if resp.status_code == 404:
        return {
            "url": url,
            "fetch_url": fetch_url,
            "error": "Snapshot not found (404)",
        }

    resp.raise_for_status()

    content_type = resp.headers.get("content-type", "")

    if raw or "text/html" not in content_type:
        content = resp.text[:max_length]
        truncated = len(resp.text) > max_length
    else:
        full_text = html_to_text(resp.text)
        content = full_text[:max_length]
        truncated = len(full_text) > max_length

    # Extract the actual timestamp from the URL we ended up at
    actual_ts = None
    actual_match = re.search(r"/web/(\d+)", str(resp.url))
    if actual_match:
        actual_ts = actual_match.group(1)

    return {
        "url": url,
        "fetch_url": fetch_url,
        "resolved_url": str(resp.url),
        "timestamp": actual_ts,
        "content_type": content_type,
        "content_length": len(content),
        "truncated": truncated,
        "content": content,
    }


def format_markdown(data: dict) -> str:
    """Convert JSON output to human-readable markdown."""
    lines = []

    if "error" in data:
        lines.append(f"**Error:** {data['error']}")
        if "suggestion" in data:
            lines.append(f"**Suggestion:** {data['suggestion']}")
        return "\n".join(lines)

    if "snapshots" in data:
        lines.append("# Wayback Machine CDX Search")
        lines.append(f"**URL:** `{data['url']}`")
        lines.append(f"**Snapshots found:** {data['total_count']}")
        lines.append("")
        for i, snap in enumerate(data["snapshots"], 1):
            ts = snap.get("timestamp", "?")
            status = snap.get("statuscode", "?")
            mime = snap.get("mimetype", "?")
            snap_url = snap.get("snapshot_url", "")
            # Format timestamp for readability
            ts_fmt = ts
            if len(ts) >= 8:
                ts_fmt = f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}"
                if len(ts) >= 14:
                    ts_fmt += f" {ts[8:10]}:{ts[10:12]}:{ts[12:14]}"
            lines.append(f"{i}. **{ts_fmt}** (status: {status}, type: {mime})")
            lines.append(f"   {snap_url}")
    elif "available" in data:
        lines.append("# Wayback Machine Availability")
        lines.append(f"**URL:** `{data['url']}`")
        if data["available"]:
            snap = data["snapshot"]
            lines.append(f"**Available:** Yes")
            lines.append(f"**Timestamp:** {snap['timestamp']}")
            lines.append(f"**Snapshot URL:** {snap['url']}")
        else:
            lines.append("**Available:** No snapshots found")
    elif "content" in data:
        lines.append("# Wayback Machine Snapshot")
        lines.append(f"**URL:** `{data['url']}`")
        lines.append(f"**Timestamp:** {data.get('timestamp', '?')}")
        lines.append(f"**Content-Type:** {data.get('content_type', '?')}")
        lines.append(f"**Length:** {data.get('content_length', '?')} chars")
        if data.get("truncated"):
            lines.append("**Note:** Content was truncated")
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append(data["content"])

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Query the Wayback Machine for archived web pages.",
    )
    parser.add_argument(
        "--format",
        choices=["json", "markdown"],
        default="json",
        help="Output format (default: json)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    # cdx
    p_cdx = sub.add_parser("cdx", help="Search CDX API for snapshots of a URL")
    p_cdx.add_argument("url", help="URL to search for snapshots")
    p_cdx.add_argument("--from", dest="from_date", help="Start date (YYYYMMDD)")
    p_cdx.add_argument("--to", dest="to_date", help="End date (YYYYMMDD)")
    p_cdx.add_argument("--limit", type=int, default=25, help="Max results (default: 25)")
    p_cdx.add_argument("--offset", type=int, default=0, help="Starting offset (default: 0)")
    p_cdx.add_argument("--mime", help="Filter by MIME type (e.g., text/html)")
    p_cdx.add_argument("--status", help="Filter by HTTP status (e.g., 200)")
    p_cdx.add_argument(
        "--collapse",
        help="Collapse results by field (e.g., 'timestamp:8' for daily, 'digest' for unique)",
    )
    p_cdx.add_argument(
        "--sort",
        choices=["default", "closest", "reverse"],
        help="Sort order (default: oldest first, closest: nearest to --from, reverse: newest first)",
    )

    # available
    p_avail = sub.add_parser("available", help="Check if a snapshot exists")
    p_avail.add_argument("url", help="URL to check")
    p_avail.add_argument("--timestamp", help="Preferred timestamp (YYYYMMDDHHMMSS)")

    # fetch
    p_fetch = sub.add_parser("fetch", help="Fetch content from a snapshot")
    p_fetch.add_argument("url", help="URL to fetch (or full web.archive.org snapshot URL)")
    p_fetch.add_argument("--timestamp", help="Snapshot timestamp (YYYYMMDDHHMMSS)")
    p_fetch.add_argument("--raw", action="store_true", help="Return raw HTML instead of extracted text")
    p_fetch.add_argument(
        "--max-length",
        type=int,
        default=50000,
        help="Max content length in characters (default: 50000)",
    )

    args = parser.parse_args()

    with httpx.Client(
        headers={"User-Agent": USER_AGENT},
        timeout=30.0,
        follow_redirects=True,
    ) as client:
        if args.command == "cdx":
            result = do_cdx(
                client,
                args.url,
                args.from_date,
                args.to_date,
                args.limit,
                args.offset,
                args.mime,
                args.status,
                args.collapse,
                args.sort,
            )
        elif args.command == "available":
            result = do_available(client, args.url, args.timestamp)
        elif args.command == "fetch":
            result = do_fetch(client, args.url, args.timestamp, args.raw, args.max_length)
        else:
            parser.print_help()
            sys.exit(1)

    if args.format == "markdown":
        print(format_markdown(result))
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
