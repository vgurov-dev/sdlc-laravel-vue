#!/usr/bin/env bash
# Cloud Agent `install` phase for this project.
#
# Idempotent, terminating setup that leaves a ready-to-run stack baked into the
# environment build snapshot:
#   1. Install + start Docker (nested-container safe).
#   2. Generate local .env files.
#   3. Build the PHP image and install PHP/JS dependencies.
#   4. Bring the stack up, run migrations, build frontend assets, fix perms.
#
# Safe to re-run: existing env files are kept, composer/npm are no-ops when up to
# date, and migrations only apply what is pending.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$ROOT_DIR"

# Laravel app directory relative to the repo root (project-profile.yaml -> stack.app_dir).
APP_DIR="${APP_DIR:-src}"

log() { printf '\033[32m[install]\033[0m %s\n' "$*"; }

wait_for_app_healthy() {
  local cid
  log "Waiting for the app container to become healthy..."
  for _ in $(seq 1 90); do
    cid="$(docker compose ps -q app 2>/dev/null || true)"
    if [ -n "$cid" ]; then
      local status
      status="$(docker inspect -f '{{.State.Health.Status}}' "$cid" 2>/dev/null || echo starting)"
      if [ "$status" = "healthy" ]; then
        log "app is healthy"
        return 0
      fi
    fi
    sleep 2
  done
  log "ERROR: app container did not become healthy"
  docker compose ps -a || true
  return 1
}

bash "$SCRIPT_DIR/ensure-docker.sh"
bash "$SCRIPT_DIR/prepare-env.sh"

log "Building the PHP application image (<project>-php image)"
docker compose build app

log "Installing PHP dependencies (composer)"
docker compose run --rm composer install --no-interaction --prefer-dist

log "Starting the Compose stack"
docker compose up -d
wait_for_app_healthy

if grep -qE '^APP_KEY=$' "${APP_DIR}/.env"; then
  log "Generating Laravel APP_KEY"
  docker compose exec -T app php artisan key:generate
fi

log "Installing and building frontend assets (node service)"
docker compose exec -T node npm ci
docker compose exec -T node npm run build

log "Running database migrations"
docker compose exec -T app php artisan migrate --force

log "Fixing storage/bootstrap-cache permissions for the php-fpm worker (www-data)"
docker compose exec -T app sh -c 'chown -R www-data:www-data storage bootstrap/cache && chmod -R ug+rwX storage bootstrap/cache'

log "Clearing caches"
docker compose exec -T app php artisan optimize:clear

log "Install complete. Stack status:"
docker compose ps -a
