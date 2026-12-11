#!/usr/bin/env python3
"""Unit tests for .cursor/scripts/next-wave.py (stdlib + PyYAML)."""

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


def approved(domain: str) -> list[str]:
    return [
        ev("stage_enter", f"{domain}-planner", "lane=standard"),
        ev("stage_done", f"{domain}-planner"),
        ev("stage_done", f"{domain}-generator", "artifact=x.md"),
        ev("stage_done", f"{domain}-auditor", "verdict=approved"),
    ]


class NextWaveTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "docs/process").mkdir(parents=True)
        (self.root / "scripts/ci").mkdir(parents=True)
        shutil.copy(REPO / "docs/process/config.yaml", self.root / "docs/process/config.yaml")
        shutil.copy(REPO / "scripts/ci/validate-pipeline-auditors.py", self.root / "scripts/ci/")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def epic(self, events: list[str], lane: str = "standard", status: str = "executing",
             stage: str = "intake-planner", scope: str = "", epic: str = "e1", report: bool = False) -> None:
        d = self.root / f"docs/epic/{epic}"
        (d / "pipeline").mkdir(parents=True, exist_ok=True)
        (d / "pipeline/state.yaml").write_text(
            f"version: 2\nepic: {epic}\nlane: {lane}\nstatus: {status}\ncurrent_stage: {stage}\n"
            f"owner: pipeline-orchestrator\nblocking_reason: null\nscope_overrides:{scope or ' {}'}\n",
            encoding="utf-8",
        )
        (d / "pipeline/events.log").write_text("\n".join(events) + "\n", encoding="utf-8")
        if report:
            (d / "REPORT.md").write_text("# r\n", encoding="utf-8")

    def plan(self, epic: str = "e1"):
        return nw.compute_plan(self.root, epic)

    def roles(self, plan) -> list[str]:
        return [s["role"] for s in plan.steps]

    # ---- single-domain automaton ------------------------------------------------
    def test_fresh_epic_starts_with_intake_planner(self) -> None:
        self.epic([])
        p = self.plan()
        self.assertEqual((p.status, self.roles(p)), ("wave", ["intake-planner"]))
        self.assertTrue(p.suggested_events[0].endswith("stage_enter | intake-planner | lane=standard"))

    def test_planner_done_goes_to_generator_then_auditor(self) -> None:
        self.epic([ev("stage_done", "intake-planner")])
        self.assertEqual(self.roles(self.plan()), ["intake-generator"])
        self.epic([ev("stage_done", "intake-planner"), ev("stage_done", "intake-generator", "artifact=a")])
        self.assertEqual(self.roles(self.plan()), ["intake-auditor"])

    def test_entered_not_done_is_continue(self) -> None:
        self.epic([ev("stage_enter", "intake-planner", "lane=standard")])
        s = self.plan().steps[0]
        self.assertEqual((s["role"], s["action"]), ("intake-planner", "continue"))

    def test_approved_advances_to_next_order(self) -> None:
        self.epic(approved("intake"))
        p = self.plan()
        self.assertEqual(self.roles(p), ["requirements-planner"])
        self.assertIn("intake", p.approved_domains)

    def test_rejected_sends_back_to_generator_then_reaudit(self) -> None:
        base = [ev("stage_done", "intake-planner"), ev("stage_done", "intake-generator", "a"),
                ev("stage_done", "intake-auditor", "verdict=rejected")]
        self.epic(base)
        s = self.plan().steps[0]
        self.assertEqual((s["role"], s["action"]), ("intake-generator", "remediate"))
        self.epic(base + [ev("stage_done", "intake-generator", "fix")])
        s = self.plan().steps[0]
        self.assertEqual((s["role"], s["action"]), ("intake-auditor", "re-audit"))
        self.epic(base + [ev("stage_done", "intake-generator", "fix"), ev("stage_done", "intake-auditor", "verdict=approved")])
        self.assertEqual(self.roles(self.plan()), ["requirements-planner"])

    def test_rejected_back_to_planner_when_handoff_says_so(self) -> None:
        self.epic([ev("stage_done", "intake-planner"), ev("stage_done", "intake-generator", "a"),
                   ev("stage_done", "intake-auditor", "verdict=rejected"),
                   ev("handoff_rejected", "intake-auditor->intake-planner", "reason=scope")])
        self.assertEqual(self.roles(self.plan()), ["intake-planner"])

    def test_blocked_verdict_has_no_wave(self) -> None:
        self.epic([ev("stage_done", "intake-planner"), ev("stage_done", "intake-generator", "a"),
                   ev("stage_done", "intake-auditor", "verdict=blocked")])
        p = self.plan()
        self.assertEqual(p.status, "blocked")
        self.assertEqual(p.blocked_domains[0]["domain"], "intake")
        self.assertEqual(nw.exit_code(p), 3)

    def test_verdict_aliases_follow_validator(self) -> None:
        self.epic([ev("stage_done", "intake-planner"), ev("stage_done", "intake-generator", "a"),
                   ev("stage_done", "intake-auditor", "verdict=pass")])
        self.assertEqual(self.roles(self.plan()), ["requirements-planner"])

    # ---- lanes, scope, gates ----------------------------------------------------------
    def _through(self, *domains: str, acc_planned: bool = True) -> list[str]:
        """Approve domains in order. acc_planned: the early acceptance-planner (planner_after:
        requirements) already ran, so unrelated tests see only the regular wave."""
        out: list[str] = []
        for d in domains:
            out += approved(d)
            if d == "requirements" and acc_planned:
                out.append(ev("stage_done", "acceptance-planner", "artifact=acceptance-checklist.md"))
        return out

    def test_scope_domain_needs_decision_not_a_guess(self) -> None:
        self.epic(self._through("intake", "requirements", "architecture", "design", "contracts"))
        p = self.plan()
        self.assertEqual(p.status, "needs_decision")
        self.assertEqual([d["domain"] for d in p.decisions_needed], ["infrastructure"])
        self.assertEqual(p.steps, [])
        self.assertEqual(nw.exit_code(p), 3)

    def test_parallel_backend_frontend_after_scope_overrides(self) -> None:
        self.epic(
            self._through("intake", "requirements", "architecture", "design", "contracts"),
            scope="\n  infrastructure: skipped\n  backend: required\n  frontend: required",
        )
        p = self.plan()
        self.assertEqual((p.status, p.order), ("wave", 7))
        self.assertEqual(sorted(self.roles(p)), ["backend-planner", "frontend-planner"])

    def test_qa_waits_for_both_parallel_auditors(self) -> None:
        scope = "\n  infrastructure: skipped\n  backend: required\n  frontend: required"
        events = self._through("intake", "requirements", "architecture", "design", "contracts", "backend")
        self.epic(events, scope=scope)
        p = self.plan()
        self.assertEqual(self.roles(p), ["frontend-planner"])
        self.assertNotIn("qa-planner", self.roles(p))

    def test_fast_lane_design_optional_requires_decision(self) -> None:
        self.epic(self._through("intake", "requirements", "architecture"), lane="fast")
        p = self.plan()
        self.assertEqual(p.status, "needs_decision")
        self.assertEqual(p.decisions_needed[0]["domain"], "design")

    def test_fast_lane_design_skipped_allows_contracts(self) -> None:
        self.epic(self._through("intake", "requirements", "architecture"), lane="fast", scope="\n  design: skipped")
        self.assertEqual(self.roles(self.plan()), ["contracts-planner"])

    def test_fast_lane_merges_planner_and_generator(self) -> None:
        self.epic(self._through("intake", "requirements", "architecture"), lane="fast", scope="\n  design: skipped")
        p = self.plan()
        s = p.steps[0]
        self.assertEqual((s["role"], s.get("merged_with"), s.get("mode")), ("contracts-planner", "contracts-generator", "planner+generator"))
        self.assertTrue(any("contracts-generator" in e and "mode=planner+generator" in e for e in p.suggested_events))
        self.assertIn("contracts-planner + contracts-generator", nw.render(p))

    def test_fast_lane_auditor_stays_separate(self) -> None:
        evs = self._through("intake", "requirements", "architecture") + [
            ev("stage_done", "contracts-planner"), ev("stage_done", "contracts-generator", "artifact=a")]
        self.epic(evs, lane="fast", scope="\n  design: skipped")
        p = self.plan()
        self.assertEqual(self.roles(p), ["contracts-auditor"])
        self.assertNotIn("merged_with", p.steps[0])

    def test_standard_lane_does_not_merge(self) -> None:
        self.epic([])
        self.assertNotIn("merged_with", self.plan().steps[0])

    def test_no_gate_violation_in_normal_flow(self) -> None:
        # порядок stage'ей уже гарантирует hard_gates: после architecture-auditor approved идёт design, гейтов нет
        ev_log = self._through("intake", "requirements")
        ev_log += [ev("stage_done", "architecture-planner"), ev("stage_done", "architecture-generator", "a"),
                   ev("stage_done", "architecture-auditor", "verdict=approved")]
        self.epic(ev_log)
        p = self.plan()
        self.assertEqual(self.roles(p), ["design-planner"])
        self.assertEqual(p.unmet_gates, [])

    def test_bootstrap_lane_uses_order_overrides(self) -> None:
        events = self._through("intake", "requirements", "architecture", "infrastructure")
        self.epic(events, lane="bootstrap")
        p = self.plan()  # в bootstrap contracts/backend/frontend = scope и делят order 5 → нужны решения
        self.assertEqual(p.status, "needs_decision")
        self.assertEqual(sorted(d["domain"] for d in p.decisions_needed), ["backend", "contracts", "frontend"])
        self.epic(events, lane="bootstrap", scope="\n  contracts: required\n  backend: skipped\n  frontend: skipped")
        self.assertEqual(self.roles(self.plan()), ["contracts-planner"])

    # ---- visual verdict + completion ------------------------------------------------
    def _to_qa(self) -> list[str]:
        ev_log = self._through("intake", "requirements", "architecture", "design", "contracts", "backend", "frontend")
        return ev_log + [ev("stage_done", "qa-planner"), ev("stage_done", "qa-generator", "a")]

    SCOPE_BF = "\n  infrastructure: skipped\n  backend: required\n  frontend: required"

    def test_visual_qa_reviewer_inserted_before_qa_auditor(self) -> None:
        self.epic(self._to_qa(), scope=self.SCOPE_BF)
        s = self.plan().steps[0]
        self.assertEqual(s["role"], "visual-qa-reviewer")

    def test_visual_verdict_artifact_unblocks_qa_auditor(self) -> None:
        self.epic(self._to_qa(), scope=self.SCOPE_BF)
        art = self.root / "docs/epic/e1/plans/qa-planner/visual-verdict.md"
        art.parent.mkdir(parents=True)
        art.write_text("ok", encoding="utf-8")
        self.assertEqual(self.roles(self.plan()), ["qa-auditor"])

    def test_visual_waiver_unblocks_qa_auditor(self) -> None:
        self.epic(self._to_qa() + [ev("artifact_gate_waived", "visual-verdict", "reason=po-ok")], scope=self.SCOPE_BF)
        self.assertEqual(self.roles(self.plan()), ["qa-auditor"])

    def test_done_ready_requires_report(self) -> None:
        full = self._through("intake", "requirements", "architecture", "design", "contracts", "qa", "runtime",
                             "acceptance", "release")
        self.epic(full, scope="\n  infrastructure: skipped\n  backend: skipped\n  frontend: skipped")
        self.assertEqual(self.plan().status, "blocked")
        self.epic(full, scope="\n  infrastructure: skipped\n  backend: skipped\n  frontend: skipped", report=True)
        p = self.plan()
        self.assertEqual((p.status, nw.exit_code(p)), ("done_ready", 0))

    # ---- acceptance stage (early planner + order 10 + release gate) ---------------------
    def test_acceptance_planner_runs_early_after_requirements(self) -> None:
        self.epic(self._through("intake", "requirements", acc_planned=False))
        p = self.plan()
        self.assertEqual(self.roles(p), ["architecture-planner", "acceptance-planner"])
        early = [s for s in p.steps if s.get("early")]
        self.assertEqual([s["role"] for s in early], ["acceptance-planner"])
        self.assertTrue(any("stage_enter | acceptance-planner" in e for e in p.suggested_events))

    def test_acceptance_planner_not_before_requirements_approved(self) -> None:
        self.epic(self._through("intake", acc_planned=False))
        self.assertEqual(self.roles(self.plan()), ["requirements-planner"])

    def test_acceptance_planner_not_early_on_fast_lane(self) -> None:
        self.epic(self._through("intake", "requirements", acc_planned=False), lane="fast")
        self.assertEqual(self.roles(self.plan()), ["architecture-planner"])

    def test_acceptance_planner_early_when_override_required_on_fast(self) -> None:
        self.epic(self._through("intake", "requirements", acc_planned=False), lane="fast",
                  scope="\n  acceptance: required")
        self.assertIn("acceptance-planner", self.roles(self.plan()))

    def test_acceptance_generator_after_runtime(self) -> None:
        ev_log = self._through("intake", "requirements", "architecture", "design", "contracts", "qa", "runtime")
        self.epic(ev_log, scope="\n  infrastructure: skipped\n  backend: skipped\n  frontend: skipped")
        p = self.plan()
        self.assertEqual((p.status, self.roles(p)), ("wave", ["acceptance-generator"]))

    def test_release_waits_for_acceptance_auditor(self) -> None:
        ev_log = self._through("intake", "requirements", "architecture", "design", "contracts", "qa", "runtime")
        ev_log += [ev("stage_done", "acceptance-generator", "artifact=acceptance-report.md"),
                   ev("stage_done", "acceptance-auditor", "verdict=rejected")]
        self.epic(ev_log, scope="\n  infrastructure: skipped\n  backend: skipped\n  frontend: skipped")
        p = self.plan()
        self.assertEqual(self.roles(p), ["acceptance-generator"])
        self.assertEqual(p.steps[0]["action"], "remediate")

    def test_acceptance_skipped_goes_to_release(self) -> None:
        ev_log = self._through("intake", "requirements", "architecture", "design", "contracts", "qa", "runtime")
        self.epic(ev_log, scope="\n  infrastructure: skipped\n  backend: skipped\n  frontend: skipped\n  acceptance: skipped")
        self.assertEqual(self.roles(self.plan()), ["release-planner"])

    def test_fast_lane_acceptance_needs_decision(self) -> None:
        ev_log = self._through("intake", "requirements", "architecture", "contracts", "qa", acc_planned=False)
        self.epic(ev_log, lane="fast", scope="\n  design: skipped\n  infrastructure: skipped\n  backend: skipped"
                  "\n  frontend: skipped\n  runtime: skipped")
        p = self.plan()
        self.assertEqual(p.status, "needs_decision")
        self.assertEqual([d["domain"] for d in p.decisions_needed], ["acceptance"])


    def test_drift_warning(self) -> None:
        self.epic(approved("intake"), stage="architecture-generator")
        self.assertTrue(any("дрейф" in w for w in self.plan().warnings))

    def test_missing_state_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            nw.compute_plan(self.root, "nope")

    def test_cli_json_and_exit_codes(self) -> None:
        self.epic([])
        r = subprocess.run(
            [sys.executable, str(REPO / ".cursor/scripts/next-wave.py"), "--epic", "e1", "--root", str(self.root), "--json"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('"intake-planner"', r.stdout)
        r = subprocess.run(
            [sys.executable, str(REPO / ".cursor/scripts/next-wave.py"), "--epic", "zzz", "--root", str(self.root)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
