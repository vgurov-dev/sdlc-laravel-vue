#!/usr/bin/env bash
# Playwright MCP server for Cursor agents (.cursor/mcp.json -> http://localhost:8931/mcp).
#
# Usage:
#   scripts/dev/playwright-mcp.sh            # headless Chromium, port 8931, localhost only
#   PLAYWRIGHT_MCP_PORT=8932 scripts/dev/playwright-mcp.sh
#
# Security: binds to 127.0.0.1 only; point the browser at the local/dev stack (APP_URL), never prod.
# The version is pinned so the agent and CI see the same tool surface.
set -euo pipefail

PORT="${PLAYWRIGHT_MCP_PORT:-8931}"
VERSION="${PLAYWRIGHT_MCP_VERSION:-0.0.87}"
OUT_DIR="${PLAYWRIGHT_MCP_OUTPUT_DIR:-.cursor/tmp/playwright-mcp}"

mkdir -p "$OUT_DIR"
exec npx -y "@playwright/mcp@${VERSION}" \
  --port "$PORT" \
  --host 127.0.0.1 \
  --headless \
  --isolated \
  --output-dir "$OUT_DIR"
