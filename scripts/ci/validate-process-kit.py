#!/usr/bin/env python3
"""Validate process kit Layer 1 completeness (Phase E acceptance for the project).

Checks that all paths listed in docs/process/process-kit-manifest.md Layer 1
exist in the repository. Optional: run CI validator self-tests.

Also checks `.cursor` integrity: skill/agent frontmatter names and that every
`.cursor/skills/<name>` reference resolves.

Exit 0 when kit is complete. Exit 1 on missing paths.

Usage:
  python3 scripts/ci/validate-process-kit.py
  python3 scripts/ci/validate-process-kit.py --run-self-tests
"""

from __future__ import annotations

import argparse
import re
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
    "docs/process/principles.md",
    "docs/process/docflow.md",
    "docs/process/handoff-checklist.md",
    "docs/process/onboarding.md",
    "docs/testops/TESTING_STRATEGY.md",
    "docs/testops/MERGE_AND_ISOLATION.md",
    ".cursor/skills/auditor-fail-closed/SKILL.md",
    ".cursor/skills/triad-agent-governance/SKILL.md",
    ".cursor/skills/planner-scope-guardrails/SKILL.md",
    ".cursor/skills/git-branch-handoff-preflight/SKILL.md",
    ".cursor/skills/qa-bootstrap-gate/SKILL.md",
    ".cursor/skills/skill-factory/SKILL.md",
    ".cursor/skills/epic-recognition/SKILL.md",
    ".cursor/skills/intake-bootstrap/SKILL.md",
    ".cursor/skills/requirements-discovery-pack/SKILL.md",
    ".cursor/skills/architecture-threat-boundaries/SKILL.md",
    ".cursor/skills/architecture-nfr-profile/SKILL.md",
    ".cursor/skills/implementation-contract-safety/SKILL.md",
    ".cursor/skills/change-integration/SKILL.md",
    ".cursor/skills/platform-security-baseline/SKILL.md",
    "scripts/ci/validate-pipeline-auditors.py",
    "scripts/ci/test_validate_pipeline_auditors.py",
    "scripts/ci/project-profile-lint.py",
    "scripts/ci/test_project_profile_lint.py",
    "scripts/ci/validate-process-kit.py",
    "scripts/ci/test_validate_process_kit.py",
    "scripts/ci/validate-audit-reports.py",
    "scripts/ci/test_validate_audit_reports.py",
    "scripts/ci/check-actions-pinned.py",
    "scripts/ci/token-baseline.py",
    "scripts/ci/test_next_wave.py",
    "scripts/ci/test_sdlc_hooks.py",
    ".cursor/scripts/next-wave.py",
    ".cursor/hooks.json",
    ".cursor/hooks/sdlc_hooks.py",
    ".cursor/hooks/config.json",
    ".cursor/sandbox.json",
    ".gitleaks.toml",
    ".github/workflows/reusable-gitleaks.yml",
    "docs/process/hooks-and-guards.md",
    "docs/process/token-baseline.md",
    "docs/process/token-budget.json",
    "docs/epic/README.md",
    "docs/epic/INDEX.md",
    # Stage 1 — UI probes, acceptance, requirements coverage, data spec, model routing
    "scripts/ci/ui-static-lint.py",
    "scripts/ci/test_ui_static_lint.py",
    "scripts/ci/ui-probes-selftest.sh",
    "templates/laravel-app/tests/ui-probes/probes.ts",
    "templates/laravel-app/tests/ui-probes/ui-probes.spec.ts",
    "scripts/ci/validate-requirements-coverage.py",
    "scripts/ci/validate-acceptance.py",
    "scripts/ci/src-inventory.py",
    "scripts/ci/test_requirements_acceptance.py",
    "scripts/ci/validate-data-spec.py",
    "scripts/ci/test_validate_data_spec.py",
    "scripts/ci/check-model-routing.py",
    "scripts/ci/test_check_model_routing.py",
    "docs/process/acceptance.md",
    "docs/process/data-spec.md",
    "docs/process/schemas/data-spec.schema.json",
    "docs/process/model-routing.md",
    "docs/process/model-routing.yaml",
    "docs/templates/data-spec.yaml",
    "docs/templates/arch/README.md",
    ".cursor/skills/acceptance-verification/SKILL.md",
    ".cursor/skills/data-spec-contract/SKILL.md",
    ".cursor/skills/ui-probes/SKILL.md",
    "scripts/ci/check-coverage.py",
    "scripts/ci/check-visual-baselines-present.sh",
    "scripts/ci/ui-probes-selftest.sh",
    "scripts/dev/playwright-mcp.sh",
    "docs/process/roadmap.md",
    ".github/workflows/reusable-infection.yml",
    ".github/workflows/reusable-size-limit.yml",
    ".github/workflows/reusable-phpbench.yml",
    ".github/workflows/nightly-quality.yml",
    "templates/laravel-app/infection.json5",
    "templates/laravel-app/phpbench.json",
    "templates/laravel-app/.size-limit.json",
    "templates/laravel-app/database/seeders/StressFixturesSeeder.php",
    "templates/laravel-app/tests/Concerns/AssertsQueryCount.php",
    "infra/ansible/ansible.cfg",
    "infra/ansible/playbooks/deploy-stand.yml",
    "infra/ansible/playbooks/destroy-stand.yml",
    "infra/ansible/playbooks/rollback-stand.yml",
    "infra/ansible/roles/ephemeral-stand/tasks/main.yml",
    "infra/ansible/roles/github-runner/tasks/main.yml",
    ".github/workflows/infra-ci.yml",
    ".github/workflows/reusable-stand-lifecycle.yml",
    ".github/workflows/stand-ttl-cleanup.yml",
    ".github/workflows/reusable-zap.yml",
    "docs/infra/self-hosted-runner.md",
    "docs/infra/rollback-drill.md",
    "docs/infra/terraform-rf-guide.md",
    "scripts/ops/rollback-drill.sh",
    # Docflow v2 cleanup — 3 гейта, verdicts, module docs, migrations, tiered routing
    "docs/process/audit-gates.md",
    "docs/process/docflow-v2.md",
    "docs/process/schemas/verdicts.schema.json",
    "scripts/ci/validate-verdicts.py",
    "scripts/ci/test_validate_verdicts.py",
    "scripts/ci/generate-module-docs.py",
    "scripts/ci/test_generate_module_docs.py",
    "scripts/ci/check-migrations.py",
    "scripts/ci/test_check_migrations.py",
    "docs/templates/module/spec.yaml",
    "docs/templates/module/data-spec.yaml",
    "docs/templates/module/design.md",
    "docs/templates/module/decisions.md",
    "docs/templates/module/increments/001/brief.md",
    "docs/templates/module/increments/001/delta.yaml",
    "docs/templates/module/increments/001/verdicts.yaml",
    "templates/laravel-app/app/Support/Attributes/Implements.php",
    "templates/laravel-app/app/Support/Attributes/Covers.php",
    "templates/laravel-app/tsconfig.typecheck.json",
    "templates/laravel-app/knip.json",
    "templates/laravel-app/rector.php",
    ".cursor/skills/redis-queues-and-cache/SKILL.md",
    ".cursor/skills/filament-livewire-patterns/SKILL.md",
)

SELF_TESTS: tuple[str, ...] = (
    "scripts/ci/test_validate_pipeline_auditors.py",
    "scripts/ci/test_project_profile_lint.py",
    "scripts/ci/test_validate_audit_reports.py",
    "scripts/ci/test_next_wave.py",
    "scripts/ci/test_sdlc_hooks.py",
    "scripts/ci/test_ui_static_lint.py",
    "scripts/ci/test_requirements_acceptance.py",
    "scripts/ci/test_validate_data_spec.py",
    "scripts/ci/test_check_model_routing.py",
    "scripts/ci/test_validate_traceability.py",
    "scripts/ci/test_check_coverage.py",
    "scripts/ci/test_validate_verdicts.py",
    "scripts/ci/test_generate_module_docs.py",
    "scripts/ci/test_check_migrations.py",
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


_FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)
_SKILL_REF_RE = re.compile(r"\.cursor/skills/([A-Za-z0-9._-]+)")
_REF_SOURCES = (".cursor/agents", ".cursor/rules", ".cursor/skills", "docs/process", "docs/templates")
_REF_FILES = ("AGENTS.example.md", "README.md")


def _frontmatter(text: str) -> dict[str, str]:
    m = _FRONTMATTER_RE.match(text)
    if not m:
        return {}
    out: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def validate_cursor_integrity(root: Path) -> list[str]:
    """Skills/agents frontmatter and `.cursor/skills/<name>` references must resolve."""
    errors: list[str] = []
    skills_dir = root / ".cursor/skills"
    skill_names = {p.name for p in skills_dir.iterdir() if p.is_dir()} if skills_dir.is_dir() else set()
    for name in sorted(skill_names):
        skill_md = skills_dir / name / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"skill `{name}` has no SKILL.md")
            continue
        fm = _frontmatter(skill_md.read_text(encoding="utf-8"))
        if fm.get("name") != name:
            errors.append(f"skill `{name}`: frontmatter name is {fm.get('name')!r}, expected {name!r}")
        if not fm.get("description"):
            errors.append(f"skill `{name}`: missing frontmatter description")
    agents_dir = root / ".cursor/agents"
    if agents_dir.is_dir():
        for agent in sorted(agents_dir.glob("*.md")):
            fm = _frontmatter(agent.read_text(encoding="utf-8"))
            if fm.get("name") != agent.stem:
                errors.append(f"agent `{agent.name}`: frontmatter name is {fm.get('name')!r}, expected {agent.stem!r}")
    files: list[Path] = [root / f for f in _REF_FILES if (root / f).is_file()]
    for src in _REF_SOURCES:
        base = root / src
        if base.is_dir():
            files.extend(p for p in base.rglob("*") if p.is_file() and p.suffix in {".md", ".mdc", ".yaml", ".yml"})
    for f in files:
        for ref in sorted(set(_SKILL_REF_RE.findall(f.read_text(encoding="utf-8", errors="ignore")))):
            ref = ref.rstrip(".")
            if ref not in skill_names and not ref.startswith("<"):
                errors.append(f"{f.relative_to(root)}: references missing skill `.cursor/skills/{ref}`")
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
    errors.extend(validate_cursor_integrity(root))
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
