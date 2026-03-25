FROM node:20-bookworm

# System dependencies:
# - chromium + chromium-driver: Puppeteer and Selenium MCP servers
# - ffmpeg: video-reader MCP server + yt-dlp post-processing
# - python3: uvx (fetch MCP server) + uv run (scraper script)
# - git: investigations template + general use
RUN apt-get update && apt-get install -y --no-install-recommends \
    chromium \
    chromium-driver \
    ffmpeg \
    python3 \
    python3-pip \
    python3-venv \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Python tools (system-wide, fine for containers)
# - uv: provides uvx for fetch MCP server and uv run for scraper
# - yt-dlp: binary required by yt-dl MCP server
RUN pip install --break-system-packages uv yt-dlp

# Claude Code CLI
RUN npm install -g @anthropic-ai/claude-code

# Chromium environment for Puppeteer and Selenium MCP servers
ENV PUPPETEER_SKIP_CHROMIUM_DOWNLOAD=true
ENV PUPPETEER_EXECUTABLE_PATH=/usr/bin/chromium
ENV CHROME_BIN=/usr/bin/chromium

# Create volume mount points with correct ownership BEFORE switching user.
# Docker named volumes inherit permissions from the image directory on first mount.
RUN mkdir -p /home/node/.claude /home/node/investigations /home/node/.npm \
    && chown -R node:node /home/node/.claude /home/node/investigations /home/node/.npm

# Switch to non-root user
USER node
WORKDIR /home/node

# Seed the investigations directory with the standard folder structure.
# The lost-media-search skill will populate files as investigations begin.
RUN mkdir -p /home/node/investigations/knowledge-graph \
    && git -C /home/node/investigations init

# Copy entrypoint (sed strips Windows CRLF line endings if present)
COPY --chown=node:node entrypoint.sh /home/node/entrypoint.sh
RUN sed -i 's/\r$//' /home/node/entrypoint.sh && chmod +x /home/node/entrypoint.sh

WORKDIR /home/node/investigations
ENTRYPOINT ["/home/node/entrypoint.sh"]
