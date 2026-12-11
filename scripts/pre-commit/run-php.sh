#!/usr/bin/env bash
# Run a command in the Laravel app container when the stack is up, else from <APP_DIR>/ on the host.
# Config: APP_DIR (default: src), APP_SERVICE (default: app), CONTAINER_APP_PATH (default: /var/www/laravel).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
APP_DIR="${APP_DIR:-src}"
APP_SERVICE="${APP_SERVICE:-app}"
CONTAINER_APP_PATH="${CONTAINER_APP_PATH:-/var/www/laravel}"

if docker compose ps --status running --services 2>/dev/null | grep -qx "$APP_SERVICE"; then
  docker compose exec -T "$APP_SERVICE" bash -lc "cd ${CONTAINER_APP_PATH} && $*"
else
  cd "$APP_DIR" && "$@"
fi
