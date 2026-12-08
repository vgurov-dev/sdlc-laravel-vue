#!/usr/bin/env bash
# shellcheck shell=bash
#
# lint-shell-scripts.sh — bash -n (+ shellcheck when available) for repository shell scripts.
#
# Usage (repo root):
#   bash scripts/ci/lint-shell-scripts.sh
#
# Environment:
#   SHELL_LINT_DIRS  — space-separated directories to scan
#                      (default: "scripts .cursor/scripts"; missing directories are skipped)
#   SHELLCHECK_SEVERITY — shellcheck -S level (default: error)
#
# The previous (project) version only scanned scripts/deploy, scripts/release, scripts/secrets and
# scripts/server; this generic version scans every *.sh under the configured directories.
#
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

DIRS="${SHELL_LINT_DIRS:-scripts .cursor/scripts}"
SEVERITY="${SHELLCHECK_SEVERITY:-error}"

existing=()
for d in $DIRS; do
  [[ -d "$d" ]] && existing+=("$d")
done

SCRIPTS=()
if [[ "${#existing[@]}" -gt 0 ]]; then
  mapfile -t SCRIPTS < <(find "${existing[@]}" -type f -name '*.sh' | sort)
fi

if [[ "${#SCRIPTS[@]}" -eq 0 ]]; then
  echo "lint-shell-scripts: no shell scripts found in: ${DIRS}"
  exit 0
fi

echo "lint-shell-scripts: bash -n (${#SCRIPTS[@]} files)"
for script in "${SCRIPTS[@]}"; do
  bash -n "$script"
done

if command -v shellcheck >/dev/null 2>&1; then
  echo "lint-shell-scripts: shellcheck (-S ${SEVERITY})"
  shellcheck -S "$SEVERITY" "${SCRIPTS[@]}"
else
  echo "lint-shell-scripts: shellcheck not installed - bash -n only (install shellcheck for the full gate)"
fi

echo "lint-shell-scripts: OK"
