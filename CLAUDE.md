# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

A Claude Code plugin that provides a lost media research skill. It is **not** a traditional software project — there is no build step, no tests, no compiled code. The repository is a plugin definition consisting of:

- **`.claude-plugin/plugin.json`** — Plugin metadata (name, description, author)
- **`.mcp.json`** — MCP server configuration (10 servers for research tools)
- **`skills/lost-media-search/SKILL.md`** — The core skill definition (research methodology, investigation workflow)
- **`skills/lost-media-search/references/`** — 17 detailed reference guides for specific research scenarios
- **`skills/lost-media-search/scripts/scrape_lmw_thread.py`** — Python script to scrape LMW forum threads (run via `uv run`, no pre-installation needed)
- **`skills/lost-media-search/scripts/query_musicbrainz.py`** — MusicBrainz search, lookup, and search-to-detail chaining with rate limiting
- **`skills/lost-media-search/scripts/query_viaf.py`** — VIAF authority record search and linked identifier extraction
- **`skills/lost-media-search/scripts/query_gallica.py`** — Gallica/BnF SRU search with CQL query building and XML parsing
- **`skills/lost-media-search/scripts/query_ndl.py`** — National Diet Library (Japan) search with XML parsing
- **`skills/lost-media-search/scripts/query_wikidata_sparql.py`** — Wikidata SPARQL queries with pre-built templates for lost media research
- **`skills/lost-media-search/scripts/trace_authority.py`** — Cross-reference a creator across VIAF, LOC, MusicBrainz, Wikidata, and HathiTrust
- **`skills/lost-media-search/scripts/query_wayback.py`** — Wayback Machine CDX search, snapshot fetching, and availability checks with automatic retries
- **`skills/lost-media-search/scripts/discover_reddit_threads.py`** — Reddit thread discovery and scraping via Reddit API (redditwarp), used by the forum analysis workflow

## Architecture

The plugin works through Claude Code's plugin system. When installed, it:

1. Registers MCP servers (defined in `.mcp.json`) that provide tools for web search, archive access, and video/audio analysis
2. Exposes the `lost-media-search` skill (defined in `SKILL.md`) that triggers automatically when users describe missing or forgotten media

**SKILL.md** is the most important file. It defines the complete research methodology: classification (Step 1), trait analysis (Step 2), 8-layer search strategy (Step 3), contact methodology (Step 4), and assessment/reporting (Step 5). Reference files in `references/` are loaded on-demand when specific scenarios arise.

The skill is designed to work with an **investigations directory** (scaffolded by the agent on first use) where search logs, leads, dead ends, and evidence are tracked per investigation. The scaffold (workspace `CLAUDE.md` and `.gitignore`) is inlined in `skills/lost-media-search/references/investigation-setup.md` — the skill writes those files directly rather than copying from a templates directory.

## MCP Servers

All user-provided configuration is declared in `.claude-plugin/plugin.json` under `userConfig` and referenced from `.mcp.json` via `${user_config.KEY}` substitution. Claude Code prompts the user for each value when the plugin is enabled. Sensitive values (`tavily_api_key`, `gemini_api_key`, `google_vision_api_key`, `reddit_client_secret`, `reddit_refresh_token`) go to the system keychain; non-sensitive values (`searxng_url`, `ytdlp_cookies_from_browser`, `ytdlp_cookies_file`, `reddit_client_id`) go to `~/.claude/settings.json` under `pluginConfigs["lost-media-search"].options`. Every prompt accepts a blank value — the corresponding MCP server's tools become unavailable but the rest of the plugin keeps working. The `yt-dl` server accepts either a browser name (`chrome`, `firefox`, etc.) via `ytdlp_cookies_from_browser` or a Netscape-format `cookies.txt` path via `ytdlp_cookies_file` — **strongly recommended** because without cookies YouTube aggressively blocks yt-dlp, breaking even basic metadata lookups. If both are set, `ytdlp_cookies_file` takes priority. See [yt-dlp-mcp cookies docs](https://github.com/kevinwatt/yt-dlp-mcp/blob/main/docs/cookies.md) for setup. The `reddit` server works anonymously without credentials; the optional Reddit OAuth values only raise rate limits. The `reddit` server uses `uvx` (Python); all others use `npx`.

## Plugin Installation

```
/plugin install lost-media-search@github:lawriec/lost-media-search-plugin
```

## Editing Guidelines

- **SKILL.md changes** affect the core research behavior. The methodology follows *The Lost Media and Research Handbook* by Ziggy Cashmere — preserve the structured step-based approach and search layer ordering.
- **Reference files** are self-contained guides. Each is read by the skill only when relevant to the current research scenario. They should remain independently useful.
- **`.mcp.json`** references `userConfig` values via `${user_config.KEY}` substitution (see [Plugins reference — User configuration](https://code.claude.com/docs/en/plugins-reference#user-configuration)). To add a new credential: declare it in `.claude-plugin/plugin.json`'s `userConfig` block with `type` (usually `"string"`), `title`, `description`, and `sensitive` flag, then reference it in the relevant MCP server's `env` block. `type` and `title` are required — omitting them will fail plugin install with a manifest validation error. Bumping `version` in `plugin.json` is required for existing installs to pick up `userConfig` schema changes — Claude Code caches plugins by version.
