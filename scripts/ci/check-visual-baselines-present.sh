#!/usr/bin/env bash
# Fail if visual regression baselines are missing (for required visual CI promotion).
set -euo pipefail

SNAP_DIR="tests/visual/baseline.spec.ts-snapshots"

if [[ ! -d "$SNAP_DIR" ]]; then
  echo "ERROR: missing $SNAP_DIR — run: cd tests/visual && npm run test:update (stack up)"
  exit 1
fi

count=$(find "$SNAP_DIR" -name '*.png' | wc -l)
if [[ "$count" -lt 1 ]]; then
  echo "ERROR: no PNG baselines in $SNAP_DIR"
  exit 1
fi

echo "visual-baselines: OK ($count snapshots)"
