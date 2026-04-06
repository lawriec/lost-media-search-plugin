# /// script
# requires-python = ">=3.11"
# dependencies = ["redditwarp>=1.3.0", "httpx"]
# ///
"""
Discover and scrape threads from Reddit subreddits.

Fetches thread listings from specified subreddits (default: r/lostmedia),
optionally reads full post content with comments, and outputs results as
JSON to stdout or markdown files to a scan directory.

Uses redditwarp (same library as the mcp-reddit MCP server) for Reddit API
access. Works without credentials (anonymous mode) but respects rate limits.
The httpx dependency is required for redditwarp's HTTP transport on some platforms.

Usage:
    uv run discover_reddit_threads.py [--subreddit NAME] [--sort hot|new|top] [--limit N] [--select N]
    uv run discover_reddit_threads.py --subreddit lostmedia --select 5 --with-comments --output-dir reddit-scan/
"""

import argparse
import json
import logging
import os
import random
import re

import redditwarp.SYNC
from redditwarp.models.submission_SYNC import LinkPost, TextPost

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Default subreddits for lost media research
# ---------------------------------------------------------------------------
DEFAULT_SUBREDDITS = ["lostmedia"]


# ---------------------------------------------------------------------------
# Thread discovery
# ---------------------------------------------------------------------------


def submission_to_dict(submission, subreddit):
    """Convert a redditwarp submission to a dict."""
    is_text = isinstance(submission, TextPost)
    return {
        "post_id": str(submission.id36),
        "title": submission.title,
        "author": str(submission.author_display_name) if submission.author_display_name else "[deleted]",
        "score": submission.score,
        "comment_count": submission.comment_count,
        "url": submission.permalink,
        "subreddit": subreddit,
        "created_utc": submission.created_ut,
        "is_text": is_text,
        "link_url": submission.permalink if isinstance(submission, LinkPost) else None,
        "flair": submission.flair.text if submission.flair and submission.flair.text else None,
        "body": submission.body or "" if is_text else "",
    }


def fetch_threads(client, subreddit, sort="hot", limit=25):
    """Fetch thread listings from a subreddit."""
    log.info(f"Fetching {sort} threads from r/{subreddit} (limit={limit})")

    threads = []
    try:
        if sort == "hot":
            submissions = client.p.subreddit.pull.hot(subreddit, amount=limit)
        elif sort == "new":
            submissions = client.p.subreddit.pull.new(subreddit, amount=limit)
        elif sort == "top":
            submissions = client.p.subreddit.pull.top(subreddit, amount=limit)
        else:
            log.error(f"Unknown sort: {sort}")
            return threads

        for submission in submissions:
            threads.append(submission_to_dict(submission, subreddit))

    except Exception as e:
        log.error(f"Error fetching from r/{subreddit}: {e}")

    log.info(f"Fetched {len(threads)} threads from r/{subreddit}")
    return threads


def fetch_post_with_comments(client, post_id, subreddit, comment_limit=20):
    """Fetch a single post with its comment tree."""
    log.info(f"Fetching post {post_id} with comments")

    try:
        submission_id = int(post_id, 36)
        tree_node = client.p.comment_tree.fetch(submission_id, sort="top", limit=comment_limit)
        submission = tree_node.value

        post = submission_to_dict(submission, subreddit)
        post["comments"] = []

        for child in tree_node.children:
            comment = extract_comment(child)
            if comment:
                post["comments"].append(comment)

        log.info(f"Fetched post with {len(post['comments'])} top-level comments")
        return post

    except Exception as e:
        log.error(f"Error fetching post {post_id}: {e}")
        return None


def extract_comment(node, depth=0, max_depth=3):
    """Recursively extract a comment and its replies."""
    if depth > max_depth:
        return None

    try:
        comment = node.value
        result = {
            "author": str(comment.author_display_name) if comment.author_display_name else "[deleted]",
            "score": comment.score,
            "body": comment.body or "",
            "replies": [],
        }

        for child in node.children:
            reply = extract_comment(child, depth + 1, max_depth)
            if reply:
                result["replies"].append(reply)

        return result
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Selection
# ---------------------------------------------------------------------------


def select_threads(threads, n):
    """Select n random threads, deduplicating by post_id."""
    seen = set()
    unique = []
    for t in threads:
        if t["post_id"] not in seen:
            seen.add(t["post_id"])
            unique.append(t)

    count = min(n, len(unique))
    selected = random.sample(unique, count)
    log.info(f"Selected {count} threads from {len(unique)} candidates")
    return selected


# ---------------------------------------------------------------------------
# Markdown output
# ---------------------------------------------------------------------------


def thread_to_markdown(post):
    """Convert a post with comments to markdown."""
    lines = []
    lines.append(f"# {post['title']}")
    lines.append("")
    lines.append(f"**Author:** u/{post['author']}  ")
    lines.append(f"**Score:** {post['score']} | **Comments:** {post.get('comment_count', '?')}  ")
    if post.get("flair"):
        lines.append(f"**Flair:** {post['flair']}  ")
    lines.append(f"**URL:** {post['url']}")
    lines.append("")

    if post.get("body"):
        lines.append("---")
        lines.append("")
        lines.append(post["body"])
        lines.append("")

    if post.get("comments"):
        lines.append("---")
        lines.append("")
        lines.append("## Comments")
        lines.append("")
        for comment in post["comments"]:
            lines.extend(format_comment(comment, depth=0))

    return "\n".join(lines)


def format_comment(comment, depth=0):
    """Format a comment and its replies as markdown."""
    lines = []
    prefix = "> " * (depth + 1) if depth > 0 else ""

    lines.append(f"{prefix}**u/{comment['author']}** (score: {comment['score']})")
    lines.append(f"{prefix}")

    for line in comment["body"].split("\n"):
        lines.append(f"{prefix}{line}")

    lines.append("")

    for reply in comment.get("replies", []):
        lines.extend(format_comment(reply, depth + 1))

    return lines


def write_scan_output(posts, output_dir):
    """Write scraped posts as markdown files to a scan directory."""
    os.makedirs(output_dir, exist_ok=True)

    for post in posts:
        filename = re.sub(r"[^\w\-]", "_", post["post_id"])
        filepath = os.path.join(output_dir, f"{filename}.md")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(thread_to_markdown(post))
        log.info(f"Wrote {filepath}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(description="Discover Reddit threads for lost media research")
    parser.add_argument(
        "--subreddit",
        type=str,
        default=None,
        help="Subreddit to scan (without r/ prefix). Can be comma-separated. Default: lostmedia",
    )
    parser.add_argument(
        "--sort",
        type=str,
        choices=["hot", "new", "top"],
        default="hot",
        help="Sort order (default: hot)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=25,
        help="Max threads to fetch per subreddit (default: 25)",
    )
    parser.add_argument(
        "--select",
        type=int,
        default=0,
        help="Randomly select N threads from results (0 = all)",
    )
    parser.add_argument(
        "--with-comments",
        action="store_true",
        help="Fetch full post content with comments for selected threads",
    )
    parser.add_argument(
        "--comment-limit",
        type=int,
        default=20,
        help="Max top-level comments per post (default: 20)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Write markdown files to this directory (default: JSON to stdout only)",
    )
    args = parser.parse_args()

    subreddits = [s.strip() for s in (args.subreddit or ",".join(DEFAULT_SUBREDDITS)).split(",")]

    client = redditwarp.SYNC.Client()

    try:
        all_threads = []
        for subreddit in subreddits:
            threads = fetch_threads(client, subreddit, sort=args.sort, limit=args.limit)
            all_threads.extend(threads)

        if args.select > 0:
            output = select_threads(all_threads, args.select)
        else:
            seen = set()
            output = []
            for t in all_threads:
                if t["post_id"] not in seen:
                    seen.add(t["post_id"])
                    output.append(t)

        if args.with_comments:
            detailed = []
            for thread in output:
                post = fetch_post_with_comments(
                    client, thread["post_id"], thread["subreddit"], comment_limit=args.comment_limit
                )
                if post:
                    detailed.append(post)
                else:
                    detailed.append(thread)
            output = detailed

        if args.output_dir:
            write_scan_output(output, args.output_dir)

        print(json.dumps(output, indent=2, default=str))

    finally:
        client.close()


if __name__ == "__main__":
    main()
