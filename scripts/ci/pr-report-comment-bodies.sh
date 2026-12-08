#!/usr/bin/env bash
# shellcheck shell=bash
#
# pr-report-comment-bodies.sh — Генерирует markdown-тела секций для PR-комментариев.
#
# Description:
#   Читает events.log (via parse-auditor-matrix.py), git diff base..head,
#   composer/npm audit, и пишет .tmp-pr-report/section-*.md. Workflow
#   затем постит их как отдельные PR-комментарии (метка-маркером каждый).
#   Запускается из .github/workflows/pr-report-comments.yml.
#
# Usage:
#   bash scripts/ci/pr-report-comment-bodies.sh
#
# Environment:
#   BASE_SHA       — обязат. — git SHA базового ref
#   HEAD_SHA       — обязат. — git SHA head ref
#   OUTPUT_DIR     — default: .tmp-pr-report (relative; без '..')
#   FEATURE_SLUG   — optional — имя фичи; иначе выводится из ветки
#   WORKSPACE_ROOT — optional — путь к репо
#   APP_DIR        — default: src — каталог Laravel/Vue приложения (для секций про tests/)
#
# Requires:
#   python3, git
#
# Docs:
#   docs/templates/release-planner/plan-pr-dev-closure.md
#
# Notes:
#   Зависит от scripts/ci/parse-auditor-matrix.py. OUTPUT_DIR валидируется
#   на относительность и отсутствие '..' (R12 — защита от path traversal).
#
set -euo pipefail

APP_DIR="${APP_DIR:-src}"
if [[ "$APP_DIR" == /* || "$APP_DIR" == *..* ]]; then
  echo "APP_DIR must be a relative path without '..'; got: '$APP_DIR'" >&2
  exit 1
fi
BASE_SHA="${BASE_SHA:?}"
HEAD_SHA="${HEAD_SHA:?}"
# R12: OUT must be a relative path; reject absolute paths and any path
# containing '..' to prevent escape from the workspace on malicious input.
OUT="${OUTPUT_DIR:-.tmp-pr-report}"
if [[ "$OUT" == /* ]]; then
  echo "OUTPUT_DIR must be a relative path; got: '$OUT'" >&2
  exit 1
fi
if [[ "$OUT" == *..* ]]; then
  echo "OUTPUT_DIR must not contain '..' segments; got: '$OUT'" >&2
  exit 1
fi
mkdir -p "$OUT"

CHANGED_ALL="${OUT}/changed-all.txt"
git diff --name-only "${BASE_SHA}" "${HEAD_SHA}" > "${CHANGED_ALL}" || true

# --- §1 auditors (from docs/epic/<epic>/pipeline/events.log via parse-auditor-matrix.py) ---
ROOT="${WORKSPACE_ROOT:-$(cd "$(dirname "$0")/../.." && pwd)}"
SLUG="${FEATURE_SLUG:-}"
if [[ -z "${SLUG}" ]]; then
  SLUG=$(git diff --name-only "${BASE_SHA}" "${HEAD_SHA}" 2>/dev/null | grep -oE '^docs/epic/[^/]+' | head -1 | cut -d/ -f3 || true)
fi
# R12: reject FEATURE_SLUG values that contain anything except a safe feature
# name charset. PR branch names like 'feature/../../etc/passwd' would otherwise
# build a path outside docs/epic/.
if [[ -n "$SLUG" ]] && ! [[ "$SLUG" =~ ^[A-Za-z0-9._-]+$ ]]; then
  echo "FEATURE_SLUG rejected (unsafe characters): '$SLUG'" >&2
  SLUG=""
fi
if [[ -n "${SLUG}" ]] && [[ -f "${ROOT}/scripts/ci/parse-auditor-matrix.py" ]]; then
  python3 "${ROOT}/scripts/ci/parse-auditor-matrix.py" "${ROOT}/docs/epic/${SLUG}/pipeline/events.log" > "${OUT}/section-auditors.md"
elif [[ -f "${ROOT}/scripts/ci/parse-auditor-matrix.py" ]]; then
  python3 "${ROOT}/scripts/ci/parse-auditor-matrix.py" --missing-slug > "${OUT}/section-auditors.md"
else
  echo "parse-auditor-matrix.py not found" >&2
  exit 1
fi

# --- §2 PHP / Vue ---
{
  echo '## Изменённые файлы PHP / Vue'
  echo
  echo 'Сравнение: `base` … `head` этого PR.'
  echo
  if matches=$(grep -E '\.(php|vue)$' "${CHANGED_ALL}" 2>/dev/null); then
    echo "$matches" | sed 's/^/- `/' | sed 's/$/`/'
  else
    echo '_Нет изменений в `*.php` / `*.vue` в этом диффе._'
  fi
} > "${OUT}/section-php-vue.md"

# --- §3 tests: files ---
{
  echo '## Тесты: изменённые файлы'
  echo
  echo "Изменённые пути под \`${APP_DIR}/tests/\` (если есть):"
  echo
  if matches=$(grep "^${APP_DIR}/tests/" "${CHANGED_ALL}" 2>/dev/null); then
    echo "$matches" | sed 's/^/- `/' | sed 's/$/`/'
    echo
    echo 'Локально (Docker): `docker compose exec app php artisan test --compact` или по файлу.'
  else
    echo "_Нет изменений в \`${APP_DIR}/tests/\`._"
  fi
} > "${OUT}/section-tests-files.md"

# --- §4 security: audits + file list (composer-audit.txt / npm-audit.txt from workflow) ---
{
  echo '## Security: зависимости и изменённые PHP / Vue'
  echo
  echo "### composer audit (\`${APP_DIR}/\`)"
  echo
  if [[ -f "${OUT}/composer-audit.txt" ]]; then
    echo '```'
    head -n 120 "${OUT}/composer-audit.txt"
    echo '```'
  else
    echo '_composer audit не выполнялся._'
  fi
  echo
  echo "### npm audit (\`${APP_DIR}/\`)"
  echo
  if [[ -f "${OUT}/npm-audit.txt" ]]; then
    echo '```'
    head -n 120 "${OUT}/npm-audit.txt"
    echo '```'
  else
    echo '_npm audit не выполнялся._'
  fi
  echo
  echo '### Изменённые `*.php` / `*.vue` (для ручного security-фокуса)'
  echo
  if matches=$(grep -E '\.(php|vue)$' "${CHANGED_ALL}" 2>/dev/null); then
    echo "$matches" | sed 's/^/- `/' | sed 's/$/`/'
  else
    echo '_—_'
  fi
  echo
  echo '_См. `docs/templates/release-planner/plan-pr-dev-closure.md` §3._'
} > "${OUT}/section-security.md"

# --- §5 pre-existing paths ---
{
  echo '## Регрессия: уже существовавшие в base пути'
  echo
  echo 'Файлы, которые **уже существовали** в base и **изменены** в PR (риск регрессии):'
  echo
  found=0
  while IFS= read -r f; do
    [[ -z "${f}" ]] && continue
    if git cat-file -e "${BASE_SHA}:${f}" 2>/dev/null; then
      echo "- \`${f}\`"
      found=1
    fi
  done < "${CHANGED_ALL}"
  if [[ "${found}" -eq 0 ]]; then
    echo '_Нет таких путей или дифф только из новых файлов._'
  fi
} > "${OUT}/section-preexisting.md"

# --- §6 tests diff (truncated) ---
{
  echo "## Diff по \`${APP_DIR}/tests/\` (усечённо)"
  echo
  echo "Усечённый \`git diff\` по \`${APP_DIR}/tests/\` (первые ~350 строк):"
  echo
  echo '```diff'
  (git diff --unified=2 "${BASE_SHA}" "${HEAD_SHA}" -- "${APP_DIR}/tests/" 2>/dev/null || true) | head -n 350
  echo '```'
} > "${OUT}/section-tests-diff.md"
