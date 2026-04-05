# Lost Media Search Agent — Docker

Run the lost media search agent in a sandboxed container with `--dangerously-skip-permissions`.

## Prerequisites

- Docker
- API keys: [Tavily](https://tavily.com) and [Google AI Studio](https://aistudio.google.com) (for Gemini)
- A Claude Max (or Pro/Team/Enterprise) subscription

## Build

```bash
docker build -t lost-media-agent docker/
```

## First Run (One-Time Setup)

The first run is interactive — you'll authenticate with Claude and install the plugins.

```bash
docker run -it \
  --name lm-agent \
  --shm-size=1g \
  -e TAVILY_API_KEY=your-tavily-key \
  -e GEMINI_API_KEY=your-gemini-key \
  -v lm-claude-config:/home/node/.claude \
  -v lm-investigations:/home/node/investigations \
  -v lm-npm-cache:/home/node/.npm \
  lost-media-agent
```

Follow the on-screen instructions:

1. Claude Code prints an OAuth URL — open it in your browser, sign in, paste the code back
2. Install the plugins:

   ```
   /plugin install lost-media-search@github:lawriec/lost-media-search-plugin
   /plugin install superpowers
   ```

3. Exit (`/exit` or Ctrl+C)

Your credentials and plugins are now saved in the `lm-claude-config` volume.

## Subsequent Runs

After first-run setup, the agent launches autonomously with `--dangerously-skip-permissions`:

```bash
docker run -it --rm \
  --shm-size=1g \
  -e TAVILY_API_KEY=your-tavily-key \
  -e GEMINI_API_KEY=your-gemini-key \
  -v lm-claude-config:/home/node/.claude \
  -v lm-investigations:/home/node/investigations \
  -v lm-npm-cache:/home/node/.npm \
  lost-media-agent
```

## YouTube Cookies (Recommended)

Without cookies, YouTube aggressively blocks requests. To add cookie authentication:

1. Export cookies from your browser in Netscape format (use a browser extension like "Get cookies.txt LOCALLY")
2. Pass them base64-encoded:

```bash
docker run -it --rm \
  --shm-size=1g \
  -e TAVILY_API_KEY=your-tavily-key \
  -e GEMINI_API_KEY=your-gemini-key \
  -e YTDLP_COOKIES_BASE64="$(base64 < cookies.txt)" \
  -v lm-claude-config:/home/node/.claude \
  -v lm-investigations:/home/node/investigations \
  -v lm-npm-cache:/home/node/.npm \
  lost-media-agent
```

## Volumes

| Volume | Container Path | Purpose |
|--------|---------------|---------|
| `lm-claude-config` | `/home/node/.claude` | OAuth credentials, plugins, settings |
| `lm-investigations` | `/home/node/investigations` | Research data, search logs, knowledge graph |
| `lm-npm-cache` | `/home/node/.npm` | npm package cache (MCP servers) |

All data persists across container restarts. No host filesystem is mounted.

## Notes

- `--shm-size=1g` is required — Chromium crashes with Docker's default 64MB shared memory
- The container has full internet access for research
- MCP servers (Tavily, Selenium, Puppeteer, etc.) start on demand via Claude Code's plugin system
- First container start may be slow as npm downloads the 10 MCP server packages; subsequent starts use the cached packages

## Resetting

```bash
# Remove all volumes (credentials, investigations, npm cache)
docker volume rm lm-claude-config lm-investigations lm-npm-cache

# Remove the image
docker rmi lost-media-agent
```
