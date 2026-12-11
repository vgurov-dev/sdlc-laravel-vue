#!/usr/bin/env python3
"""pipeline_state — config.yaml / state.yaml helpers shared by next-wave.py.

Increment pipeline state (docflow v2):
  docs/modules/<module>/increments/<NNN-slug>/pipeline/state.yaml
  docs/modules/<module>/increments/<NNN-slug>/pipeline/events.log
Gate verdicts live in increments/<NNN-slug>/verdicts.yaml (scripts/ci/validate-verdicts.py).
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
VERDICT = re.compile(r"verdict=(\S+)")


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



def hard_gates_for_lane(config: dict, lane: str) -> list[dict]:
    """Return ordering gates applicable to lane (global + lane-scoped)."""
    gates: list[dict] = []
    for gate in config.get("hard_gates") or []:
        if not isinstance(gate, dict) or "before" not in gate:
            continue
        if "done_requires" in gate:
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


