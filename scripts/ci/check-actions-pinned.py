#!/usr/bin/env python3
"""Fail when a third-party GitHub Action (or docker:// image) is not pinned to an immutable ref.

Scans `uses:` in .github/workflows, .github/actions, templates/ and *.md/*.yml under docs/.
Allowed: local `./path`, `owner/repo[/path]@<40-hex sha>`, `docker://image@sha256:<64-hex>`.
A trailing `# vX.Y.Z` comment is expected (warning only) so humans can read the version.

Usage:
  python3 scripts/ci/check-actions-pinned.py          # scan repository
  python3 scripts/ci/check-actions-pinned.py --self-test
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

USES_RE = re.compile(r"^\s*(?:-\s*)?uses:\s*['\"]?([^\s'\"#]+)['\"]?\s*(#.*)?$")
SHA_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[^@\s]+)?@[0-9a-f]{40}$")
DOCKER_RE = re.compile(r"^docker://\S+@sha256:[0-9a-f]{64}$")
SCAN_DIRS = (".github", "templates", "docs")
SCAN_SUFFIXES = {".yml", ".yaml", ".md"}


def check_line(line: str) -> tuple[str | None, str | None]:
    """Return (error, warning) for one line."""
    m = USES_RE.match(line)
    if not m:
        return None, None
    ref, comment = m.group(1), m.group(2)
    if ref.startswith("./") or ref.startswith("${{"):
        return None, None
    if ref.startswith("docker://"):
        return (None, None) if DOCKER_RE.match(ref) else (f"docker image not pinned by digest: {ref}", None)
    if not SHA_RE.match(ref):
        return f"not pinned to a full commit SHA: {ref}", None
    if not comment or not re.search(r"v?\d+(\.\d+)*", comment):
        return None, f"pinned without version comment: {ref}"
    return None, None


def scan(root: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    for d in SCAN_DIRS:
        base = root / d
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file() or p.suffix not in SCAN_SUFFIXES:
                continue
            for n, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                err, warn = check_line(line)
                rel = p.relative_to(root)
                if err:
                    errors.append(f"{rel}:{n}: {err}")
                if warn:
                    warnings.append(f"{rel}:{n}: {warn}")
    return errors, warnings


def self_test() -> int:
    sha = "a" * 40
    cases = [
        (f"      - uses: actions/checkout@{sha} # v4.4.0", False, False),
        ("        uses: actions/checkout@v4", True, False),
        (f"        uses: actions/checkout@{sha}", False, True),
        ("        uses: ./.github/workflows/x.yml", False, False),
        ("        uses: docker://alpine:3", True, False),
        (f"        uses: docker://alpine@sha256:{'b' * 64}", False, False),
        (f"        uses: owner/repo/sub/dir@{sha} # v1", False, False),
        ("        run: echo uses: nothing", False, False),
    ]
    bad = 0
    for line, want_err, want_warn in cases:
        err, warn = check_line(line)
        if bool(err) != want_err or bool(warn) != want_warn:
            print(f"SELF-TEST FAIL: {line!r} -> {err!r}/{warn!r}", file=sys.stderr)
            bad += 1
    print("check-actions-pinned self-test:", "FAIL" if bad else "OK")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    root = Path(__file__).resolve().parents[2]
    errors, warnings = scan(root)
    for w in warnings:
        print(f"::warning::{w}")
    if errors:
        print("check-actions-pinned: FAIL", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print("check-actions-pinned: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
