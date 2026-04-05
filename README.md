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

The plugin configures 10 MCP servers for research tools:

| Server | Package | Purpose | API Key Required |
|--------|---------|---------|-----------------|
| tavily | `tavily-mcp@latest` | Web search, content extraction, site crawling | Yes — `TAVILY_API_KEY` |
| gemini | `github:lawriec/mcp-gemini-media` | AI analysis of video and audio files | Yes — `GEMINI_API_KEY` |
| yt-dl | `@kevinwatt/yt-dlp-mcp@latest` | YouTube search, metadata, downloads | No (but cookies strongly recommended — see below) |
| internet-archive | `github:lawriec/mcp-internet-archive` | Internet Archive search and downloads | No |
| video-reader | `github:lawriec/mcp-video-reader` | Video analysis, thumbnails, ffmpeg operations | No |
| selenium | `@angiejones/mcp-selenium@latest` | Browser automation for JS-rendered/blocked sites | No |
| fetch | `mcp-server-fetch` (uvx) | Simple URL fetching | No |
| wayback-machine | `mcp-wayback-machine` | Wayback Machine lookups and saves | No |
| memory-graph | `@modelcontextprotocol/server-memory` | Knowledge graph for connecting findings across investigations | No |
| common-crawl | `github:lawriec/mcp-common-crawl` | Search and extract content from Common Crawl web archives | No |

### Setting API Keys

The plugin's `.mcp.json` uses `${VARIABLE}` placeholders that expand from your shell
environment variables at startup. You need to set them **before launching Claude Code**.

**Linux / macOS** — add to your shell profile (`~/.bashrc`, `~/.zshrc`, etc.):

```bash
export TAVILY_API_KEY="your-tavily-api-key"
export GEMINI_API_KEY="your-gemini-api-key"
```

**Windows** — add to your PowerShell profile (`$PROFILE`) or set as System Environment Variables:

```powershell
$env:TAVILY_API_KEY = "your-tavily-api-key"
$env:GEMINI_API_KEY = "your-gemini-api-key"
```

Then restart Claude Code for the changes to take effect.

**Strongly recommended:** Without cookies, YouTube aggressively blocks API requests — even
basic operations like metadata lookups and searches will frequently fail. Two options:

**Option 1 — Read cookies from your browser** (easiest):

```bash
# Linux / macOS
export YTDLP_COOKIES_FROM_BROWSER="chrome"

# Windows PowerShell
$env:YTDLP_COOKIES_FROM_BROWSER = "chrome"
```

Supported values: `chrome`, `firefox`, `edge`, `safari`, `opera`, `brave`, `chromium`.
This tells yt-dlp to read cookies directly from your browser's cookie store.

**Option 2 — Use a cookies file** (Netscape/Mozilla format):

```bash
# Linux / macOS
export YTDLP_COOKIES_FILE="/path/to/cookies.txt"

# Windows PowerShell
$env:YTDLP_COOKIES_FILE = "C:\path\to\cookies.txt"
```

The file must start with `# Netscape HTTP Cookie File`. If both are set,
`YTDLP_COOKIES_FILE` takes priority.

See the [yt-dlp-mcp cookies docs](https://github.com/kevinwatt/yt-dlp-mcp/blob/main/docs/cookies.md)
for details.

**Important:** If a required environment variable is not set, the MCP server config will fail
to parse and that server won't be available. The plugin will still work — you just won't have
access to that server's tools.

Get API keys:

- Tavily: <https://tavily.com>
- Gemini: <https://aistudio.google.com/apikey>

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
| `google-cheatsheet.md` | Search operator syntax and recipes for Google, Bing, Yandex, DuckDuckGo |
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
