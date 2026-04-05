#!/bin/bash
set -e

# --- Cookie handling ---
# YTDLP_COOKIES_FROM_BROWSER doesn't work in containers (no host browser).
unset YTDLP_COOKIES_FROM_BROWSER

# If base64-encoded cookies provided, decode to a file.
if [ -n "$YTDLP_COOKIES_BASE64" ]; then
  echo "$YTDLP_COOKIES_BASE64" | base64 -d > /home/node/.ytdlp-cookies.txt
  export YTDLP_COOKIES_FILE=/home/node/.ytdlp-cookies.txt
  echo "[entrypoint] YouTube cookies decoded to $YTDLP_COOKIES_FILE"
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
  echo "Your credentials and plugins will persist in"
  echo "the lm-claude-config Docker volume for future runs."
  echo "============================================"
  echo ""
  exec claude "$@"
else
  # Normal run — autonomous mode
  exec claude --dangerously-skip-permissions "$@"
fi
