# Lost Media Search Plugin

A [Claude Code plugin](https://docs.anthropic.com/en/docs/claude-code/plugins) for tracking down lost, obscure, and forgotten media — TV shows, films, music, video games, commercials, broadcasts, and other vanished content.

Built on the methodology from *The Lost Media and Research Handbook* by Ziggy Cashmere, adapted for use with Claude Code's digital tools.

## Installation

### From the Marketplace

1. Ensure Claude Code has read access to the repo (public repos work automatically; for private repos, set up a GitHub token with repo access)
2. Add the plugin from the marketplace:

   ```
   /plugin add marketplace lawriec/lost-media-search-plugin
   ```

3. Set the required environment variables (see [Setting API Keys](#setting-api-keys) below)
4. Install the plugin:

   ```
   /plugin install
   ```

### Direct from GitHub

```
/plugin install lost-media-search@github:lawriec/lost-media-search-plugin
```

## What it does

This plugin turns Claude into a lost media researcher. It can:

- Track down media you remember but can't find
- Search archives for deleted or vanished content
- Identify unknown media from vague memories
- Research availability of obscure content
- Find old commercials, bumpers, and broadcasts
- Analyze audio/video files to determine origin and era

## MCP Servers

The plugin configures 9 MCP servers for research tools:

| Server | Package | Purpose | API Key Required |
|--------|---------|---------|-----------------|
| **searxng** | `github:lawriec/mcp-searxng` | **Primary search tool.** Multi-engine web search via self-hosted SearXNG — queries Google, Bing, Brave, Yahoo, DuckDuckGo, and 250+ engines simultaneously. Full operator pass-through, category-based search (videos, files/torrents, science, music, social media), language filtering, and engine attribution. | No API key — requires Docker (see [SearXNG Setup](#searxng-setup)) |
| tavily | `tavily-mcp@latest` | Targeted web search with date filtering, content extraction, site crawling | Yes — `TAVILY_API_KEY` |
| gemini | `github:lawriec/mcp-gemini-media` | AI analysis of video and audio files | Yes — `GEMINI_API_KEY` |
| yt-dl | `@kevinwatt/yt-dlp-mcp@latest` | YouTube search, metadata, downloads | No (but cookies strongly recommended — see below) |
| internet-archive | `github:lawriec/mcp-internet-archive` | Internet Archive search and downloads | No |
| video-reader | `github:lawriec/mcp-video-reader` | Video analysis, thumbnails, ffmpeg operations | No |
| common-crawl | `github:lawriec/mcp-common-crawl` | Search and extract content from Common Crawl web archives | No |
| google-reverse-image | `github:lawriec/mcp-google-reverse-image` | Reverse image search via Google Cloud Vision Web Detection — finds pages containing an image, exact/partial/visually-similar matches, best-guess label, and detected web entities. Accepts local file paths or public URLs. | Yes — `GOOGLE_VISION_API_KEY` |

### SearXNG Setup

SearXNG is the plugin's primary search tool. It requires a local Docker instance — without
it, searches fall back to the less capable `WebSearch` tool.

**1. Install Docker** if you don't have it: <https://docs.docker.com/get-docker/>

**2. Start SearXNG** using the pre-configured Docker Compose setup in the
[mcp-searxng](https://github.com/lawriec/mcp-searxng) repo:

```bash
git clone https://github.com/lawriec/mcp-searxng.git
cd mcp-searxng/docker
docker compose up -d
```

**3. Verify** it's running:

```bash
curl "http://localhost:8080/search?q=test&format=json" | head -c 200
```

**4. Note the URL** — you'll be asked for it when you install the plugin (step below).
   The default is `http://localhost:8080`.

SearXNG runs as a lightweight Docker container. Start it before launching Claude Code and
leave it running — it uses minimal resources when idle.

**Optional: VPN protection** — SearXNG queries upstream engines (Google, Bing, etc.) directly
from your IP. During intensive research sessions this can lead to rate-limiting or blocking.
The mcp-searxng Docker setup includes an optional OpenVPN sidecar that routes all search
traffic through a VPN tunnel:

1. Place `.ovpn` files from your VPN provider (NordVPN, ExpressVPN, Surfshark, ProtonVPN,
   Mullvad, etc.) into a folder
2. If your provider requires auth, add a `default.auth` file (username line 1, password line 2)
3. Set environment variables and start with the VPN override:

```bash
# Linux / macOS — add to shell profile
export OPENVPN_CONFIG_DIR="$HOME/vpn-profiles"
export OPENVPN_PROFILE="us-east"  # .ovpn filename without extension

# Windows PowerShell
$env:OPENVPN_CONFIG_DIR = "$HOME\vpn-profiles"
$env:OPENVPN_PROFILE = "us-east"
```

```bash
cd mcp-searxng/docker
docker compose -f docker-compose.yml -f docker-compose.vpn.yml up -d
```

The VPN container automatically rotates to a random profile every 30 minutes (configurable
via `ROTATE_INTERVAL_MINS`). Set to `0` to stay on one profile.

**Without VPN, everything works normally** — just use `docker compose up -d` as shown above.

See the [mcp-searxng VPN Setup](https://github.com/lawriec/mcp-searxng#vpn-setup-optional)
for verification steps, troubleshooting, and advanced multi-exit configuration.

See the [mcp-searxng README](https://github.com/lawriec/mcp-searxng#readme) for engine
customization and troubleshooting.

### Configuring the Plugin

When you install or enable the plugin, Claude Code prompts you for each configuration
value declared in `plugin.json`'s `userConfig` field. You don't need to touch shell
profiles or `settings.json` — just paste each value when asked. Sensitive values (API
keys, OAuth tokens) are stored in your system keychain; non-sensitive values go to
`settings.json` under `pluginConfigs`.

**Every prompt accepts a blank value.** Leave anything you don't have empty and that
specific MCP server's tools will be unavailable, but the rest of the plugin keeps
working. You can reconfigure later by re-enabling the plugin or editing the relevant
storage location.

| Prompt | Required? | Where to get it |
|--------|-----------|-----------------|
| `tavily_api_key` | Recommended | <https://tavily.com> |
| `gemini_api_key` | Recommended | <https://aistudio.google.com/apikey> |
| `google_vision_api_key` | Optional | <https://console.cloud.google.com/apis/credentials> (enable the Cloud Vision API first) |
| `searxng_url` | Recommended | Your local SearXNG instance, usually `http://localhost:8080` (see [SearXNG Setup](#searxng-setup) above) |
| `ytdlp_cookies_from_browser` | **Strongly recommended** | Browser name: `chrome`, `firefox`, `edge`, `safari`, `opera`, `brave`, or `chromium`. yt-dlp reads cookies directly from that browser's cookie store. |
| `ytdlp_cookies_file` | Alternative to above | Absolute path to a Netscape-format `cookies.txt`. Takes priority over the browser option if both are set. |
| `reddit_client_id` / `_secret` / `_refresh_token` | Optional | <https://www.reddit.com/prefs/apps> — only needed for higher Reddit API rate limits; leave blank to use anonymous mode |

**Why YouTube cookies matter:** without them, YouTube aggressively blocks `yt-dlp` —
even basic metadata lookups fail. Setting `ytdlp_cookies_from_browser` to your browser
name is the single biggest reliability win you can make. See the
[yt-dlp-mcp cookies docs](https://github.com/kevinwatt/yt-dlp-mcp/blob/main/docs/cookies.md)
for the full list of supported browsers and file format details.

**Reconfiguring later:** run `/plugin` in Claude Code and re-enable the plugin to be
prompted again, or edit the values directly — non-sensitive ones live in
`~/.claude/settings.json` under `pluginConfigs["lost-media-search"].options`, and
sensitive ones live in the system keychain (or `~/.claude/.credentials.json` on systems
without a keychain).

## Running in Docker

For a sandboxed setup with all permissions pre-granted, see [docker/README.md](docker/README.md).

## Getting Started

1. Install this plugin (see above)
2. Create a folder for your investigations and open Claude Code there:

   ```bash
   mkdir lost-media-investigations && cd lost-media-investigations
   claude
   ```

3. Describe what you're looking for — the agent sets up the directory structure automatically
   and the skill triggers when you describe lost or missing media

## Recommended Companion Plugins

### Superpowers

The [superpowers](https://github.com/anthropics/claude-plugins-official/tree/main/superpowers)
plugin enhances the research workflow with structured planning and problem-solving skills.
It's not required, but pairs well with lost media investigations.

Skills that complement lost media research:

| Skill | How it helps |
|-------|-------------|
| **Brainstorming** | Structures the initial intake when a user's memory is vague — asks clarifying questions one at a time to build up enough detail for classification and search planning |
| **Writing Plans** | Formalizes complex research plans for multi-session investigations with dependency tracking and review gates |
| **Systematic Debugging** | When search strategies stall, treats the failed approach as a problem to diagnose — identifies whether the issue is keywords, language, platform, era, or something else |

Install with:

```
/plugin install superpowers@github:anthropics/claude-plugins-official?path=superpowers
```

The lost media skill detects these automatically when available — no additional configuration
needed.

## Reference Guides

The skill includes detailed reference guides for specific research scenarios:

| Guide | When to use |
|-------|-------------|
| `platform-directory.md` | Routing searches to the right platforms by media type and region |
| `searxng-cheatsheet.md` | SearXNG search operators, engine selection, and ready-to-use search recipes |
| `forum-discovery.md` | Finding niche communities where the media was discussed |
| `foreign-language-search.md` | Searching for non-English media across regional platforms |
| `audio-techniques.md` | Audio fingerprinting, spectral analysis, metadata forensics |
| `video-image-techniques.md` | Codec forensics, source format identification, reverse image search |
| `print-media.md` | Searching for lost books, newspapers, magazines, and printed materials |
| `making-contact.md` | Reaching out to people connected to the media |
| `copyright-and-legal.md` | DMCA, fair use, public domain rules |
| `preservation.md` | Preserving and restoring found media |
| `hoaxes-and-community.md` | Assessing authenticity and rallying community help |
| `forum-post-writing.md` | Writing effective forum posts to share findings |

## Triggers

The skill activates when you mention things like:

- "lost media", "deleted video", "can't find this anywhere"
- "old show I remember", "I saw this as a kid"
- "it used to be on YouTube", "obscure media"
- Any description of media that seems to have disappeared
