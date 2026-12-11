#!/usr/bin/env python3
"""Lint project-profile.yaml against the process kit schema (v0).

Exit 0 when profile is valid. Exit 1 on violations. Exit 2 on missing file or PyYAML.

Usage:
  python3 scripts/ci/project-profile-lint.py
  python3 scripts/ci/project-profile-lint.py --profile /path/to/project-profile.yaml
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

ALLOWED_STACK_BACKEND = frozenset({"laravel", "none"})
ALLOWED_STACK_FRONTEND = frozenset({"vue-inertia", "none"})
ALLOWED_REMOTE_MODEL = frozenset({"single-ip", "per-env", "none"})
ALLOWED_QA_TESTOPS = frozenset({"none", "reportportal"})
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_yaml(path: Path) -> Any:
    if yaml is None:
        print("ERROR: PyYAML required (pip install pyyaml)", file=sys.stderr)
        sys.exit(2)
    if not path.is_file():
        print(f"ERROR: missing {path}", file=sys.stderr)
        sys.exit(2)
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def require_dict(profile: Any, errors: list[str]) -> dict:
    if not isinstance(profile, dict):
        errors.append("profile root must be a mapping")
        return {}
    return profile


def require_str(profile: dict, key: str, errors: list[str]) -> str | None:
    val = profile.get(key)
    if not isinstance(val, str) or not val.strip():
        errors.append(f"missing or empty string: `{key}`")
        return None
    return val.strip()


def require_mapping(profile: dict, key: str, errors: list[str]) -> dict:
    val = profile.get(key)
    if not isinstance(val, dict):
        errors.append(f"missing or invalid mapping: `{key}`")
        return {}
    return val


def require_str_list(profile: dict, key: str, errors: list[str], *, min_items: int = 1) -> list[str]:
    val = profile.get(key)
    if not isinstance(val, list) or not val:
        errors.append(f"missing or empty list: `{key}`")
        return []
    out: list[str] = []
    for i, item in enumerate(val):
        if not isinstance(item, str) or not item.strip():
            errors.append(f"`{key}[{i}]` must be a non-empty string")
            continue
        out.append(item.strip())
    if len(out) < min_items:
        errors.append(f"`{key}` requires at least {min_items} item(s)")
    return out


def validate_identity(profile: dict, errors: list[str]) -> None:
    project = require_str(profile, "project", errors)
    if project and not SLUG_RE.match(project):
        errors.append(f"`project` must be kebab-case slug, got `{project}`")
    require_str(profile, "description", errors)


def validate_stack(stack: dict, errors: list[str]) -> None:
    backend = stack.get("backend")
    if backend not in ALLOWED_STACK_BACKEND:
        errors.append(f"`stack.backend` must be one of {sorted(ALLOWED_STACK_BACKEND)}")
    frontend = stack.get("frontend")
    if frontend not in ALLOWED_STACK_FRONTEND:
        errors.append(f"`stack.frontend` must be one of {sorted(ALLOWED_STACK_FRONTEND)}")
    require_str(stack, "app_dir", errors)
    require_str(stack, "php_version", errors)
    require_str(stack, "node_version", errors)


def validate_compose_section(compose: dict, root: Path, errors: list[str]) -> None:
    compose_file = require_str(compose, "file", errors)
    require_str(compose, "app_service", errors)
    require_str(compose, "app_container", errors)
    require_str(compose, "node_service", errors)
    require_str(compose, "node_container", errors)
    require_str(compose, "http_service", errors)
    require_str(compose, "db_service", errors)
    required_up = require_str_list(compose, "required_up", errors)

    overrides = compose.get("overrides")
    if overrides is not None:
        if not isinstance(overrides, dict):
            errors.append("`compose.overrides` must be a mapping when present")
        else:
            for env, path in overrides.items():
                if not isinstance(env, str) or not isinstance(path, str):
                    errors.append("`compose.overrides` keys and values must be strings")
                    continue
                override_path = root / path
                if not override_path.is_file():
                    errors.append(f"compose override file missing: `{path}`")

    if not compose_file or not required_up:
        return

    compose_path = root / compose_file
    if not compose_path.is_file():
        errors.append(f"compose file missing: `{compose_file}`")
        return

    services = parse_compose_services(compose_path)
    if services is None:
        errors.append(f"failed to parse compose file: `{compose_file}`")
        return

    for svc in required_up:
        if svc not in services:
            errors.append(f"`compose.required_up` service `{svc}` not found in `{compose_file}`")

    for key in ("app_service", "node_service", "http_service", "db_service"):
        svc = compose.get(key)
        if isinstance(svc, str) and svc and svc not in services:
            errors.append(f"`compose.{key}`=`{svc}` not found in `{compose_file}`")

    internal = compose.get("internal_only") or []
    if internal and not isinstance(internal, list):
        errors.append("`compose.internal_only` must be a list when present")


def parse_compose_services(compose_path: Path) -> set[str] | None:
    try:
        data = yaml.safe_load(compose_path.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(data, dict):
        return set()
    services = data.get("services")
    if not isinstance(services, dict):
        return set()
    return set(services.keys())


def parse_workflow_job_ids(workflow_path: Path) -> set[str]:
    try:
        data = yaml.safe_load(workflow_path.read_text(encoding="utf-8"))
    except Exception:
        return set()
    if not isinstance(data, dict):
        return set()
    jobs = data.get("jobs")
    if not isinstance(jobs, dict):
        return set()
    return set(jobs.keys())


def validate_ci_section(ci: dict, root: Path, errors: list[str]) -> None:
    workflows_dir = require_str(ci, "workflows_dir", errors)
    blocking = require_str_list(ci, "blocking_jobs", errors)
    primary = ci.get("primary_workflow", "ci.yml")
    if not isinstance(primary, str) or not primary.strip():
        errors.append("`ci.primary_workflow` must be a non-empty string when present")
        return

    if not workflows_dir:
        return

    workflow_path = root / workflows_dir / primary
    if not workflow_path.is_file():
        errors.append(f"primary CI workflow missing: `{workflows_dir}/{primary}`")
        return

    job_ids = parse_workflow_job_ids(workflow_path)
    for job in blocking:
        if job not in job_ids:
            errors.append(
                f"`ci.blocking_jobs` entry `{job}` not found as job id in `{workflows_dir}/{primary}`",
            )

    advisory = ci.get("advisory_jobs")
    if advisory is not None and not isinstance(advisory, list):
        errors.append("`ci.advisory_jobs` must be a list when present")


def validate_remote_section(remote: dict | None, errors: list[str]) -> None:
    if remote is None:
        return
    if not isinstance(remote, dict):
        errors.append("`remote` must be a mapping when present")
        return
    model = remote.get("model")
    if model not in ALLOWED_REMOTE_MODEL:
        errors.append(f"`remote.model` must be one of {sorted(ALLOWED_REMOTE_MODEL)}")
    if model and model != "none":
        if not isinstance(remote.get("ssh_port"), int):
            errors.append("`remote.ssh_port` must be an integer when remote.model != none")
        require_str(remote, "deploy_user", errors)
        require_str(remote, "app_path", errors)
        profiles = remote.get("profiles")
        if not isinstance(profiles, list) or not profiles:
            errors.append("`remote.profiles` must be a non-empty list when remote is configured")


def validate_qa_section(qa: dict, errors: list[str]) -> None:
    testops = qa.get("testops")
    if testops not in ALLOWED_QA_TESTOPS:
        errors.append(f"`qa.testops` must be one of {sorted(ALLOWED_QA_TESTOPS)}")
    endpoint = require_str(qa, "health_endpoint", errors)
    if endpoint and not endpoint.startswith("/"):
        errors.append("`qa.health_endpoint` must start with `/`")
    require_str(qa, "smoke_dir", errors)


AXE_IMPACTS = ("minor", "moderate", "serious", "critical")
LIGHTHOUSE_SCORES = ("performance", "accessibility", "best_practices", "seo")
LIGHTHOUSE_LIMITS = ("lcp_ms", "cls", "tbt_ms")


def _num(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_qa_thresholds(qa: dict, frontend: Any, errors: list[str]) -> None:
    """qa.thresholds — explicit axe / Lighthouse gates; required when the project has a frontend."""
    thresholds = qa.get("thresholds")
    if thresholds is None:
        if frontend not in (None, "none"):
            errors.append("`qa.thresholds` (axe + lighthouse) is required when `stack.frontend` is not `none`")
        return
    if not isinstance(thresholds, dict):
        errors.append("`qa.thresholds` must be a mapping")
        return
    axe = thresholds.get("axe")
    if not isinstance(axe, dict):
        errors.append("`qa.thresholds.axe` must be a mapping")
    else:
        impacts = axe.get("fail_on_impact")
        if not isinstance(impacts, list) or not impacts or any(i not in AXE_IMPACTS for i in impacts):
            errors.append(f"`qa.thresholds.axe.fail_on_impact` must be a non-empty subset of {list(AXE_IMPACTS)}")
        mv = axe.get("max_violations")
        if not isinstance(mv, int) or isinstance(mv, bool) or mv < 0:
            errors.append("`qa.thresholds.axe.max_violations` must be an integer >= 0")
    lh = thresholds.get("lighthouse")
    if not isinstance(lh, dict):
        errors.append("`qa.thresholds.lighthouse` must be a mapping")
        return
    for key in LIGHTHOUSE_SCORES:
        if key in lh and not (_num(lh[key]) and 0 <= lh[key] <= 1):
            errors.append(f"`qa.thresholds.lighthouse.{key}` must be a score in [0, 1]")
    if "accessibility" not in lh:
        errors.append("`qa.thresholds.lighthouse.accessibility` is required")
    for key in LIGHTHOUSE_LIMITS:
        if key in lh and not (_num(lh[key]) and lh[key] >= 0):
            errors.append(f"`qa.thresholds.lighthouse.{key}` must be a number >= 0")


def validate_profile(profile: Any, root: Path) -> list[str]:
    errors: list[str] = []
    data = require_dict(profile, errors)
    if not data:
        return errors

    validate_identity(data, errors)
    stack = require_mapping(data, "stack", errors)
    validate_stack(stack, errors)
    validate_compose_section(require_mapping(data, "compose", errors), root, errors)
    validate_ci_section(require_mapping(data, "ci", errors), root, errors)
    validate_remote_section(data.get("remote"), errors)
    qa = require_mapping(data, "qa", errors)
    validate_qa_section(qa, errors)
    validate_qa_thresholds(qa, stack.get("frontend"), errors)

    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--profile",
        type=Path,
        default=None,
        help="Path to project-profile.yaml (default: repo root)",
    )
    parser.add_argument("--root", type=Path, default=None, help="Repository root for relative paths")
    args = parser.parse_args()

    root = args.root or repo_root()
    profile_path = args.profile or (root / "project-profile.yaml")
    profile = load_yaml(profile_path)
    errors = validate_profile(profile, root)

    if errors:
        print("project-profile-lint: FAIL", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"project-profile-lint: OK ({profile_path.name})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
