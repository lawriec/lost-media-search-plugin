# Lost Media Search Plugin

A [Claude Code plugin](https://docs.anthropic.com/en/docs/claude-code/plugins) for tracking down lost, obscure, and forgotten media — TV shows, films, music, video games, commercials, broadcasts, and other vanished content.

Built on the methodology from *The Lost Media and Research Handbook* by Ziggy Cashmere, adapted for use with Claude Code's digital tools.

## Installation

### From the Marketplace

1. Ensure Claude Code has read access to the repo (public repos work automatically; for private repos, set up a GitHub token with repo access)
2. Add the marketplace:

   ```
   /plugin marketplace add lawriec/lost-media-search-plugin
   ```

3. Install the plugin:

   ```
   /plugin install lost-media-search@lost-media-search-plugin
   ```

4. **Configure credentials.** The plugin needs API keys and paths to wire up its MCP servers — see [Configuring the Plugin](#configuring-the-plugin) below. You can either set shell environment variables *before* launching `claude`, or walk through the `/plugin` configure UI after install. Until you do one of these, the optional-MCP servers will fail to connect and the skill will fall back to Claude Code's built-in search.

### Direct from GitHub

```
/plugin install lost-media-search@github:lawriec/lost-media-search-plugin
```

Same post-install step applies — see [Configuring the Plugin](#configuring-the-plugin).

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

Each MCP server needs credentials or config before it can connect. The plugin declares
its configurable values in `plugin.json`'s `userConfig` block, and `.mcp.json` references
them as plain `${KEY}` substitutions — meaning **you can set them either way**:

- **Path A — `/plugin` configure UI** (recommended for most users). Values are stored in
  `settings.json` (non-sensitive) or your system keychain (sensitive), and exported to
  each MCP server's subprocess as environment variables.
- **Path B — shell environment variables.** Export them in your shell profile before
  launching `claude`. Claude Code picks them up automatically at startup.

You only need **one** of these paths for any given key. You do not need to fill in values
you're not using — each key in `.mcp.json` has a sensible default (empty string for API
keys, `http://localhost:8080` for `SEARXNG_URL`), so leaving a key blank disables that
specific MCP server's features but keeps the rest of the plugin working.

> If a value is set in both places, the `/plugin` config takes precedence. For
> predictability, pick one path per key and stick to it.

> **`SEARXNG_URL` note**: this key defaults to `http://localhost:8080` — the address of
> the Docker setup in [SearXNG Setup](#searxng-setup). If you run SearXNG on that port,
> you do not need to set it anywhere. Set it (via either path) only if your instance
> lives somewhere else.

**Config keys:**

| Key | Required? | Where to get it |
|-----|-----------|-----------------|
| `TAVILY_API_KEY` | Recommended | <https://tavily.com> |
| `GEMINI_API_KEY` | Recommended | <https://aistudio.google.com/apikey> |
| `GOOGLE_VISION_API_KEY` | Optional | <https://console.cloud.google.com/apis/credentials> (enable the Cloud Vision API first) |
| `SEARXNG_URL` | Recommended | Your local SearXNG instance, usually `http://localhost:8080` (see [SearXNG Setup](#searxng-setup) above) |
| `YTDLP_COOKIES_FROM_BROWSER` | **Strongly recommended** | Browser name: `chrome`, `firefox`, `edge`, `safari`, `opera`, `brave`, or `chromium`. yt-dlp reads cookies directly from that browser's cookie store. |
| `YTDLP_COOKIES_FILE` | Alternative to above | Absolute path to a Netscape-format `cookies.txt`. Takes priority over the browser option if both are set. |
| `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` / `REDDIT_REFRESH_TOKEN` | Optional | <https://www.reddit.com/prefs/apps> — only needed for higher Reddit API rate limits; leave blank to use anonymous mode |

**Why YouTube cookies matter:** without them, YouTube aggressively blocks `yt-dlp` —
even basic metadata lookups fail. Setting `YTDLP_COOKIES_FROM_BROWSER` to your browser
name is the single biggest reliability win you can make. See the
[yt-dlp-mcp cookies docs](https://github.com/kevinwatt/yt-dlp-mcp/blob/main/docs/cookies.md)
for the full list of supported browsers and file format details.

#### Setting values via the `/plugin` UI (Path A)

1. Run `/plugin` in Claude Code
2. Go to the **Installed** tab
3. Find **lost-media-search** and open its configure action
4. Walk through the prompts — paste a value for each key you want to set, leave the rest
   blank

Non-sensitive values (`SEARXNG_URL`, `YTDLP_COOKIES_FROM_BROWSER`, `YTDLP_COOKIES_FILE`,
`REDDIT_CLIENT_ID`) are stored in plain text in `~/.claude/settings.json` under
`pluginConfigs["lost-media-search@lost-media-search-plugin"].options`. Sensitive values
(API keys, OAuth secrets/refresh tokens) go to your OS keychain (Windows Credential
Manager / macOS Keychain / libsecret on Linux), or `~/.claude/.credentials.json` where no
keychain is available.

#### Setting values via shell environment variables (Path B)

Export the keys from your shell profile before launching `claude`:

```bash
# Linux / macOS — add to ~/.bashrc, ~/.zshrc, etc.
export TAVILY_API_KEY="tvly-..."
export GEMINI_API_KEY="..."
export GOOGLE_VISION_API_KEY="..."
export SEARXNG_URL="http://localhost:8080"
export YTDLP_COOKIES_FROM_BROWSER="chrome"
```

```powershell
# Windows PowerShell — add to $PROFILE
$env:TAVILY_API_KEY = "tvly-..."
$env:GEMINI_API_KEY = "..."
$env:GOOGLE_VISION_API_KEY = "..."
$env:SEARXNG_URL = "http://localhost:8080"
$env:YTDLP_COOKIES_FROM_BROWSER = "chrome"
```

Then start `claude` in that shell. `.mcp.json` references `${TAVILY_API_KEY}` etc.
directly, so Claude Code expands them from the process environment at startup.

#### Updating or changing a value

Four options, in rough order of convenience:

1. **`/plugin` configure UI (Path A)** — run `/plugin`, open **Installed** → **lost-media-search**, and re-enter the value you want to change. New values overwrite old ones in-place.
2. **Reinstall the plugin.** `/plugin uninstall lost-media-search` followed by `/plugin install lost-media-search@lost-media-search-plugin` walks you through configuration from scratch.
3. **Shell env var override (Path B).** For one-off or session-scoped changes, `export KEY=value` in the shell before launching `claude`. Note: if you've already set the same key via Path A, the `/plugin` config value wins — you'll need to clear it from the UI first, or pick a different key.
4. **Manual settings edit (advanced).** Non-sensitive values can be edited directly in `~/.claude/settings.json` under `pluginConfigs["lost-media-search@lost-media-search-plugin"].options`. Sensitive values live in the OS keychain and need platform-specific tooling (Credential Manager on Windows, `security` on macOS, `secret-tool` on Linux). After editing, run `/reload-plugins` in Claude Code.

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
