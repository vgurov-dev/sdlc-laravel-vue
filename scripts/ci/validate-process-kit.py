#!/usr/bin/env python3
"""Validate process kit Layer 1 completeness (Phase E acceptance for the project).

Checks that all paths listed in docs/process/process-kit-manifest.md Layer 1
exist in the repository. Optional: run CI validator self-tests.

Exit 0 when kit is complete. Exit 1 on missing paths.

Usage:
  python3 scripts/ci/validate-process-kit.py
  python3 scripts/ci/validate-process-kit.py --run-self-tests
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

# Layer 1 — Core (must exist). Keep in sync with process-kit-manifest.md.
LAYER1_PATHS: tuple[str, ...] = (
    "docs/process/config.yaml",
    "docs/process/pipeline.md",
    "docs/process/rules.md",
    "docs/process/glossary.md",
    "docs/process/context-map.md",
    "docs/process/process-reusability.md",
    "docs/process/process-kit-manifest.md",
    "docs/process/project-profile-schema.md",
    "docs/process/infrastructure-triad.md",
    "docs/process/templates/audit-notes.md",
    "docs/process/templates/handoff.md",
    "docs/process/templates/report.md",
    ".cursor/skills/auditor-fail-closed/SKILL.md",
    ".cursor/skills/triad-agent-governance/SKILL.md",
    ".cursor/skills/planner-scope-guardrails/SKILL.md",
    ".cursor/skills/git-branch-handoff-preflight/SKILL.md",
    ".cursor/skills/qa-bootstrap-gate/SKILL.md",
    ".cursor/skills/skill-factory/SKILL.md",
    "scripts/ci/validate-pipeline-auditors.py",
    "scripts/ci/test_validate_pipeline_auditors.py",
    "scripts/ci/project-profile-lint.py",
    "scripts/ci/test_project_profile_lint.py",
    "scripts/ci/validate-process-kit.py",
    "scripts/ci/test_validate_process_kit.py",
    "docs/epic/README.md",
    "docs/epic/INDEX.md",
)

SELF_TESTS: tuple[str, ...] = (
    "scripts/ci/test_validate_pipeline_auditors.py",
    "scripts/ci/test_project_profile_lint.py",
)


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def validate_layer1(root: Path) -> list[str]:
    errors: list[str] = []
    for rel in LAYER1_PATHS:
        path = root / rel
        if not path.is_file():
            errors.append(f"missing Layer 1 path: `{rel}`")
    # The instance profile is "project-profile.yaml" in a real project and
    # "project-profile.example.yaml" in the kit repository itself.
    if not (root / "project-profile.yaml").is_file() and not (root / "project-profile.example.yaml").is_file():
        errors.append("missing Layer 1 path: `project-profile.yaml` (or `project-profile.example.yaml` in the kit repo)")
    agents_dir = root / ".cursor/agents"
    if not agents_dir.is_dir():
        errors.append("missing Layer 1 path: `.cursor/agents/` (directory)")
    elif not list(agents_dir.glob("*.md")):
        errors.append("`.cursor/agents/` has no agent definitions")
    return errors


def run_self_tests(root: Path) -> list[str]:
    errors: list[str] = []
    for script in SELF_TESTS:
        r = subprocess.run(
            [sys.executable, str(root / script)],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        if r.returncode != 0:
            errors.append(f"self-test failed: `{script}` (exit {r.returncode})")
            if r.stderr.strip():
                errors.append(r.stderr.strip().splitlines()[-1])
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--run-self-tests",
        action="store_true",
        help="Also run pipeline-auditors and project-profile-lint unit tests",
    )
    args = parser.parse_args()
    root = repo_root()

    errors = validate_layer1(root)
    if args.run_self_tests:
        errors.extend(run_self_tests(root))

    if errors:
        print("validate-process-kit: FAIL", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"validate-process-kit: OK ({len(LAYER1_PATHS)} Layer 1 paths + agents/)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
