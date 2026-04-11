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

The first run is interactive — you'll authenticate with Claude, install the plugin,
and answer its configuration prompts.

```bash
docker run -it \
  --name lm-agent \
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

3. When prompted, enter your API keys (Tavily, Gemini, Google Vision) and any optional
   values (SearXNG URL, yt-dlp cookies, Reddit OAuth). Leave blank anything you don't
   have — the corresponding MCP server's tools will be unavailable but the rest of the
   plugin keeps working. See the [top-level README](../README.md#configuring-the-plugin)
   for the full prompt list.
4. Exit (`/exit` or Ctrl+C)

Your credentials, plugin configuration, and plugins are all saved in the
`lm-claude-config` volume. Sensitive values (API keys) are persisted in
`~/.claude/.credentials.json` inside the volume, since the container has no system
keychain.

## Subsequent Runs

After first-run setup, the agent launches autonomously with `--dangerously-skip-permissions`:

```bash
docker run -it --rm \
  -v lm-claude-config:/home/node/.claude \
  -v lm-investigations:/home/node/investigations \
  -v lm-npm-cache:/home/node/.npm \
  lost-media-agent
```

No env-var flags are needed — the plugin reads its keys from the persisted `.claude` volume.

## YouTube Cookies (Recommended)

`ytdlp_cookies_from_browser` doesn't work inside a container (no host browser), so you
need to use the cookies-file path instead. Without cookies, YouTube aggressively blocks
`yt-dlp` requests.

1. Export cookies from your browser in Netscape format on the host (use a browser
   extension like "Get cookies.txt LOCALLY")
2. Pass the file to the container via `-e YTDLP_COOKIES_BASE64` — the entrypoint decodes
   it to `/home/node/.ytdlp-cookies.txt` and exports `YTDLP_COOKIES_FILE` pointing at it:

   ```bash
   docker run -it --rm \
     -e YTDLP_COOKIES_BASE64="$(base64 < cookies.txt)" \
     -v lm-claude-config:/home/node/.claude \
     -v lm-investigations:/home/node/investigations \
     -v lm-npm-cache:/home/node/.npm \
     lost-media-agent
   ```

3. At the plugin's first-run prompt, enter `/home/node/.ytdlp-cookies.txt` as the
   `ytdlp_cookies_file` value. After that it's stored in the `lm-claude-config` volume
   and you don't need to answer the prompt again on subsequent runs (but you still need
   to pass `YTDLP_COOKIES_BASE64` each run if the cookies change).

## Volumes

| Volume | Container Path | Purpose |
|--------|---------------|---------|
| `lm-claude-config` | `/home/node/.claude` | OAuth credentials, plugins, settings |
| `lm-investigations` | `/home/node/investigations` | Research data, search logs, knowledge graph |
| `lm-npm-cache` | `/home/node/.npm` | npm package cache (MCP servers) |

All data persists across container restarts. No host filesystem is mounted.

## Notes

- The container has full internet access for research
- MCP servers (SearXNG, Tavily, Internet Archive, Common Crawl, etc.) start on demand via Claude Code's plugin system
- First container start may be slow as npm downloads the MCP server packages; subsequent starts use the cached packages

## Resetting

```bash
# Remove all volumes (credentials, investigations, npm cache)
docker volume rm lm-claude-config lm-investigations lm-npm-cache

# Remove the image
docker rmi lost-media-agent
```
