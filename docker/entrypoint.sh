#!/bin/bash
set -e

# --- Cookie handling ---
# The lost-media-search plugin reads yt-dlp cookie configuration from its userConfig
# (stored in ~/.claude inside the container's persisted volume), not from process
# environment. All we need to do here is materialize the cookie file on disk at a
# known path; the user enters that same path at the plugin's first-run prompt.
COOKIES_PATH=/home/node/.ytdlp-cookies.txt
if [ -n "$YTDLP_COOKIES_BASE64" ]; then
  echo "$YTDLP_COOKIES_BASE64" | base64 -d > "$COOKIES_PATH"
  echo "[entrypoint] YouTube cookies decoded to $COOKIES_PATH"
  echo "[entrypoint] Enter this path as 'ytdlp_cookies_file' at the plugin's first-run prompt."
fi

# --- First-run detection ---
if [ ! -f "$HOME/.claude/.credentials.json" ]; then
  echo "============================================"
  echo "  First-run setup required"
  echo "============================================"
  echo ""
  echo "Claude Code will prompt you to authenticate."
  echo "It will print a URL — open it in your host"
  echo "browser, sign in, and paste the code back."
  echo ""
  echo "After authenticating, install the plugins:"
  echo ""
  echo "  /plugin install lost-media-search@github:lawriec/lost-media-search-plugin"
  echo "  /plugin install superpowers"
  echo ""
  echo "The lost-media-search plugin will prompt you for"
  echo "API keys (Tavily, Gemini, Google Vision, etc.)."
  echo "Leave anything you don't have blank."
  echo ""
  echo "Your credentials, plugin configuration, and"
  echo "plugins will persist in the lm-claude-config"
  echo "Docker volume for future runs."
  echo "============================================"
  echo ""
  exec claude "$@"
else
  # Normal run — autonomous mode
  exec claude --dangerously-skip-permissions "$@"
fi
