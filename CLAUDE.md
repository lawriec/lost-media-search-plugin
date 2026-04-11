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

User-provided configuration is declared in `.claude-plugin/plugin.json` under `userConfig` using UPPERCASE keys that mirror standard environment variable names (`TAVILY_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_VISION_API_KEY`, `SEARXNG_URL`, `YTDLP_COOKIES_FROM_BROWSER`, `YTDLP_COOKIES_FILE`, `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `REDDIT_REFRESH_TOKEN`). `.mcp.json` references these as plain `${KEY}` substitutions — **not** the `${user_config.KEY}` namespaced form — so values can come from either source: (a) the `/plugin` configure UI, which stores them in `settings.json`/OS keychain and exports them to MCP subprocesses as env vars, or (b) shell environment variables exported in the user's shell before launching `claude`. If a key is set in both, the `/plugin` configure value takes precedence. Every value is optional — leaving a key blank disables that MCP server's tools but leaves the rest of the plugin working. The `yt-dl` server accepts either a browser name (`chrome`, `firefox`, etc.) via `YTDLP_COOKIES_FROM_BROWSER` or a Netscape-format `cookies.txt` path via `YTDLP_COOKIES_FILE` — **strongly recommended** because without cookies YouTube aggressively blocks yt-dlp, breaking even basic metadata lookups. If both are set, `YTDLP_COOKIES_FILE` takes priority. See [yt-dlp-mcp cookies docs](https://github.com/kevinwatt/yt-dlp-mcp/blob/main/docs/cookies.md) for setup. The `reddit` server works anonymously without credentials; the optional Reddit OAuth values only raise rate limits. The `reddit` server uses `uvx` (Python); all others use `npx`.

## Plugin Installation

From the marketplace:

```
/plugin marketplace add lawriec/lost-media-search-plugin
/plugin install lost-media-search@lost-media-search-plugin
```

Direct from GitHub:

```
/plugin install lost-media-search@github:lawriec/lost-media-search-plugin
```

## Editing Guidelines

- **SKILL.md changes** affect the core research behavior. The methodology follows *The Lost Media and Research Handbook* by Ziggy Cashmere — preserve the structured step-based approach and search layer ordering.
- **Reference files** are self-contained guides. Each is read by the skill only when relevant to the current research scenario. They should remain independently useful.
- **`.mcp.json`** references credentials via plain `${KEY}` substitution (see [Plugins reference — User configuration](https://code.claude.com/docs/en/plugins-reference#user-configuration) and [MCP env var expansion](https://code.claude.com/docs/en/mcp#environment-variable-expansion-in-mcp-json)). Use UPPERCASE env-var-style keys, **not** the `${user_config.key}` namespaced form — plain `${KEY}` resolves from both the `/plugin` configure options and the shell env, giving users two independent configuration paths. To add a new credential: declare it in `.claude-plugin/plugin.json`'s `userConfig` block with `type` (usually `"string"`), `title`, `description`, and `sensitive` flag (keep the key name UPPERCASE to match env var convention), then reference it in the relevant MCP server's `env` block as `"${NEW_KEY}"`. `type` and `title` are required — omitting them will fail plugin install with a manifest validation error. Bumping `version` in `plugin.json` is required for existing installs to pick up `userConfig` schema changes — Claude Code caches plugins by version.
