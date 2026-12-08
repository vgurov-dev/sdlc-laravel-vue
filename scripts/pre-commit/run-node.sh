#!/usr/bin/env bash
# Run an npm script in the node container when the stack is up, else from <APP_DIR>/ on the host.
# Config: APP_DIR (default: src), NODE_SERVICE (default: node), CONTAINER_APP_PATH (default: /var/www/laravel).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
APP_DIR="${APP_DIR:-src}"
NODE_SERVICE="${NODE_SERVICE:-node}"
CONTAINER_APP_PATH="${CONTAINER_APP_PATH:-/var/www/laravel}"

if docker compose ps --status running --services 2>/dev/null | grep -qx "$NODE_SERVICE"; then
  docker compose exec -T "$NODE_SERVICE" bash -lc "cd ${CONTAINER_APP_PATH} && $*"
else
  cd "$APP_DIR" && "$@"
fi
