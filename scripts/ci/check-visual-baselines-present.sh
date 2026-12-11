#!/usr/bin/env bash
# Fail if visual regression baselines (Playwright toHaveScreenshot PNGs) are missing.
# Usage: check-visual-baselines-present.sh [SNAP_DIR]
#   default SNAP_DIR = src/tests/ui-probes/ui-probes.spec.ts-snapshots
#   (template: templates/laravel-app/tests/ui-probes, run with UI_PROBES_SCREENSHOTS=1).
set -euo pipefail

SNAP_DIR="${1:-${VISUAL_SNAP_DIR:-src/tests/ui-probes/ui-probes.spec.ts-snapshots}}"

if [[ ! -d "$SNAP_DIR" ]]; then
  echo "ERROR: missing $SNAP_DIR — run in the Playwright image: UI_PROBES_SCREENSHOTS=1 npx playwright test --update-snapshots"
  exit 1
fi

count=$(find "$SNAP_DIR" -name '*.png' | wc -l)
if [[ "$count" -lt 1 ]]; then
  echo "ERROR: no PNG baselines in $SNAP_DIR"
  exit 1
fi

echo "visual-baselines: OK ($count snapshots)"
