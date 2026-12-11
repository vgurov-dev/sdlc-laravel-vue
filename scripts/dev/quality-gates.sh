#!/usr/bin/env bash
# shellcheck shell=bash
#
# quality-gates.sh — локальный one-shot: Docker (app/node), зависимости, pre-commit install, linters.
#
# Usage (из корня репозитория):
#   bash scripts/dev/quality-gates.sh           # setup + pre-commit run --all-files
#   bash scripts/dev/quality-gates.sh --setup   # только подготовка (без прогона)
#   bash scripts/dev/quality-gates.sh --run     # только прогон (если setup уже был)
#
# Requires:
#   Docker + docker compose, Python 3 + pip (для pre-commit)
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$REPO_ROOT"

MODE="all"
for arg in "$@"; do
  case "$arg" in
    --setup | --setup-only)
      MODE="setup"
      ;;
    --run | --run-only)
      MODE="run"
      ;;
    -h | --help)
      sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    *)
      echo "Неизвестный аргумент: $arg (см. --help)" >&2
      exit 1
      ;;
  esac
done

log() {
  printf '==> %s\n' "$*"
}

die() {
  printf 'error: %s\n' "$*" >&2
  exit 1
}

if [[ ! -f docker-compose.yml ]]; then
  die "Запустите из корня репозитория (рядом с docker-compose.yml)."
fi

ensure_pre_commit() {
  if command -v pre-commit >/dev/null 2>&1; then
    return 0
  fi

  if [[ -x "${HOME}/.local/bin/pre-commit" ]]; then
    export PATH="${HOME}/.local/bin:${PATH}"
    return 0
  fi

  log "pre-commit не найден — установка через pip (user)…"
  if ! command -v python3 >/dev/null 2>&1; then
    die "Нужен python3 и pip: pip install pre-commit"
  fi

  python3 -m pip install --user pre-commit
  export PATH="${HOME}/.local/bin:${PATH}"

  if ! command -v pre-commit >/dev/null 2>&1; then
    die "pre-commit не в PATH. Добавьте: export PATH=\"\${HOME}/.local/bin:\${PATH}\""
  fi
}

ensure_compose_services() {
  log "Docker Compose: app + node…"
  docker compose up -d app node

  for i in {1..30}; do
    if docker compose ps --status running --services 2>/dev/null | grep -qx app \
      && docker compose ps --status running --services 2>/dev/null | grep -qx node; then
      return 0
    fi
    sleep 2
  done

  die "Сервисы app/node не поднялись. Проверьте: docker compose ps"
}

ensure_php_deps() {
  if docker compose exec -T app test -f vendor/bin/pint; then
    log "PHP: vendor уже есть"
    return 0
  fi

  log "PHP: composer install в app…"
  docker compose exec -T app composer install --no-interaction --prefer-dist --optimize-autoloader
}

ensure_node_deps() {
  if docker compose exec -T node test -d node_modules/eslint; then
    log "Node: node_modules уже есть"
    return 0
  fi

  log "Node: npm ci…"
  docker compose exec -T node npm ci
}

run_setup() {
  ensure_pre_commit
  ensure_compose_services
  ensure_php_deps
  ensure_node_deps

  log "pre-commit install (git hooks)…"
  pre-commit install --install-hooks

  log "Setup готов."
  echo ""
  echo "Дальше при каждом commit хуки запустятся автоматически."
  echo "Вручную: pre-commit run   или   bash scripts/dev/quality-gates.sh --run"
}

run_checks() {
  ensure_pre_commit
  log "pre-commit run --all-files…"
  pre-commit run --all-files
  log "Все проверки прошли."
}

case "$MODE" in
  setup)
    run_setup
    ;;
  run)
    ensure_pre_commit
    run_checks
    ;;
  all)
    run_setup
    echo ""
    run_checks
    ;;
esac
