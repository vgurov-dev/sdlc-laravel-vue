#!/usr/bin/env bash
set -euo pipefail
"$(dirname "$0")/run-node.sh" npm run lint
