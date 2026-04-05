# /// script
# requires-python = ">=3.11"
# dependencies = ["selenium", "beautifulsoup4"]
# ///
"""
Discover threads from the Lost Media Wiki forums.

Navigates the LMW forum index (ProBoards-based), extracts thread listings
with metadata, and optionally selects a random subset for analysis.
Outputs JSON to stdout.

Usage:
    uv run discover_lmw_threads.py [--select N] [--history PATH] [--max-section-pages N]
"""

import argparse
import json
import logging
import random
import re
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlparse

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Forum structure — update if LMW changes their forum software
# ---------------------------------------------------------------------------
FORUM_BASE = "https://forums.lostmediawiki.com"

# Default board to scan — the Lost Media board is where active research happens.
# Other boards (Found Media, Help, etc.) aren't useful for discovering techniques.
# Use --boards to override.
DEFAULT_BOARDS = [
    {"id": "2", "slug": "lost-media", "name": "Lost Media"},
]

# CSS selectors for ProBoards forum pages
SEL_THREAD_ROW = "tr.item.thread"  # Thread rows in board listings
SEL_THREAD_LINK = "a.thread-link"  # Thread title links
SEL_THREAD_CREATED_BY = "span.thread-by a"  # Thread author
SEL_THREAD_STATS = "td.stats"  # Reply/view counts cell
SEL_THREAD_LAST_POST = "td.last-post"  # Last post info cell
SEL_THREAD_TIMESTAMP = "abbr.o-timestamp.time"  # Timestamps
SEL_PAGINATION = "ul.ui-pagination"  # Pagination element

# ---------------------------------------------------------------------------
# Rate limiting — be respectful to the LMW forums
# ---------------------------------------------------------------------------
PAGE_DELAY_MIN = 3.0
PAGE_DELAY_MAX = 6.0

# ---------------------------------------------------------------------------
# Selenium helpers (matching scrape_lmw_thread.py patterns)
# ---------------------------------------------------------------------------

def create_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    if sys.platform != "win32":
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
    return webdriver.Chrome(options=options)


def fetch_page(driver, url, wait_selector=None, retries=3):
    """Navigate to a URL and return the page source."""
    for attempt in range(retries):
        try:
            driver.get(url)
            delay = random.uniform(PAGE_DELAY_MIN, PAGE_DELAY_MAX)
            log.info(f"Waiting {delay:.1f}s before reading page...")
            time.sleep(delay)
            log.info(f"Page title: {driver.title}")
            if wait_selector:
                WebDriverWait(driver, 20).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, wait_selector))
                )
            if "rate limit" in driver.page_source.lower() or "too many requests" in driver.page_source.lower():
                log.warning("Rate limited by server. Backing off 30s...")
                time.sleep(30)
                if attempt < retries - 1:
                    continue
            return driver.page_source
        except TimeoutException:
            if attempt < retries - 1:
                backoff = 2 ** (attempt + 1) + random.uniform(1, 3)
                log.warning(f"Timeout on {url}, retrying in {backoff:.0f}s...")
                time.sleep(backoff)
            else:
                log.warning(f"Page did not load on {url} after {retries} attempts")
                return driver.page_source
        except WebDriverException as e:
            if attempt < retries - 1:
                backoff = 2 ** (attempt + 1) + random.uniform(1, 3)
                log.warning(f"WebDriver error on {url}: {e}, retrying in {backoff:.0f}s...")
                time.sleep(backoff)
            else:
                raise
    return None


# ---------------------------------------------------------------------------
# Board discovery
# ---------------------------------------------------------------------------

def get_boards(board_slugs=None):
    """Return the list of boards to scan. Use --boards to override defaults."""
    if board_slugs:
        allowed = set(s.strip() for s in board_slugs.split(","))
        # Build board list from known slugs, or synthesize entries for unknown ones
        boards = [b for b in DEFAULT_BOARDS if b["slug"] in allowed]
        for slug in allowed:
            if not any(b["slug"] == slug for b in boards):
                boards.append({"id": "0", "slug": slug, "name": slug.replace("-", " ").title()})
        log.info(f"Using requested boards: {[b['name'] for b in boards]}")
        return boards
    log.info(f"Using default boards: {[b['name'] for b in DEFAULT_BOARDS]}")
    return DEFAULT_BOARDS


# ---------------------------------------------------------------------------
# Thread listing extraction
# ---------------------------------------------------------------------------

def extract_threads_from_page(soup, board_name):
    """Extract thread metadata from a board listing page."""
    threads = []

    for row in soup.select(SEL_THREAD_ROW):
        thread = {"section": board_name}

        # Thread title and URL
        link = row.select_one(SEL_THREAD_LINK)
        if not link:
            # Fallback: any link with /thread/ in href
            link = row.find("a", href=re.compile(r"/thread/\d+"))
        if not link:
            continue

        href = link.get("href", "")
        thread["title"] = link.get_text(strip=True)
        thread["url"] = urljoin(FORUM_BASE, href)

        # Extract thread ID
        match = re.search(r"/thread/(\d+)", href)
        thread["thread_id"] = match.group(1) if match else None
        if not thread["thread_id"]:
            continue

        # Author
        author_link = row.select_one(SEL_THREAD_CREATED_BY)
        thread["author"] = author_link.get_text(strip=True) if author_link else "Unknown"

        # Stats (replies, views)
        thread["reply_count"] = 0
        thread["view_count"] = 0
        stats_cell = row.select_one(SEL_THREAD_STATS)
        if stats_cell:
            stats_text = stats_cell.get_text(strip=True)
            # ProBoards typically shows "X replies / Y views" or similar
            reply_match = re.search(r"(\d[\d,]*)\s*(?:replies|reply)", stats_text, re.I)
            if reply_match:
                thread["reply_count"] = int(reply_match.group(1).replace(",", ""))
            view_match = re.search(r"(\d[\d,]*)\s*(?:views|view)", stats_text, re.I)
            if view_match:
                thread["view_count"] = int(view_match.group(1).replace(",", ""))
        # Fallback: look for stats in dedicated span/div elements
        if thread["reply_count"] == 0:
            for el in row.find_all(string=re.compile(r"\d+\s*(?:replies|reply)", re.I)):
                match = re.search(r"(\d[\d,]*)", el)
                if match:
                    thread["reply_count"] = int(match.group(1).replace(",", ""))
                    break

        # Last activity timestamp
        thread["last_activity"] = None
        timestamp_el = row.select_one(SEL_THREAD_LAST_POST + " " + SEL_THREAD_TIMESTAMP)
        if not timestamp_el:
            timestamp_el = row.select_one(SEL_THREAD_TIMESTAMP)
        if timestamp_el:
            thread["last_activity"] = timestamp_el.get("title") or timestamp_el.get_text(strip=True)

        threads.append(thread)

    return threads


def get_board_page_urls(soup, board_url):
    """Extract pagination URLs from a board listing page."""
    pagination = soup.select_one(SEL_PAGINATION)
    if not pagination:
        return {}

    page_urls = {}
    for link in pagination.find_all("a", href=True):
        full_url = urljoin(board_url, link["href"])
        parsed = urlparse(full_url)
        params = parse_qs(parsed.query)
        if "page" in params:
            try:
                page_num = int(params["page"][0])
                page_urls[page_num] = full_url
            except (ValueError, IndexError):
                pass

    return page_urls


def scrape_board(driver, board, max_pages=3):
    """Scrape thread listings from a single board section."""
    board_url = f"{FORUM_BASE}/board/{board['id']}/{board['slug']}"
    log.info(f"Scraping board: {board['name']} ({board_url})")

    all_threads = []
    visited = set()
    current_url = board_url

    for page_num in range(1, max_pages + 1):
        if current_url in visited:
            break
        visited.add(current_url)

        source = fetch_page(driver, current_url, wait_selector=SEL_THREAD_ROW)
        if not source:
            log.warning(f"Failed to load {current_url}")
            break

        soup = BeautifulSoup(source, "html.parser")
        threads = extract_threads_from_page(soup, board["name"])

        if not threads:
            log.info(f"No threads found on page {page_num} of {board['name']}")
            break

        all_threads.extend(threads)
        log.info(f"Page {page_num}: {len(threads)} threads")

        # Find next page
        if page_num < max_pages:
            page_urls = get_board_page_urls(soup, current_url)
            next_page = page_num + 1
            if next_page in page_urls:
                current_url = page_urls[next_page]
            else:
                break

    return all_threads


# ---------------------------------------------------------------------------
# History management
# ---------------------------------------------------------------------------

def load_history(path):
    """Load scan history from JSON file."""
    if path and path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as e:
            log.warning(f"Could not load history from {path}: {e}")
    return {"version": 1, "last_run": None, "scanned_threads": {}, "open_pr": None}


def save_history(history, path):
    """Save scan history to JSON file."""
    if path:
        history["last_run"] = datetime.now(timezone.utc).isoformat()
        path.write_text(json.dumps(history, indent=2), encoding="utf-8")
        log.info(f"History saved to {path}")


# ---------------------------------------------------------------------------
# Selection
# ---------------------------------------------------------------------------

def select_threads(threads, n, history):
    """Select n random threads, excluding already-scanned ones."""
    scanned_ids = set(history.get("scanned_threads", {}).keys())
    unscanned = [t for t in threads if t["thread_id"] not in scanned_ids]

    if not unscanned:
        log.info("All discovered threads have been scanned previously")
        return []

    # Deduplicate by thread_id (same thread may appear in multiple pages)
    seen = set()
    unique = []
    for t in unscanned:
        if t["thread_id"] not in seen:
            seen.add(t["thread_id"])
            unique.append(t)

    count = min(n, len(unique))
    selected = random.sample(unique, count)
    log.info(f"Selected {count} threads from {len(unique)} unscanned candidates")
    return selected


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Discover LMW forum threads")
    parser.add_argument("--select", type=int, default=0,
                        help="Randomly select N threads (0 = output all)")
    parser.add_argument("--history", type=str, default=None,
                        help="Path to scan history JSON (for filtering already-scanned threads)")
    parser.add_argument("--max-section-pages", type=int, default=3,
                        help="Max pages to scrape per board section (default: 3)")
    parser.add_argument("--boards", type=str, default=None,
                        help="Comma-separated board slugs to scan (default: all non-skipped)")
    args = parser.parse_args()

    # Check for Chrome/Chromium before starting
    chrome_names = ["google-chrome", "chromium", "chromium-browser"]
    if sys.platform == "win32":
        chrome_names = ["chrome", "chrome.exe"]
    has_chrome = any(shutil.which(name) for name in chrome_names)
    if not has_chrome and sys.platform == "win32":
        # Selenium finds Chrome in standard install paths on Windows even if not in PATH
        from pathlib import PureWindowsPath
        import os
        for prog_dir in [os.environ.get("PROGRAMFILES", ""), os.environ.get("PROGRAMFILES(X86)", ""), os.environ.get("LOCALAPPDATA", "")]:
            if prog_dir and (PureWindowsPath(prog_dir) / "Google" / "Chrome" / "Application" / "chrome.exe").is_file():
                has_chrome = True
                break
    if not has_chrome:
        log.error("No Chrome/Chromium binary found.")
        if sys.platform == "win32":
            log.error("Install Google Chrome from https://www.google.com/chrome/")
        else:
            log.error("Install Chromium or run scripts/setup-cloud-env.sh.")
        sys.exit(1)

    history_path = Path(args.history) if args.history else None
    history = load_history(history_path)

    driver = None
    try:
        driver = create_driver()
        log.info("WebDriver initialized")

        boards = get_boards(args.boards)
        all_threads = []
        for board in boards:
            threads = scrape_board(driver, board, max_pages=args.max_section_pages)
            all_threads.extend(threads)

    except WebDriverException as e:
        log.error(f"WebDriver error: {e}")
        log.error("Ensure Chrome/Chromium is installed.")
        sys.exit(1)
    finally:
        if driver:
            driver.quit()
            log.info("WebDriver closed")

    log.info(f"Total threads discovered: {len(all_threads)}")

    if args.select > 0:
        output = select_threads(all_threads, args.select, history)
    else:
        # Deduplicate
        seen = set()
        output = []
        for t in all_threads:
            if t["thread_id"] not in seen:
                seen.add(t["thread_id"])
                output.append(t)

    # Output JSON to stdout (logging goes to stderr)
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
