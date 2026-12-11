#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
APP_DIR="${APP_DIR:-src}"
BIN="$ROOT/$APP_DIR/vendor/bin/phpstan"

if [[ ! -x "$BIN" ]]; then
  echo "error: $BIN not found." >&2
  echo "Install PHP deps (includes Larastan): docker compose run --rm composer install" >&2
  echo "Or: docker compose exec app composer install" >&2
  exit 127
fi

"$(dirname "$0")/run-php.sh" vendor/bin/phpstan analyse --memory-limit=2G --no-progress
