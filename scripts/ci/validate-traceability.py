#!/usr/bin/env python3
"""Validate epic traceability matrix.

Checks P0 coverage, delta/ref rules, and tag shapes.

Usage:
  python3 scripts/ci/validate-traceability.py --matrix docs/epic/<epic>/traceability/traceability-matrix.yaml
  python3 scripts/ci/validate-traceability.py --self-test

Exit 0 on pass, 1 on violations.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore

VALID_TIERS = frozenset({"P0", "P1", "P2"})
VALID_DELTA = frozenset({"none", "clarify", "scope", "approved", "waiver", "blocker"})
DELTA_NO_REF = frozenset({"none", "waiver"})
VALID_LAYERS = frozenset({
    "unit",
    "integration",
    "feature",  # deprecated alias of integration (PHPUnit src/tests/Feature/)
    "smoke",
    "e2e-regression",
    "bootstrap",
    "nfr",  # NFR benchmarks / security checks
})
VALID_UC_TYPES = frozenset({"UI-SCREEN", "HTTP-API", "BATCH-JOB"})

TAG_EPIC = re.compile(r"^[a-z][a-z0-9-]*$")
TAG_REF = re.compile(r"^(Q-\d{3}|GAP-[A-Z]+-\d{3})$")


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_matrix(path: Path) -> dict[str, Any]:
    if yaml is None:
        raise RuntimeError("PyYAML required: pip install pyyaml")

    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("matrix root must be a mapping")

    return data


def validate_tags(tags: dict[str, Any], ctx: str, errors: list[str]) -> None:
    if not isinstance(tags, dict):
        errors.append(f"{ctx}: tags must be a mapping")
        return

    tier = tags.get("tier")
    if tier not in VALID_TIERS:
        errors.append(f"{ctx}: invalid or missing tier {tier!r}")

    delta = tags.get("delta")
    if delta not in VALID_DELTA:
        errors.append(f"{ctx}: invalid or missing delta {delta!r}")

    ref = tags.get("ref")
    if delta not in DELTA_NO_REF and not ref:
        errors.append(f"{ctx}: delta={delta} requires ref (Q-xxx or GAP-xxx)")
    if ref and not TAG_REF.match(str(ref)):
        errors.append(f"{ctx}: invalid ref format {ref!r}")

    epic = tags.get("epic")
    if epic and not TAG_EPIC.match(str(epic)):
        errors.append(f"{ctx}: invalid epic tag {epic!r}")


def validate_entry(entry: dict[str, Any], idx: int, errors: list[str]) -> None:
    ctx = f"entries[{idx}]"
    tier = entry.get("tier")
    if tier not in VALID_TIERS:
        errors.append(f"{ctx}: invalid tier {tier!r}")
        return

    waiver = entry.get("waiver")
    tests = entry.get("tests") or []
    if not isinstance(tests, list):
        errors.append(f"{ctx}: tests must be a list")
        tests = []

    meta = entry.get("uc_meta") or {}
    if meta.get("type") and meta["type"] not in VALID_UC_TYPES:
        errors.append(f"{ctx}: invalid uc_meta.type {meta['type']!r}")

    if tier == "P0" and not tests and not waiver:
        fr = entry.get("fr", "?")
        uc = entry.get("uc", "?")
        errors.append(f"{ctx}: P0 FR={fr} UC={uc} has no tests and no waiver")

    for t_idx, test in enumerate(tests):
        if not isinstance(test, dict):
            errors.append(f"{ctx}.tests[{t_idx}]: must be a mapping")
            continue
        test_ctx = f"{ctx}.tests[{t_idx}]"
        layer = test.get("layer")
        if layer and layer not in VALID_LAYERS:
            errors.append(f"{test_ctx}: invalid layer {layer!r}")
        tags = test.get("tags") or {}
        validate_tags(tags, test_ctx, errors)


def validate_matrix(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    if data.get("version") != 1:
        errors.append("version must be 1")

    epic = data.get("epic")
    if not epic or not TAG_EPIC.match(str(epic)):
        errors.append(f"invalid epic field: {epic!r}")

    entries = data.get("entries")
    if not isinstance(entries, list):
        errors.append("entries must be a list")
        return errors

    for idx, entry in enumerate(entries):
        if not isinstance(entry, dict):
            errors.append(f"entries[{idx}]: must be a mapping")
            continue
        validate_entry(entry, idx, errors)

    return errors


def self_test() -> list[str]:
    """Built-in valid/invalid fixtures."""
    errors: list[str] = []

    valid = {
        "version": 1,
        "epic": "demo-feature",
        "entries": [
            {
                "fr": "FR-4.8",
                "uc": "UC-CAT-003",
                "uc_meta": {"screen": "filters", "type": "UI-SCREEN"},
                "tier": "P0",
                "tests": [
                    {
                        "id": "SM-01",
                        "layer": "smoke",
                        "tags": {
                            "epic": "demo-feature",
                            "tier": "P0",
                            "uc": "UC-CAT-003",
                            "delta": "none",
                        },
                    }
                ],
                "waiver": None,
            },
            {
                "fr": "FR-4.15",
                "tier": "P0",
                "waiver": "NFR-only; see nfr-matrix.md",
            },
        ],
    }

    if validate_matrix(valid):
        errors.append("self-test: valid fixture should pass")

    invalid_p0_gap = {
        "version": 1,
        "epic": "demo-feature",
        "entries": [
            {
                "fr": "FR-4.9",
                "uc": "UC-CAT-004",
                "tier": "P0",
                "tests": [],
                "waiver": None,
            }
        ],
    }

    if not validate_matrix(invalid_p0_gap):
        errors.append("self-test: P0 gap fixture should fail")

    invalid_delta = {
        "version": 1,
        "epic": "demo-feature",
        "entries": [
            {
                "fr": "FR-4.8",
                "tier": "P1",
                "tests": [
                    {
                        "id": "SM-02",
                        "tags": {
                            "epic": "demo-feature",
                            "tier": "P1",
                            "delta": "scope",
                        },
                    }
                ],
            }
        ],
    }

    if not validate_matrix(invalid_delta):
        errors.append("self-test: delta without ref should fail")

    return errors


def matrices_from_diff(base_ref: str, root: Path) -> list[Path]:
    import subprocess

    r = subprocess.run(
        ["git", "diff", "--name-only", f"{base_ref}...HEAD"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    matrices: list[Path] = []
    for line in r.stdout.splitlines():
        line = line.strip()
        if line.endswith("/traceability/traceability-matrix.yaml"):
            p = root / line
            if p.is_file():
                matrices.append(p)
    return matrices


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate traceability matrix")
    parser.add_argument("--matrix", type=Path, help="Path to traceability-matrix.yaml")
    parser.add_argument("--self-test", action="store_true", help="Run built-in fixtures")
    parser.add_argument(
        "--from-diff",
        metavar="BASE_REF",
        help="Validate traceability-matrix.yaml files changed vs BASE...HEAD",
    )
    args = parser.parse_args()

    if args.self_test:
        errors = self_test()
        if errors:
            for e in errors:
                print(f"ERROR: {e}", file=sys.stderr)
            return 1
        print("validate-traceability: self-test OK")
        return 0

    matrices: list[Path] = []
    if args.matrix:
        p = args.matrix if args.matrix.is_absolute() else repo_root() / args.matrix
        matrices.append(p)
    if args.from_diff:
        matrices.extend(matrices_from_diff(args.from_diff, repo_root()))

    if not matrices:
        if args.from_diff and not args.matrix:
            print("validate-traceability: no traceability matrix in diff — skip")
            return 0
        parser.error("provide --matrix, --from-diff, or --self-test")

    all_errors: list[str] = []
    for path in matrices:
        if not path.is_file():
            all_errors.append(f"matrix not found: {path}")
            continue
        try:
            data = load_matrix(path)
        except Exception as exc:
            all_errors.append(f"{path}: {exc}")
            continue
        for e in validate_matrix(data):
            all_errors.append(f"{path}: {e}")

    if all_errors:
        for e in all_errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    names = ", ".join(str(p.relative_to(repo_root())) for p in matrices)
    print(f"validate-traceability: OK ({names})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
