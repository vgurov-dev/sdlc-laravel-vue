#!/usr/bin/env bash
# Self-test for the ui-probes Playwright template against fixture pages.
# Needs Node 18+. Uses UI_PROBES_NODE_DIR (dir with node_modules/@playwright/test) or installs into a temp dir.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

cp "$root/templates/laravel-app/tests/ui-probes/probes.ts" "$work/"
cp "$root/scripts/ci/ui-probes-fixtures/"*.html "$root/scripts/ci/ui-probes-fixtures/selftest.spec.ts" "$work/"

if [[ -n "${UI_PROBES_NODE_DIR:-}" ]]; then
  ln -s "$UI_PROBES_NODE_DIR/node_modules" "$work/node_modules"
else
  (cd "$work" && npm init -y >/dev/null && npm i -D @playwright/test@1 >/dev/null && npx playwright install chromium >/dev/null)
fi

port="${UI_PROBES_PORT:-4789}"
cat > "$work/playwright.config.ts" <<CFG
import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: '.',
  testMatch: /selftest\.spec\.ts$/,
  reporter: 'list',
  use: { baseURL: 'http://127.0.0.1:${port}' },
  webServer: { command: 'python3 -m http.server ${port} --bind 127.0.0.1', url: 'http://127.0.0.1:${port}/good.html', reuseExistingServer: false },
});
CFG

cd "$work"
npx playwright test
echo "ui-probes selftest: OK"
