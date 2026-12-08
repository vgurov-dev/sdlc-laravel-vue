#!/usr/bin/env bash
set -euo pipefail
"$(dirname "$0")/run-php.sh" vendor/bin/pint --dirty
