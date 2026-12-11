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
  # UI_PROBES_PW_VERSION must match the Playwright Docker image in CI (browsers are preinstalled there).
  (cd "$work" && npm init -y >/dev/null && npm i -D "@playwright/test@${UI_PROBES_PW_VERSION:-1}" >/dev/null && npx playwright install chromium >/dev/null)
fi

port="${UI_PROBES_PORT:-4789}"
cat > "$work/playwright.config.ts" <<CFG
import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: '.',
  testMatch: /selftest\.spec\.ts$/,
  reporter: 'list',
  use: { baseURL: 'http://127.0.0.1:${port}' },
  webServer: { command: 'node static-server.cjs ${port}', url: 'http://127.0.0.1:${port}/good.html', reuseExistingServer: false },
});
CFG

# Dependency-free static server (the Playwright image has Node but not necessarily Python).
cat > "$work/static-server.cjs" <<'JS'
const http = require('http'); const fs = require('fs'); const path = require('path');
const port = Number(process.argv[2]);
http.createServer((req, res) => {
  const name = path.basename(decodeURIComponent((req.url || '/').split('?')[0])) || 'good.html';
  const file = path.join(__dirname, name);
  if (!name.endsWith('.html') || !fs.existsSync(file)) { res.writeHead(404); res.end('not found'); return; }
  res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); fs.createReadStream(file).pipe(res);
}).listen(port, '127.0.0.1');
JS

cd "$work"
npx playwright test
echo "ui-probes selftest: OK"
