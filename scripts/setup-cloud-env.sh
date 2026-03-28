#!/bin/bash
# Setup script for Claude Code cloud environments (scheduled tasks).
# Configure this as the setup script in your cloud environment settings.
#
# Installs Chromium for Selenium-based forum scraping scripts.

set -e

apt-get update -qq
apt-get install -y -qq chromium-browser || apt-get install -y -qq chromium
