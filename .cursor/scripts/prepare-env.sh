#!/usr/bin/env bash
# Create the local .env files the project stack needs, if they are absent.
# TEMPLATE: adjust the root .env keys below to what your docker-compose.yml interpolates.
#
#   ./.env       -> read by docker compose for variable substitution AND injected
#                   into the `app`/`queue-worker` containers via `env_file`.
#   ./<app_dir>/.env   -> Laravel application environment.
#
# Both files are gitignored (they hold local credentials), so they must be
# generated on a fresh checkout. Existing files are kept, but required compose
# keys (REDIS_PASSWORD) are backfilled when missing so `docker compose` cannot
# fail interpolation on a stale partial .env.
set -euo pipefail

log() { printf '\033[36m[prepare-env]\033[0m %s\n' "$*"; }

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

# Laravel app directory relative to the repo root (project-profile.yaml -> stack.app_dir).
APP_DIR="${APP_DIR:-src}"

# Compose requires this (docker-compose.yml: ${REDIS_PASSWORD:?…}). Local/Cloud
# Agent default matches <app_dir>/.env.example. VPS deploy generates a real secret via
# scripts/deploy/lib/common.sh ensure_redis_password — do not use this helper there.
LOCAL_REDIS_PASSWORD="change_me"

read_env_var() {
  local key="$1" file="$2"
  [ -f "$file" ] || return 1
  grep -E "^${key}=" "$file" | tail -n1 | cut -d= -f2-
}

ensure_env_kv() {
  local file="$1" key="$2" value="$3"
  [ -f "$file" ] || return 0
  local current
  current="$(read_env_var "$key" "$file" || true)"
  if [ -n "${current:-}" ]; then
    return 0
  fi
  if grep -qE "^${key}=" "$file"; then
    sed -i "s|^${key}=.*|${key}=${value}|" "$file"
    log "filled empty ${key} in ${file}"
  else
    printf '%s=%s\n' "$key" "$value" >> "$file"
    log "appended ${key} to ${file}"
  fi
}

if [ ! -f .env ]; then
  log "Creating root .env (compose substitution + app container env)"
  cat > .env <<'EOF'
# TEMPLATE: keep only the variables your docker-compose.yml interpolates.
# Local development placeholders only - never put real secrets here.
SYSTEM_TIMEZONE=UTC
DB_DATABASE=laravel
DB_USERNAME=laravel
DB_PASSWORD=secret
NGINX_PORT=8080:80
VITE_PORT=127.0.0.1:5173:5173
NPM_REGISTRY=https://registry.npmjs.org
VITE_CHOKIDAR_USEPOLLING=false
REDIS_PASSWORD=change_me
EOF
else
  log "root .env already exists — leaving existing keys untouched"
fi

if [ ! -f "${APP_DIR}/.env" ]; then
  log "Creating ${APP_DIR}/.env from ${APP_DIR}/.env.example"
  cp "${APP_DIR}/.env.example" "${APP_DIR}/.env"
  # The default (non-ssr) compose profile does not start the inertia-ssr
  # container, so keep SSR off locally and render Inertia client-side.
  sed -i 's/^INERTIA_SSR_ENABLED=true/INERTIA_SSR_ENABLED=false/' "${APP_DIR}/.env"
else
  log "${APP_DIR}/.env already exists — leaving existing keys untouched"
fi

# Prefer Laravel's value so Redis and the app stay aligned; otherwise keep the
# compose value; otherwise use the local placeholder.
redis_password="$(read_env_var REDIS_PASSWORD "${APP_DIR}/.env" || true)"
if [ -z "${redis_password:-}" ]; then
  redis_password="$(read_env_var REDIS_PASSWORD .env || true)"
fi
if [ -z "${redis_password:-}" ]; then
  redis_password="$LOCAL_REDIS_PASSWORD"
fi
ensure_env_kv .env REDIS_PASSWORD "$redis_password"
ensure_env_kv "${APP_DIR}/.env" REDIS_PASSWORD "$redis_password"

if ! grep -qE '^REDIS_PASSWORD=.+' .env; then
  log "ERROR: REDIS_PASSWORD still missing in .env (compose interpolates it)"
  exit 1
fi
