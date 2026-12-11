#!/usr/bin/env bash
# Cloud Agent `start` phase for this project — runs on every boot.
#
# dockerd is not a service that survives a reboot, and the Postgres data dir
# (./docker/postgres) is gitignored, so each boot may start from an empty DB.
# This script (re)starts Docker, brings the stack up, and reconciles runtime
# state (deps, migrations, permissions). It is idempotent and self-healing.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$ROOT_DIR"

# Laravel app directory relative to the repo root (project-profile.yaml -> stack.app_dir).
APP_DIR="${APP_DIR:-src}"

log() { printf '\033[35m[start]\033[0m %s\n' "$*"; }

wait_for_app_healthy() {
  local cid status
  log "Waiting for the app container to become healthy..."
  for _ in $(seq 1 90); do
    cid="$(docker compose ps -q app 2>/dev/null || true)"
    if [ -n "$cid" ]; then
      status="$(docker inspect -f '{{.State.Health.Status}}' "$cid" 2>/dev/null || echo starting)"
      [ "$status" = "healthy" ] && { log "app is healthy"; return 0; }
    fi
    sleep 2
  done
  log "ERROR: app container did not become healthy"
  docker compose ps -a || true
  return 1
}

bash "$SCRIPT_DIR/ensure-docker.sh"
bash "$SCRIPT_DIR/prepare-env.sh"

# Self-heal dependencies that are gitignored and may be missing on a fresh
# checkout (normally persisted by the build snapshot).
if [ ! -f "${APP_DIR}/vendor/autoload.php" ]; then
  log "vendor/ missing — running composer install"
  docker compose run --rm composer install --no-interaction --prefer-dist
fi

log "Bringing the Compose stack up"
docker compose up -d
wait_for_app_healthy

if grep -qE '^APP_KEY=$' "${APP_DIR}/.env"; then
  log "Generating Laravel APP_KEY"
  docker compose exec -T app php artisan key:generate
fi

if [ ! -f "${APP_DIR}/public/build/manifest.json" ]; then
  log "Frontend build missing — installing and building assets"
  docker compose exec -T node npm ci
  docker compose exec -T node npm run build
fi

log "Applying database migrations"
docker compose exec -T app php artisan migrate --force

log "Ensuring storage/bootstrap-cache are writable by php-fpm (www-data)"
docker compose exec -T app sh -c 'chown -R www-data:www-data storage bootstrap/cache && chmod -R ug+rwX storage bootstrap/cache'

docker compose exec -T app php artisan optimize:clear
log "Stack is up:"
docker compose ps
