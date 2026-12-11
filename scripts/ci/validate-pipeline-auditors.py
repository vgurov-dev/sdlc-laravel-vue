#!/usr/bin/env python3
"""Validate pipeline auditor verdicts for epics touched by a PR.

Reads docs/process/config.yaml (lanes, hard_gates, orchestrator_optional_roles,
artifact_gates) and epic pipeline artifacts.

Exit 0 when no epic in scope or all checks pass. Exit 1 on violations.

Usage:
  python3 scripts/ci/validate-pipeline-auditors.py --epic platform-v1
  python3 scripts/ci/validate-pipeline-auditors.py --from-diff origin/dev
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore

VALID_VERDICTS = frozenset({"approved", "rejected", "blocked"})
VERDICT_ALIASES = {
    "pass": "approved",
    "approve": "approved",
    "fail": "rejected",
    "reject": "rejected",
    # Informal auditor tokens used in events.log; keep CI from failing on aliases.
    "approved_out_of_scope": "approved",
    "approved_for_po_review": "approved",
    "n_a": "approved",
    "na": "approved",
}
VALID_STATUSES = frozenset({
    "archived",
    "blocked",
    "draft",
    "awaiting_approval",
    "executing",
    "verification",
    "done",
    "failed",
    "planned",
})
STATUS_ALIASES = {
    "awaiting_po_eye": "awaiting_approval",
    "awaiting_po": "awaiting_approval",
    "ready_po_eye": "awaiting_approval",
    "in_progress": "executing",
    "implementation_complete": "verification",
    "idle": "planned",
    "closed": "archived",
}
# scope_overrides keys that are DoD flags, not auditor stages.
SCOPE_FLAG_KEYS = frozenset({"browser_smoke", "qa_plan", "visual_qa", "browser_smoke_waiver"})
PIPELINE_NOT_STARTED = frozenset({"planned", "draft", "archived"})
# Not product epics — shared specs, archive snapshots, index files (README.md / INDEX.md under docs/epic)
NON_EPIC_SLUGS = frozenset({"archive", "shared"})
STAGE_DONE = re.compile(
    r"^\S+\s+\|\s*stage_done\s*\|\s*([^|]+?)\s*\|\s*(.*)$",
)
STAGE_ENTER = re.compile(
    r"^\S+\s+\|\s*stage_enter\s*\|\s*([^|]+?)\s*(?:\||$)",
)
LANE_ESCALATED = re.compile(r"lane_escalated", re.IGNORECASE)
BOOTSTRAP_SLUG_PREFIX = "platform-bootstrap"
VERDICT = re.compile(r"verdict=(\S+)")
ABSORBED_RE = re.compile(r"(?i)\babsorbed\b")
ARTIFACT_GATES_EFFECTIVE_AT_DEFAULT = "1970-01-01T00:00:00Z"
ARTIFACT_GATES_WAIVER_EVENT_DEFAULT = "artifact_gate_waived"


def is_epic_slug(slug: str) -> bool:
    if "." in slug:
        return False

    return slug not in NON_EPIC_SLUGS


def filter_epic_slugs(slugs: set[str]) -> set[str]:
    return {s for s in slugs if is_epic_slug(s)}


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def normalize_verdict(raw: str) -> str:
    return VERDICT_ALIASES.get(raw.strip().lower(), raw.strip().lower())


def normalize_status(raw: str) -> str:
    key = raw.strip().strip('"').strip("'").lower()
    return STATUS_ALIASES.get(key, key)


def load_config(root: Path) -> dict:
    path = root / "docs/process/config.yaml"
    if not path.is_file():
        print(f"ERROR: missing {path}", file=sys.stderr)
        sys.exit(2)
    if yaml is None:
        print("ERROR: PyYAML required (pip install pyyaml)", file=sys.stderr)
        sys.exit(2)
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def parse_state(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for key in ("epic", "lane", "status", "current_stage"):
        m = re.search(rf"^{key}:\s*(.+)$", text, re.MULTILINE)
        if m:
            out[key] = m.group(1).strip().strip('"').strip("'")
    return out


def parse_scope_overrides(text: str) -> dict[str, str]:
    """Read optional scope_overrides block from state.yaml (orchestrator per-epic)."""
    out: dict[str, str] = {}
    in_block = False
    for line in text.splitlines():
        if re.match(r"^scope_overrides:\s*$", line):
            in_block = True
            continue
        if in_block:
            if line and not line.startswith(" "):
                break
            m = re.match(r"^\s{2,}([a-z_]+):\s*(\S+)", line)
            if m:
                out[m.group(1)] = m.group(2)
    return out


def parse_auditor_verdicts(events_text: str) -> dict[str, str]:
    last: dict[str, str] = {}
    for line in events_text.splitlines():
        m = STAGE_DONE.match(line.strip())
        if not m:
            continue
        role = m.group(1).strip()
        if not role.endswith("-auditor"):
            continue
        tail = m.group(2)
        vm = VERDICT.search(tail)
        if vm:
            stage = role.removesuffix("-auditor")
            last[stage] = normalize_verdict(vm.group(1))
    return last


def parse_stage_enters(events_text: str) -> list[str]:
    roles: list[str] = []
    for line in events_text.splitlines():
        m = STAGE_ENTER.match(line.strip())
        if m:
            roles.append(m.group(1).strip())
    return roles


def domain_from_role(role: str) -> str | None:
    for suffix in ("-planner", "-generator", "-auditor"):
        if role.endswith(suffix):
            return role[: -len(suffix)]
    return None


def hard_gates_for_lane(config: dict, lane: str) -> list[dict]:
    """Return ordering gates applicable to lane (global + lane-scoped)."""
    gates: list[dict] = []
    for gate in config.get("hard_gates") or []:
        if not isinstance(gate, dict) or "before" not in gate:
            continue
        if "epic_done_requires" in gate:
            continue
        gate_lane = gate.get("lane")
        gate_lanes = gate.get("lanes")
        if gate_lane is not None and gate_lane != lane:
            continue
        if isinstance(gate_lanes, list) and lane not in gate_lanes:
            continue
        gates.append(gate)
    return gates


def hard_gate_applies(gate: dict, lane_map: dict[str, str]) -> bool:
    """Skip gates when epic/lane marks a stage skipped (e.g. bootstrap design, JSON-only feeds)."""
    unless = gate.get("unless_stage_skipped")
    if unless and lane_map.get(unless) == "skipped":
        return False
    return True


def parse_iso_datetime(raw: str | None) -> datetime | None:
    if not raw:
        return None
    text = str(raw).strip().strip('"').strip("'")
    if not text:
        return None
    try:
        if text.endswith("Z"):
            return datetime.fromisoformat(text[:-1] + "+00:00")
        dt = datetime.fromisoformat(text)
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt
    except ValueError:
        return None


def parse_event_timestamp(line: str) -> datetime | None:
    m = re.match(r"^(\S+)\s+\|", line.strip())
    if not m:
        return None
    return parse_iso_datetime(m.group(1))


def artifact_gates_effective_at(config: dict) -> datetime:
    block = config.get("artifact_gates") or {}
    raw = block.get("effective_at") if isinstance(block, dict) else None
    parsed = parse_iso_datetime(raw) or parse_iso_datetime(ARTIFACT_GATES_EFFECTIVE_AT_DEFAULT)
    if parsed is None:
        return datetime(1970, 1, 1, tzinfo=timezone.utc)
    return parsed


def artifact_gates_from_config(config: dict) -> list[dict]:
    gates: list[dict] = []
    for gate in config.get("hard_gates") or []:
        if isinstance(gate, dict) and "artifact" in gate:
            gates.append(gate)
    return gates


def artifact_gates_waiver_event(config: dict | None) -> str:
    """Event token from `artifact_gates.waiver_event`, else `artifact_gate_waived`."""
    if not config:
        return ARTIFACT_GATES_WAIVER_EVENT_DEFAULT
    block = config.get("artifact_gates") or {}
    if not isinstance(block, dict):
        return ARTIFACT_GATES_WAIVER_EVENT_DEFAULT
    raw = block.get("waiver_event")
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    return ARTIFACT_GATES_WAIVER_EVENT_DEFAULT


def waiver_event_pattern(token: str) -> re.Pattern[str]:
    return re.compile(
        rf"{re.escape(token)}\s*\|\s*([^|\s]+)",
        re.IGNORECASE,
    )


def normalize_epic_artifact_path(path: str) -> str:
    """`docs/epic/<epic>/plans/...` or `plans/...` → `plans/...`."""
    text = path.strip().replace("\\", "/")
    m = re.search(r"(plans/.+)$", text)
    return m.group(1) if m else text.lstrip("/")


def waived_artifact_ids(events_text: str, config: dict | None = None) -> set[str]:
    pattern = waiver_event_pattern(artifact_gates_waiver_event(config))
    out: set[str] = set()
    for line in events_text.splitlines():
        m = pattern.search(line)
        if m:
            out.add(m.group(1).strip())
    return out


def latest_role_timestamp(events_text: str, role: str) -> datetime | None:
    latest: datetime | None = None
    for line in events_text.splitlines():
        stripped = line.strip()
        done = STAGE_DONE.match(stripped)
        entered = STAGE_ENTER.match(stripped)
        matched = False
        if done and done.group(1).strip() == role:
            matched = True
        elif entered and entered.group(1).strip() == role:
            matched = True
        if not matched:
            continue
        ts = parse_event_timestamp(stripped)
        if ts is not None and (latest is None or ts > latest):
            latest = ts
    return latest


def frontend_in_play(lane_map: dict[str, str], verdicts: dict[str, str]) -> bool:
    requirement = lane_map.get("frontend")
    if requirement == "skipped":
        return False
    if requirement == "required":
        return True
    return "frontend" in verdicts


def validate_optional_role_artifact_parity(config: dict) -> list[str]:
    """Optional roles with required_lanes must have a matching hard_gates artifact.path."""
    errors: list[str] = []
    gate_paths = {
        normalize_epic_artifact_path(str(gate.get("path")))
        for gate in artifact_gates_from_config(config)
        if gate.get("path")
    }
    for role in config.get("orchestrator_optional_roles") or []:
        if not isinstance(role, dict):
            continue
        lanes = role.get("required_lanes")
        if not lanes:
            continue
        role_id = role.get("id", "?")
        art = role.get("artifact")
        if not art:
            errors.append(
                f"config: orchestrator_optional_roles `{role_id}` has required_lanes but no artifact",
            )
            continue
        rel = normalize_epic_artifact_path(str(art))
        if rel not in gate_paths:
            errors.append(
                f"config: `{role_id}` required_lanes artifact `{rel}` "
                "missing from hard_gates artifact.path",
            )
    return errors


def validate_artifact_gates(
    root: Path,
    epic: str,
    lane: str,
    status: str,
    events_text: str,
    config: dict,
    lane_map: dict[str, str],
    verdicts: dict[str, str],
    errors: list[str],
) -> None:
    """Enforce hard_gates artifact: entries (visual-verdict, screen-recipe) with grandfather."""
    if status in PIPELINE_NOT_STARTED or status in {"archived", "blocked"}:
        return

    gates = artifact_gates_from_config(config)
    if not gates:
        return

    effective = artifact_gates_effective_at(config)
    waived = waived_artifact_ids(events_text, config)

    for gate in gates:
        art_id = str(gate.get("artifact"))
        if art_id in waived:
            continue
        gate_lanes = gate.get("lanes")
        if gate_lanes and lane not in gate_lanes:
            continue
        unless = gate.get("unless_stage_skipped")
        if unless and lane_map.get(unless) == "skipped":
            continue
        if gate.get("when_ui") == "frontend_in_play" and not frontend_in_play(lane_map, verdicts):
            continue

        trigger = str(gate.get("trigger_role") or "")
        trigger_stage = trigger.removesuffix("-auditor") if trigger.endswith("-auditor") else ""
        when_approved = gate.get("when_trigger_approved", True)
        if trigger_stage and when_approved and verdicts.get(trigger_stage) != "approved":
            continue

        ts = latest_role_timestamp(events_text, trigger) if trigger else None
        extra_role = gate.get("also_trigger_role")
        if extra_role:
            extra_ts = latest_role_timestamp(events_text, str(extra_role))
            if extra_ts is not None and (ts is None or extra_ts > ts):
                ts = extra_ts
        if ts is None or ts < effective:
            continue

        rel = normalize_epic_artifact_path(str(gate.get("path") or ""))
        if not rel:
            continue
        full = root / f"docs/epic/{epic}/{rel}"
        if not full.is_file():
            errors.append(
                f"{epic}: missing {rel} (artifact gate `{art_id}`; "
                f"`{trigger or 'trigger'}` on or after {effective.date().isoformat()})",
            )
            continue

        draft = gate.get("absorb_draft")
        if not draft:
            continue
        draft_rel = normalize_epic_artifact_path(str(draft))
        draft_full = root / f"docs/epic/{epic}/{draft_rel}"
        if draft_full.is_file() and not ABSORBED_RE.search(full.read_text(encoding="utf-8")):
            errors.append(
                f"{epic}: `{rel}` must record absorb of `{draft_rel}` (coder draft exists)",
            )


def validate_bootstrap_lane_conventions(
    epic: str,
    lane: str,
    events_text: str,
    errors: list[str],
) -> None:
    if lane != "bootstrap":
        return
    if epic.startswith(BOOTSTRAP_SLUG_PREFIX):
        return
    if LANE_ESCALATED.search(events_text):
        return
    errors.append(
        f"{epic}: lane=bootstrap requires epic slug prefix `{BOOTSTRAP_SLUG_PREFIX}` "
        "or `lane_escalated` in events.log",
    )


def validate_hard_gates(
    epic: str,
    lane: str,
    events_text: str,
    config: dict,
    status: str,
    lane_map: dict[str, str],
    errors: list[str],
) -> None:
    """Enforce config hard_gates ordering in events.log (chronological)."""
    if status in PIPELINE_NOT_STARTED or status == "blocked":
        return

    gates = hard_gates_for_lane(config, lane)
    if not gates:
        return

    approved: set[str] = set()
    for line in events_text.splitlines():
        line = line.strip()
        done = STAGE_DONE.match(line)
        if done:
            role = done.group(1).strip()
            if role.endswith("-auditor"):
                vm = VERDICT.search(done.group(2))
                if vm and normalize_verdict(vm.group(1)) == "approved":
                    approved.add(role)
            continue

        entered = STAGE_ENTER.match(line)
        if not entered:
            continue
        role = entered.group(1).strip()
        domain = domain_from_role(role)
        if domain is None:
            continue

        for gate in gates:
            if not hard_gate_applies(gate, lane_map):
                continue
            before = gate.get("before")
            requires = gate.get("requires")
            need = gate.get("verdict", "approved")
            if domain != before or not requires:
                continue
            if need == "approved" and requires not in approved:
                errors.append(
                    f"{epic}: hard_gate violated — `{role}` entered before `{requires}` → verdict=approved",
                )

    done_gate = next((g for g in (config.get("hard_gates") or []) if "epic_done_requires" in g), None)
    if done_gate and status == "done":
        req = done_gate["epic_done_requires"]
        role = req.get("role")
        need = req.get("verdict", "approved")
        if role and role not in approved and need == "approved":
            errors.append(f"{epic}: status=done but `{role}` → verdict=approved missing in events.log")


def validate_audit_notes(root: Path, epic: str, verdicts: dict[str, str], errors: list[str]) -> None:
    for stage, verdict in verdicts.items():
        notes = root / f"docs/epic/{epic}/plans/{stage}-auditor/audit-notes.md"
        if not notes.is_file():
            errors.append(
                f"{epic}: missing plans/{stage}-auditor/audit-notes.md (events.log verdict=`{verdict}`)",
            )


def validate_epic(root: Path, epic: str, config: dict) -> list[str]:
    errors: list[str] = []
    state_path = root / f"docs/epic/{epic}/pipeline/state.yaml"
    events_path = root / f"docs/epic/{epic}/pipeline/events.log"

    if not state_path.is_file():
        print(f"pipeline-auditors: skip `{epic}` (no pipeline/state.yaml — removed or archived)")
        return errors

    state_text = state_path.read_text(encoding="utf-8")
    state = parse_state(state_text)
    raw_status = state.get("status", "executing")
    status = normalize_status(raw_status)
    lane = state.get("lane", "standard")
    epic_field = state.get("epic")
    scope_overrides = parse_scope_overrides(state_text)

    if epic_field and epic_field != epic:
        errors.append(f"{epic}: state.yaml epic=`{epic_field}` does not match folder slug")

    if status not in VALID_STATUSES:
        errors.append(
            f"{epic}: unknown status `{raw_status}` "
            f"(canonical: {', '.join(sorted(VALID_STATUSES))}; aliases: {', '.join(sorted(STATUS_ALIASES))})",
        )

    if status == "archived":
        return errors

    if not events_path.is_file():
        if status in PIPELINE_NOT_STARTED:
            return errors
        errors.append(f"{epic}: missing pipeline/events.log (status=`{status}`)")
        return errors

    events_text = events_path.read_text(encoding="utf-8")
    if status not in PIPELINE_NOT_STARTED and not events_text.strip():
        errors.append(f"{epic}: pipeline/events.log is empty (status=`{status}`)")

    lanes = config.get("lanes") or {}
    lane_map = dict(lanes.get(lane) or lanes.get("standard") or {})
    for domain, requirement in scope_overrides.items():
        if domain in SCOPE_FLAG_KEYS:
            continue
        if requirement in ("required", "optional", "scope", "skipped"):
            lane_map[domain] = requirement
    verdicts = parse_auditor_verdicts(events_text)

    for stage, requirement in lane_map.items():
        if requirement != "required":
            continue
        v = verdicts.get(stage)
        if v is None:
            if status in ("blocked", "draft", "planned"):
                continue
            errors.append(f"{epic}: required stage `{stage}` has no auditor verdict in events.log")
            continue
        if v not in VALID_VERDICTS:
            errors.append(f"{epic}: stage `{stage}` invalid verdict `{v}`")
        elif v != "approved" and status not in ("blocked", "failed", "draft", "planned"):
            errors.append(
                f"{epic}: required stage `{stage}` verdict=`{v}` but epic status=`{status}` "
                "(expect blocked or approved)",
            )

    for stage, v in verdicts.items():
        if v not in VALID_VERDICTS:
            if lane_map.get(stage) == "skipped":
                continue
            errors.append(f"{epic}: auditor `{stage}-auditor` invalid verdict `{v}`")

    validate_bootstrap_lane_conventions(epic, lane, events_text, errors)
    validate_hard_gates(epic, lane, events_text, config, status, lane_map, errors)
    validate_audit_notes(root, epic, verdicts, errors)
    validate_artifact_gates(
        root, epic, lane, status, events_text, config, lane_map, verdicts, errors,
    )

    return errors


def epic_diff_files(base_ref: str, root: Path, epic: str) -> list[str]:
    import subprocess

    r = subprocess.run(
        ["git", "diff", "--name-only", f"{base_ref}...HEAD"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    prefix = f"docs/epic/{epic}/"
    return [line.strip() for line in r.stdout.splitlines() if line.strip().startswith(prefix)]


def epic_requires_pipeline_validation(epic: str, epic_files: list[str]) -> bool:
    """Skip CI pipeline audit for doc-only handoffs (handbook, design-spec) without pipeline touch."""
    if not epic_files:
        return False
    critical_prefixes = (
        f"docs/epic/{epic}/pipeline/",
        f"docs/epic/{epic}/traceability/",
        f"docs/epic/{epic}/REQUIREMENTS.md",
        f"docs/epic/{epic}/REPORT.md",
    )
    for path in epic_files:
        if any(path.startswith(p) for p in critical_prefixes):
            return True
        if path.startswith(f"docs/epic/{epic}/plans/") and "-auditor/" in path:
            return True
    return False


def epics_from_diff(base_ref: str, root: Path) -> set[str]:
    import subprocess

    r = subprocess.run(
        ["git", "diff", "--name-only", f"{base_ref}...HEAD"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    epics: set[str] = set()
    for line in r.stdout.splitlines():
        parts = line.strip().split("/")
        if len(parts) >= 3 and parts[0] == "docs" and parts[1] == "epic":
            slug = parts[2]
            if slug == "archive":
                continue
            if is_epic_slug(slug):
                epics.add(slug)
    return epics


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epic", action="append", dest="epics", help="Epic id to validate")
    parser.add_argument("--from-diff", metavar="BASE_REF", help="Detect epics from git diff BASE...HEAD")
    args = parser.parse_args()
    root = repo_root()
    config = load_config(root)

    epics = filter_epic_slugs(set(args.epics or []))
    if args.from_diff:
        epics |= epics_from_diff(args.from_diff, root)

    skipped = set(args.epics or []) - epics if args.epics else set()
    if skipped:
        print(f"pipeline-auditors: skip non-epic paths: {', '.join(sorted(skipped))}")

    config_errors = validate_optional_role_artifact_parity(config)

    if not epics:
        if config_errors:
            print("pipeline-auditors: FAIL", file=sys.stderr)
            for e in config_errors:
                print(f"  - {e}", file=sys.stderr)
            return 1
        print("pipeline-auditors: no epic in scope — skip")
        return 0

    all_errors: list[str] = list(config_errors)
    skipped_doc_only: list[str] = []
    base_ref = args.from_diff
    for epic in sorted(epics):
        if base_ref and not epic_requires_pipeline_validation(
            epic, epic_diff_files(base_ref, root, epic),
        ):
            skipped_doc_only.append(epic)
            continue
        all_errors.extend(validate_epic(root, epic, config))

    if skipped_doc_only:
        print(
            f"pipeline-auditors: skip doc-only epic handoff (no pipeline/traceability touch): "
            f"{', '.join(skipped_doc_only)}",
        )

    if all_errors:
        print("pipeline-auditors: FAIL", file=sys.stderr)
        for e in all_errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(f"pipeline-auditors: OK ({', '.join(sorted(epics))})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
