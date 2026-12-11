#!/usr/bin/env python3
"""Unit tests for .cursor/scripts/next-wave.py (roster v2: author stages + 3 LLM gates)."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
_SPEC = importlib.util.spec_from_file_location("next_wave", REPO / ".cursor/scripts/next-wave.py")
assert _SPEC and _SPEC.loader
nw = importlib.util.module_from_spec(_SPEC)
sys.modules["next_wave"] = nw
_SPEC.loader.exec_module(nw)

TS = "2026-01-01T00:00:00Z"


def ev(kind: str, role: str, tail: str = "") -> str:
    return f"{TS} | {kind} | {role} | {tail}".rstrip(" |")


def done(role: str) -> list[str]:
    return [ev("stage_enter", role, "lane=standard"), ev("stage_done", role, "artifact=x")]


def gate(role: str, verdict: str = "approved") -> list[str]:
    return [ev("stage_enter", role), ev("stage_done", role, f"verdict={verdict}")]


SPEC_PHASE = done("spec-author") + done("architect") + gate("spec-gate")
UI_SCOPE = "\n  design: skipped\n  infrastructure: skipped\n  backend: required\n  frontend: required"
API_SCOPE = "\n  design: skipped\n  infrastructure: skipped\n  backend: required\n  frontend: skipped"


class NextWaveTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "docs/process").mkdir(parents=True)
        shutil.copy(REPO / "docs/process/config.yaml", self.root / "docs/process/config.yaml")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def inc(self, events: list[str], lane: str = "standard", status: str = "executing",
            stage: str = "spec-author", scope: str = "", inc: str = "m/001-e1", verdicts: bool = False) -> None:
        module, _, slug = inc.partition("/")
        d = self.root / "docs/modules" / module / "increments" / slug
        (d / "pipeline").mkdir(parents=True, exist_ok=True)
        (d / "pipeline/state.yaml").write_text(
            f"version: 2\nincrement: {inc}\nlane: {lane}\nstatus: {status}\ncurrent_stage: {stage}\n"
            f"owner: pipeline-orchestrator\nblocking_reason: null\nscope_overrides:{scope or ' {}'}\n",
            encoding="utf-8",
        )
        (d / "pipeline/events.log").write_text("\n".join(events) + "\n", encoding="utf-8")
        if verdicts:
            (d / "verdicts.yaml").write_text("version: 1\nentries: []\n", encoding="utf-8")

    def plan(self) -> "nw.Plan":
        return nw.compute_plan(self.root, "m/001-e1")

    def roles(self, plan: "nw.Plan") -> list[str]:
        return [s["role"] for s in plan.steps]

    def test_fresh_increment_starts_with_spec_author(self) -> None:
        self.inc([])
        p = self.plan()
        self.assertEqual(p.status, "wave")
        self.assertEqual(self.roles(p), ["spec-author"])
        self.assertIn("stage_enter | spec-author", p.suggested_events[0])

    def test_entered_not_done_is_continue(self) -> None:
        self.inc([ev("stage_enter", "spec-author")])
        self.assertEqual(self.plan().steps[0]["action"], "continue")

    def test_author_done_advances(self) -> None:
        self.inc(done("spec-author"))
        self.assertEqual(self.roles(self.plan()), ["architect"])

    def test_design_scope_needs_decision_on_standard(self) -> None:
        self.inc(done("spec-author") + done("architect"))
        p = self.plan()
        self.assertEqual(p.status, "needs_decision")
        self.assertEqual(p.decisions_needed[0]["stage"], "design")

    def test_design_skipped_goes_to_spec_gate(self) -> None:
        self.inc(done("spec-author") + done("architect"), scope="\n  design: skipped")
        self.assertEqual(self.roles(self.plan()), ["spec-gate"])

    def test_rejected_gate_returns_to_covered_authors_then_reaudit(self) -> None:
        base = done("spec-author") + done("architect") + gate("spec-gate", "rejected")
        self.inc(base, scope="\n  design: skipped")
        p = self.plan()
        self.assertEqual(sorted(self.roles(p)), ["architect", "spec-author"])
        self.assertTrue(all(s["action"] == "remediate" for s in p.steps))
        self.inc(base + done("architect"), scope="\n  design: skipped")
        p = self.plan()
        self.assertEqual(self.roles(p), ["spec-gate"])
        self.assertEqual(p.steps[0]["action"], "re-audit")

    def test_rejected_gate_honours_handoff_target(self) -> None:
        base = done("spec-author") + done("architect") + gate("spec-gate", "rejected")
        self.inc(base + [ev("handoff_rejected", "spec-gate->architect", "reason=adr")], scope="\n  design: skipped")
        self.assertEqual(self.roles(self.plan()), ["architect"])

    def test_blocked_gate_has_no_wave(self) -> None:
        self.inc(done("spec-author") + done("architect") + gate("spec-gate", "blocked"), scope="\n  design: skipped")
        p = self.plan()
        self.assertEqual(p.status, "blocked")
        self.assertEqual(nw.exit_code(p), 3)

    def test_verdict_aliases(self) -> None:
        self.inc(done("spec-author") + done("architect") + gate("spec-gate", "PASS"), scope="\n  design: skipped")
        self.assertIn("spec-gate", self.plan().completed_stages)

    def test_scope_stage_needs_decision_not_a_guess(self) -> None:
        self.inc(SPEC_PHASE, scope="\n  design: skipped")
        p = self.plan()
        self.assertEqual(p.status, "needs_decision")
        self.assertEqual(p.decisions_needed[0]["stage"], "infrastructure")

    def test_parallel_backend_frontend(self) -> None:
        self.inc(SPEC_PHASE, scope=UI_SCOPE)
        p = self.plan()
        self.assertEqual(sorted(self.roles(p)), ["backend-dev", "frontend-dev"])
        self.assertEqual(p.order, 6)

    def test_qa_waits_for_both_parallel_authors(self) -> None:
        self.inc(SPEC_PHASE + done("backend-dev"), scope=UI_SCOPE)
        self.assertEqual(self.roles(self.plan()), ["frontend-dev"])
        self.inc(SPEC_PHASE + done("backend-dev") + done("frontend-dev"), scope=UI_SCOPE)
        self.assertEqual(self.roles(self.plan()), ["qa-author"])

    def test_code_gate_rejected_back_to_backend_only_when_frontend_skipped(self) -> None:
        ev_ = SPEC_PHASE + done("backend-dev") + done("qa-author") + gate("code-gate", "rejected")
        self.inc(ev_, scope=API_SCOPE)
        self.assertEqual(sorted(self.roles(self.plan())), ["backend-dev", "qa-author"])

    def test_fast_lane_skips_spec_and_acceptance_gates(self) -> None:
        scope = "\n  architecture: skipped\n  infrastructure: skipped\n  backend: required\n  frontend: skipped"
        self.inc(done("spec-author"), lane="fast", scope=scope)
        p = self.plan()
        self.assertEqual(p.status, "needs_decision")  # design optional
        self.inc(done("spec-author") + done("backend-dev") + done("qa-author"), lane="fast", scope=scope + "\n  design: skipped")
        self.assertEqual(self.roles(self.plan()), ["code-gate"])
        self.inc(done("spec-author") + done("backend-dev") + done("qa-author") + gate("code-gate"),
                 lane="fast", scope=scope + "\n  design: skipped", verdicts=True)
        p = self.plan()
        self.assertEqual(p.status, "done_ready")
        self.assertIn("spec-gate", p.skipped_stages)
        self.assertIn("acceptance-gate", p.skipped_stages)

    def test_bootstrap_requires_infrastructure(self) -> None:
        self.inc(done("spec-author") + done("architect") + gate("spec-gate"), lane="bootstrap")
        self.assertEqual(self.roles(self.plan()), ["infra-author"])

    def test_visual_qa_reviewer_inserted_before_acceptance_gate(self) -> None:
        ev_ = SPEC_PHASE + done("backend-dev") + done("frontend-dev") + done("qa-author") + gate("code-gate")
        self.inc(ev_, scope=UI_SCOPE)
        p = self.plan()
        self.assertEqual(self.roles(p), ["visual-qa-reviewer"])
        self.inc(ev_ + done("visual-qa-reviewer"), scope=UI_SCOPE)
        self.assertEqual(self.roles(self.plan()), ["acceptance-gate"])
        self.inc(ev_ + [ev("artifact_gate_waived", "visual-verdict", "reason=po")], scope=UI_SCOPE)
        self.assertEqual(self.roles(self.plan()), ["acceptance-gate"])

    def test_no_visual_without_frontend(self) -> None:
        ev_ = SPEC_PHASE + done("backend-dev") + done("qa-author") + gate("code-gate")
        self.inc(ev_, scope=API_SCOPE)
        self.assertEqual(self.roles(self.plan()), ["acceptance-gate"])

    def test_done_ready_requires_verdicts(self) -> None:
        ev_ = SPEC_PHASE + done("backend-dev") + done("qa-author") + gate("code-gate") + gate("acceptance-gate")
        self.inc(ev_, scope=API_SCOPE)
        p = self.plan()
        self.assertEqual(p.status, "blocked")
        self.assertIn("verdicts.yaml", p.message)
        self.inc(ev_, scope=API_SCOPE, verdicts=True)
        p = self.plan()
        self.assertEqual(p.status, "done_ready")
        self.assertIn("status=done", p.suggested_events[-1])

    def test_new_author_work_after_approved_gate_triggers_reaudit(self) -> None:
        ev_ = SPEC_PHASE + done("backend-dev") + done("qa-author") + gate("code-gate") + done("backend-dev")
        self.inc(ev_, scope=API_SCOPE)
        p = self.plan()
        self.assertEqual(self.roles(p), ["code-gate"])
        self.assertEqual(p.steps[0]["action"], "re-audit")

    def test_terminal_status(self) -> None:
        self.inc([], status="done")
        self.assertEqual(self.plan().status, "done_ready")

    def test_drift_warning(self) -> None:
        self.inc(done("spec-author"), stage="backend-dev")
        self.assertTrue(any("дрейф" in w for w in self.plan().warnings))

    def test_missing_state_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            nw.compute_plan(self.root, "m/nope")

    def test_bad_increment_id(self) -> None:
        with self.assertRaises(ValueError):
            nw.increment_dir(self.root, "nomodule")

    def test_cli_json_and_exit_codes(self) -> None:
        self.inc([])
        cmd = [sys.executable, str(REPO / ".cursor/scripts/next-wave.py"), "--root", str(self.root)]
        r = subprocess.run(cmd + ["--increment", "m/001-e1", "--json"], capture_output=True, text=True, check=False)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('"spec-author"', r.stdout)
        r = subprocess.run(cmd + ["--increment", "m/zzz"], capture_output=True, text=True, check=False)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
