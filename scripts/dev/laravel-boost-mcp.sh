#!/usr/bin/env bash
# shellcheck shell=bash
#
# laravel-boost-mcp.sh — Стартер Boost MCP сервера, изолированно от cwd.
#
# Description:
#   cd в репо-рут, затем 'docker compose exec -T app php artisan boost:mcp'.
#   Запускается MCP-клиентом (Cursor) — см. .cursor/mcp.json.
#
# Usage:
#   ./scripts/dev/laravel-boost-mcp.sh                # обычно не вызывается вручную
#
# Requires:
#   docker compose стек поднят, laravel/boost установлен в src/
#
# Docs:
#   https://laravel.com/docs/boost (Laravel Boost MCP)
#
# Notes:
#   Не вызывается вручную. После правки пути в .cursor/mcp.json нужно
#   перезапустить Cursor, чтобы MCP-сессия пересоздалась.
#
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$REPO_ROOT"
exec docker compose exec -T app php artisan boost:mcp
