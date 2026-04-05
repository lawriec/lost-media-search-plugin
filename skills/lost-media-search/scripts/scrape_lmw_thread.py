# /// script
# requires-python = ">=3.11"
# dependencies = ["selenium", "beautifulsoup4", "requests"]
# ///
"""
Scrape a Lost Media Wiki forum thread using Selenium.

The LMW forums block standard scrapers, so this script uses a headless browser
to load pages, then extracts posts, images, and attachments into a markdown file
suitable for reading during investigations.

Usage:
    uv run scrape_lmw_thread.py <url> --output-dir <path> [--no-images]
"""

import argparse
import logging
import os
import random
import re
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlparse

import requests
from bs4 import BeautifulSoup, NavigableString, Tag
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# CSS selectors — update these if LMW changes their forum software
# ---------------------------------------------------------------------------
SEL_POST = "tr.item.post.js-post"
SEL_TITLE = "div.title-bar h1"
SEL_TIMESTAMP = "abbr.o-timestamp.time"
SEL_MESSAGE = "div.message"
SEL_MINI_PROFILE = "div.mini-profile"
SEL_USERNAME = "a.o-user-link"
SEL_USER_INFO = "div.info"
SEL_QUOTE = ".message .quote"
SEL_LIKES = "span.likes"
SEL_PAGINATION = "ul.ui-pagination"

# URL patterns to skip when downloading images (avatars, UI elements)
SKIP_IMAGE_PATTERNS = [
    "/avatars/",
    "/avatar/",
    "/icons/",
    "/emoji/",
    "/smilies/",
    "gravatar.com",
    "defaultavatar",
]

# ---------------------------------------------------------------------------
# Rate limiting — be respectful to the LMW forums
# ---------------------------------------------------------------------------
# These are community-run forums, not a commercial CDN. Treat them gently.

# Delay between page fetches (seconds). Randomised within this range to look
# more human and avoid triggering rate-limit heuristics.
PAGE_DELAY_MIN = 3.0
PAGE_DELAY_MAX = 6.0

# Delay between individual image downloads (seconds).
IMAGE_DELAY_MIN = 0.5
IMAGE_DELAY_MAX = 1.5

# Maximum number of pages to scrape in a single run. Safety valve to prevent
# accidentally hammering the server on a 100-page thread. Increase with
# --max-pages if you genuinely need more.
DEFAULT_MAX_PAGES = 50

# ---------------------------------------------------------------------------
# Selenium helpers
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


def fetch_page(driver, url, retries=3):
    """Navigate to a URL and return the page source. Retries on failure."""
    wait = WebDriverWait(driver, 5)
    for attempt in range(retries):
        try:
            driver.get(url)
            # Respectful delay — wait before even checking for content
            delay = random.uniform(PAGE_DELAY_MIN, PAGE_DELAY_MAX)
            log.info(f"Waiting {delay:.1f}s before reading page...")
            time.sleep(delay)
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, SEL_POST)))
            # Check for rate limiting (forum may return a block page)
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
                log.warning(f"Posts did not load on {url} after {retries} attempts")
                return driver.page_source  # return whatever we got
        except WebDriverException as e:
            if attempt < retries - 1:
                backoff = 2 ** (attempt + 1) + random.uniform(1, 3)
                log.warning(f"WebDriver error on {url}: {e}, retrying in {backoff:.0f}s...")
                time.sleep(backoff)
            else:
                raise
    return None


# ---------------------------------------------------------------------------
# Pagination
# ---------------------------------------------------------------------------


def get_page_urls(soup, base_url):
    """Extract all page URLs from the pagination element."""
    pagination = soup.find("ul", class_="ui-pagination")
    if not pagination:
        return []

    parsed_base = urlparse(base_url)
    page_urls = {}

    for link in pagination.find_all("a", href=True):
        full_url = urljoin(base_url, link["href"])
        parsed = urlparse(full_url)
        if parsed.path != parsed_base.path:
            continue
        params = parse_qs(parsed.query)
        if "page" in params:
            try:
                page_num = int(params["page"][0])
                page_urls[page_num] = full_url
            except (ValueError, IndexError):
                pass

    return page_urls


def get_current_page(url):
    """Extract current page number from URL, default 1."""
    params = parse_qs(urlparse(url).query)
    if "page" in params:
        try:
            return int(params["page"][0])
        except (ValueError, IndexError):
            pass
    return 1


# ---------------------------------------------------------------------------
# HTML to Markdown
# ---------------------------------------------------------------------------


def html_to_markdown(element, image_map=None):
    """Convert a BeautifulSoup element's content to markdown."""
    if image_map is None:
        image_map = {}
    parts = []
    _convert_children(element, parts, image_map)
    text = "".join(parts)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _convert_children(parent, parts, image_map):
    """Process all children of an element."""
    for child in parent.children:
        _convert_node(child, parts, image_map)


def _convert_node(node, parts, image_map):
    if isinstance(node, NavigableString):
        text = str(node)
        if text.strip():
            parts.append(text)
        elif parts and not parts[-1].endswith("\n"):
            parts.append(" ")
        return

    if not isinstance(node, Tag):
        return

    tag = node.name

    # Quote blocks
    if tag == "blockquote" or (tag == "div" and "quote" in node.get("class", [])):
        attribution = node.find("div", class_="attribution", recursive=False)
        attr_text = ""
        if attribution:
            attr_text = attribution.get_text(strip=True)
            attribution.decompose()

        inner_parts = []
        _convert_children(node, inner_parts, image_map)
        inner = "".join(inner_parts).strip()
        if attr_text:
            parts.append(f"\n> **{attr_text}**\n")
        quoted = "\n".join(f"> {line}" for line in inner.split("\n"))
        parts.append(quoted)
        parts.append("\n\n")
        return

    # Links
    if tag == "a" and node.get("href"):
        href = node["href"]
        link_text = node.get_text(strip=True)
        if link_text and href:
            parts.append(f"[{link_text}]({href})")
        elif href:
            parts.append(href)
        return

    # Images
    if tag == "img":
        src = node.get("src", "")
        alt = node.get("alt", "")
        if src and not any(p in src for p in SKIP_IMAGE_PATTERNS):
            local = image_map.get(src)
            if local:
                parts.append(f"![{alt}]({local})")
                parts.append(f"\n<!-- Original: {src} -->\n")
            else:
                parts.append(f"![{alt}]({src})")
        return

    # Bold
    if tag in ("b", "strong"):
        inner_parts = []
        _convert_children(node, inner_parts, image_map)
        inner = "".join(inner_parts).strip()
        if inner:
            parts.append(f"**{inner}**")
        return

    # Italic
    if tag in ("i", "em"):
        inner_parts = []
        _convert_children(node, inner_parts, image_map)
        inner = "".join(inner_parts).strip()
        if inner:
            parts.append(f"*{inner}*")
        return

    # Line breaks
    if tag == "br":
        parts.append("\n")
        return

    # Lists
    if tag == "ul":
        parts.append("\n")
        for li in node.find_all("li", recursive=False):
            inner_parts = []
            _convert_children(li, inner_parts, image_map)
            parts.append(f"- {''.join(inner_parts).strip()}\n")
        parts.append("\n")
        return

    if tag == "ol":
        parts.append("\n")
        for i, li in enumerate(node.find_all("li", recursive=False), 1):
            inner_parts = []
            _convert_children(li, inner_parts, image_map)
            parts.append(f"{i}. {''.join(inner_parts).strip()}\n")
        parts.append("\n")
        return

    # Paragraphs / divs
    if tag in ("p", "div"):
        _convert_children(node, parts, image_map)
        parts.append("\n\n")
        return

    # Default: recurse into children
    _convert_children(node, parts, image_map)


# ---------------------------------------------------------------------------
# Post parsing
# ---------------------------------------------------------------------------


def parse_post(post_el, post_number, image_map):
    """Parse a single post element into a dict."""
    data = {"number": post_number}

    # Timestamp
    ts = post_el.find("abbr", class_="o-timestamp")
    if not ts:
        ts = post_el.find("abbr", class_="time")
    data["timestamp"] = ts.get("title", "N/A") if ts else "N/A"

    # Username and post count
    profile = post_el.find("div", class_="mini-profile")
    if profile:
        user_link = profile.find("a", class_="o-user-link")
        data["username"] = user_link.get_text(strip=True) if user_link else "N/A"

        info_div = profile.find("div", class_="info")
        data["user_posts"] = "N/A"
        if info_div:
            info_text = info_div.get_text(strip=True)
            if "Posts:" in info_text:
                try:
                    data["user_posts"] = info_text.split("Posts:")[1].strip()
                except IndexError:
                    pass
    else:
        data["username"] = "N/A"
        data["user_posts"] = "N/A"

    # Content
    message = post_el.find("div", class_="message")
    if message:
        # Collect image URLs before converting to markdown
        data["image_urls"] = []
        for img in message.find_all("img"):
            src = img.get("src", "")
            if src and not any(p in src for p in SKIP_IMAGE_PATTERNS):
                data["image_urls"].append(src)

        data["content"] = html_to_markdown(message, image_map)
    else:
        data["content"] = ""
        data["image_urls"] = []

    # Is reply (has quote)
    data["is_reply"] = bool(post_el.select_one(SEL_QUOTE))

    # Likes
    likes_span = post_el.find("span", class_="likes")
    data["likes"] = 0
    if likes_span and "&nbsp;" not in str(likes_span):
        liked_users = likes_span.find_all("a", class_="user-link")
        data["likes"] = len(liked_users)

    return data


# ---------------------------------------------------------------------------
# Image downloading
# ---------------------------------------------------------------------------


def download_images(image_urls, output_dir, base_url):
    """Download images and return a mapping of original URL → local relative path."""
    if not image_urls:
        return {}

    images_dir = output_dir / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    image_map = {}
    seen_filenames = set()
    counter = 0

    for url in image_urls:
        full_url = urljoin(base_url, url)
        if full_url in image_map:
            continue

        counter += 1
        # Determine filename
        parsed = urlparse(full_url)
        original_name = os.path.basename(parsed.path)
        if not original_name or original_name == "/":
            original_name = f"image_{counter}"

        # Ensure unique filename
        name, ext = os.path.splitext(original_name)
        if not ext:
            ext = ".jpg"
        filename = f"{name}{ext}"
        if filename in seen_filenames:
            filename = f"{name}_{counter}{ext}"
        seen_filenames.add(filename)

        try:
            # Throttle image downloads
            time.sleep(random.uniform(IMAGE_DELAY_MIN, IMAGE_DELAY_MAX))
            resp = requests.get(
                full_url,
                timeout=15,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
            )
            if resp.status_code == 200:
                (images_dir / filename).write_bytes(resp.content)
                image_map[url] = f"images/{filename}"
                log.info(f"Downloaded: {filename}")
            elif resp.status_code == 429:
                log.warning(f"Rate limited (429) downloading {full_url}, stopping image downloads")
                break
            else:
                log.warning(f"HTTP {resp.status_code} downloading {full_url}")
        except Exception as e:
            log.warning(f"Failed to download {full_url}: {e}")

    return image_map


# ---------------------------------------------------------------------------
# Markdown rendering
# ---------------------------------------------------------------------------


def render_markdown(thread_title, thread_url, posts, page_count, scrape_date):
    """Render all posts as a markdown document."""
    lines = [
        "---",
        f"url: {thread_url}",
        f'title: "{thread_title}"',
        f"scraped: {scrape_date}",
        f"pages: {page_count}",
        f"posts: {len(posts)}",
        "---",
        "",
        f"# {thread_title}",
        "",
        f"Source: {thread_url}",
        "",
        "---",
        "",
    ]

    for post in posts:
        meta_parts = []
        if post["user_posts"] != "N/A":
            meta_parts.append(f"{post['user_posts']} posts")
        if post["likes"] > 0:
            meta_parts.append(f"{post['likes']} likes")
        meta_str = f"*{' | '.join(meta_parts)}*\n" if meta_parts else ""

        lines.append(f"## Post {post['number']} — {post['username']} ({post['timestamp']})")
        if meta_str:
            lines.append(meta_str)
        lines.append("")
        lines.append(post["content"])
        lines.append("")
        lines.append("---")
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def extract_thread_id(url):
    """Extract thread ID from LMW forum URL."""
    # URLs look like: /thread/12345/thread-title or /thread/12345/thread-title?page=2
    match = re.search(r"/thread/(\d+)", url)
    return match.group(1) if match else "unknown"


def main():
    parser = argparse.ArgumentParser(description="Scrape a Lost Media Wiki forum thread")
    parser.add_argument("url", help="LMW forum thread URL")
    parser.add_argument("--output-dir", required=True, help="Output directory (e.g. investigation downloads folder)")
    parser.add_argument("--no-images", action="store_true", help="Skip downloading images")
    parser.add_argument(
        "--max-pages",
        type=int,
        default=DEFAULT_MAX_PAGES,
        help=f"Maximum pages to scrape (default: {DEFAULT_MAX_PAGES})",
    )
    args = parser.parse_args()

    thread_url = args.url
    output_base = Path(args.output_dir)
    thread_id = extract_thread_id(thread_url)
    output_dir = output_base / f"lmw-thread-{thread_id}"
    output_dir.mkdir(parents=True, exist_ok=True)

    scrape_date = time.strftime("%Y-%m-%d")
    thread_title = "Unknown Thread"
    all_posts = []
    all_image_urls = []

    # Phase 1: Scrape all pages and collect posts + image URLs
    driver = None
    try:
        driver = create_driver()
        log.info("WebDriver initialized")

        visited = set()
        current_url = thread_url
        page_count = 0

        while current_url and current_url not in visited:
            if page_count >= args.max_pages:
                log.warning(f"Reached page limit ({args.max_pages}). Use --max-pages to increase.")
                break

            visited.add(current_url)
            page_count += 1
            page_num = get_current_page(current_url)
            log.info(f"Fetching page {page_num}...")

            source = fetch_page(driver, current_url)
            if not source:
                log.error(f"Failed to fetch {current_url}")
                break

            soup = BeautifulSoup(source, "html.parser")

            # Thread title (first page only)
            if page_count == 1:
                title_el = soup.select_one(SEL_TITLE)
                if title_el:
                    thread_title = title_el.get_text(strip=True)
                    log.info(f"Thread: {thread_title}")

            # Parse posts (first pass — no image map yet, just collect URLs)
            posts = soup.find_all("tr", class_=["item", "post", "js-post"])
            if not posts:
                log.warning(f"No posts found on page {page_num}")
                break

            for post_el in posts:
                post_data = parse_post(post_el, len(all_posts) + 1, {})
                all_posts.append(post_data)
                all_image_urls.extend(post_data.get("image_urls", []))

            log.info(f"Page {page_num}: {len(posts)} posts")

            # Find next page
            page_urls = get_page_urls(soup, current_url)
            next_url = None
            for pnum in sorted(page_urls.keys()):
                if pnum > page_num and page_urls[pnum] not in visited:
                    next_url = page_urls[pnum]
                    break

            current_url = next_url

    except WebDriverException as e:
        log.error(f"WebDriver error: {e}")
        log.error("Ensure Chrome/Chromium is installed. Selenium Manager will download ChromeDriver automatically.")
        sys.exit(1)
    finally:
        if driver:
            driver.quit()
            log.info("WebDriver closed")

    if not all_posts:
        log.error("No posts scraped. Check the URL and try again.")
        sys.exit(1)

    # Phase 2: Download images and patch references in post content
    image_map = {}
    if not args.no_images and all_image_urls:
        unique_urls = list(dict.fromkeys(all_image_urls))  # dedupe preserving order
        log.info(f"Downloading {len(unique_urls)} images...")
        image_map = download_images(unique_urls, output_dir, thread_url)

    if image_map:
        # Replace original image URLs with local paths in post content
        for post in all_posts:
            for original_url, local_path in image_map.items():
                post["content"] = post["content"].replace(f"]({original_url})", f"]({local_path})")
                # Also add provenance comment after local image references
                post["content"] = post["content"].replace(
                    f"]({local_path})",
                    f"]({local_path})\n<!-- Original: {original_url} -->",
                )

    # Phase 3: Write markdown
    md = render_markdown(thread_title, thread_url, all_posts, page_count, scrape_date)
    md_path = output_dir / "thread.md"
    md_path.write_text(md, encoding="utf-8")

    # Summary
    img_count = len(image_map)
    print(f'Scraped {len(all_posts)} posts across {page_count} pages from "{thread_title}"')
    print(f"Output: {md_path}")
    if img_count:
        print(f"Images: {img_count} downloaded to {output_dir / 'images'}")


if __name__ == "__main__":
    main()
