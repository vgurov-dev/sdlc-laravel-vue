#!/usr/bin/env python3
"""Unit tests for validate-pipeline-auditors.py (stdlib only)."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "validate_pipeline_auditors",
    Path(__file__).with_name("validate-pipeline-auditors.py"),
)
assert _SPEC and _SPEC.loader
vpa = importlib.util.module_from_spec(_SPEC)
sys.modules["validate_pipeline_auditors"] = vpa
_SPEC.loader.exec_module(vpa)


class ValidatePipelineAuditorsTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "docs/process").mkdir(parents=True)
        (self.root / "docs/process/config.yaml").write_text(
            """
version: 1
default_lane: standard
lanes:
  standard:
    intake: required
    requirements: required
    architecture: required
    contracts: required
    qa: required
    release: required
hard_gates:
  - before: contracts
    requires: architecture-auditor
    verdict: approved
  - before: architecture
    requires: requirements-auditor
    verdict: approved
  - epic_done_requires:
      role: release-auditor
      verdict: approved
verdicts:
  - approved
  - rejected
  - blocked
""",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _write_state(self, epic: str, status: str = "executing", lane: str = "standard") -> None:
        p = self.root / f"docs/epic/{epic}/pipeline"
        p.mkdir(parents=True, exist_ok=True)
        (p / "state.yaml").write_text(
            f"version: 2\nepic: {epic}\nlane: {lane}\nstatus: {status}\n"
            "current_stage: contracts-generator\nowner: pipeline-orchestrator\n",
            encoding="utf-8",
        )

    def _write_events(self, epic: str, body: str) -> None:
        p = self.root / f"docs/epic/{epic}/pipeline"
        p.mkdir(parents=True, exist_ok=True)
        (p / "events.log").write_text(body, encoding="utf-8")

    def test_missing_events_log_fails_when_pipeline_active(self) -> None:
        self._write_state("admin-panel", status="executing")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, "admin-panel", config)
        self.assertTrue(any("missing pipeline/events.log" in e for e in errors))

    def test_planned_without_events_log_ok(self) -> None:
        self._write_state("admin-panel", status="planned")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, "admin-panel", config)
        self.assertEqual(errors, [])

    def test_unknown_status_fails(self) -> None:
        self._write_state("x", status="bogus_status")
        self._write_events("x", "")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, "x", config)
        self.assertTrue(any("unknown status" in e for e in errors))

    def test_hard_gate_contracts_without_architecture(self) -> None:
        epic = "bad-epic"
        self._write_state(epic, status="executing")
        self._write_events(
            epic,
            "2026-01-01T00:00:00Z | stage_enter | contracts-planner\n",
        )
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertTrue(any("hard_gate violated" in e for e in errors))

    def test_hard_gate_contracts_without_design_when_design_in_scope(self) -> None:
        epic = "ui-epic"
        self._write_state(epic, status="executing")
        self._write_events(
            epic,
            "2026-01-01T00:00:00Z | stage_done | architecture-auditor | verdict=approved\n"
            "2026-01-01T00:01:00Z | stage_enter | contracts-planner\n",
        )
        (self.root / "docs/process/config.yaml").write_text(
            """
version: 1
lanes:
  standard:
    intake: required
    requirements: required
    architecture: required
    design: required
    contracts: required
    qa: required
    release: required
hard_gates:
  - before: contracts
    requires: architecture-auditor
    verdict: approved
  - before: contracts
    requires: design-auditor
    verdict: approved
    unless_stage_skipped: design
verdicts:
  - approved
""",
            encoding="utf-8",
        )
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertTrue(any("hard_gate violated" in e and "design-auditor" in e for e in errors))

    def test_epic_requires_pipeline_validation_doc_only_false(self) -> None:
        epic = "platform-v1"
        files = [
            f"docs/epic/{epic}/plans/design-generator/design-spec-no-figma.md",
        ]
        self.assertFalse(vpa.epic_requires_pipeline_validation(epic, files))

    def test_epic_requires_pipeline_validation_pipeline_true(self) -> None:
        epic = "demo-feature"
        files = [f"docs/epic/{epic}/pipeline/state.yaml"]
        self.assertTrue(vpa.epic_requires_pipeline_validation(epic, files))

    def test_hard_gate_design_waived_when_stage_skipped(self) -> None:
        epic = "json-only"
        self._write_state(epic, status="executing")
        p = self.root / f"docs/epic/{epic}/pipeline"
        p.mkdir(parents=True, exist_ok=True)
        (p / "state.yaml").write_text(
            "version: 2\nepic: json-only\nlane: fast\nstatus: executing\n"
            "current_stage: contracts-planner\nowner: pipeline-orchestrator\n"
            "scope_overrides:\n  design: skipped\n",
            encoding="utf-8",
        )
        self._write_events(
            epic,
            "2026-01-01T00:00:00Z | stage_done | architecture-auditor | verdict=approved\n"
            "2026-01-01T00:01:00Z | stage_enter | contracts-planner\n",
        )
        (self.root / "docs/process/config.yaml").write_text(
            """
version: 1
lanes:
  fast:
    design: optional
    contracts: optional
hard_gates:
  - before: contracts
    requires: design-auditor
    verdict: approved
    unless_stage_skipped: design
verdicts:
  - approved
""",
            encoding="utf-8",
        )
        d = self.root / f"docs/epic/{epic}/plans/architecture-auditor"
        d.mkdir(parents=True, exist_ok=True)
        (d / "audit-notes.md").write_text("# ok", encoding="utf-8")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertEqual(errors, [])

    def test_hard_gate_architecture_without_requirements(self) -> None:
        epic = "bad-arch"
        self._write_state(epic, status="executing")
        self._write_events(
            epic,
            "2026-01-01T00:00:00Z | stage_enter | architecture-planner\n",
        )
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertTrue(any("hard_gate violated" in e and "architecture-planner" in e for e in errors))

    def test_bootstrap_lane_design_skipped_no_verdict_ok(self) -> None:
        epic = "platform-bootstrap-demo"
        (self.root / "docs/process/config.yaml").write_text(
            """
version: 1
lanes:
  bootstrap:
    intake: required
    requirements: required
    architecture: required
    design: skipped
    contracts: scope
    infrastructure: required
    qa: required
    runtime: required
    release: required
hard_gates: []
""",
            encoding="utf-8",
        )
        self._write_state(epic, status="executing", lane="bootstrap")
        self._write_events(
            epic,
            "2026-01-01T00:00:00Z | stage_done | intake-auditor | verdict=approved\n"
            "2026-01-01T00:00:10Z | stage_done | requirements-auditor | verdict=approved\n"
            "2026-01-01T00:01:00Z | stage_done | architecture-auditor | verdict=approved\n"
            "2026-01-01T00:02:00Z | stage_done | infrastructure-auditor | verdict=approved\n"
            "2026-01-01T00:03:00Z | stage_done | qa-auditor | verdict=approved\n"
            "2026-01-01T00:04:00Z | stage_done | runtime-auditor | verdict=approved\n"
            "2026-01-01T00:05:00Z | stage_done | release-auditor | verdict=approved\n",
        )
        for stage in ("intake", "requirements", "architecture", "infrastructure", "qa", "runtime", "release"):
            d = self.root / f"docs/epic/{epic}/plans/{stage}-auditor"
            d.mkdir(parents=True, exist_ok=True)
            (d / "audit-notes.md").write_text("# ok", encoding="utf-8")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertEqual(errors, [])

    def test_bootstrap_runtime_before_infrastructure_gate(self) -> None:
        epic = "platform-bootstrap-gate"
        self._write_state(epic, status="executing", lane="bootstrap")
        self._write_events(
            epic,
            "2026-01-01T00:00:00Z | stage_done | requirements-auditor | verdict=approved\n"
            "2026-01-01T00:01:00Z | stage_done | architecture-auditor | verdict=approved\n"
            "2026-01-01T00:02:00Z | stage_enter | runtime-generator\n",
        )
        (self.root / "docs/process/config.yaml").write_text(
            """
version: 1
lanes:
  bootstrap:
    intake: required
    requirements: required
    architecture: required
    design: skipped
    infrastructure: required
    qa: required
    runtime: required
    release: required
hard_gates:
  - lane: bootstrap
    before: runtime
    requires: infrastructure-auditor
    verdict: approved
""",
            encoding="utf-8",
        )
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertTrue(any("hard_gate violated" in e and "runtime-generator" in e for e in errors))

    def test_bootstrap_slug_convention(self) -> None:
        epic = "wrong-slug"
        self._write_state(epic, status="executing", lane="bootstrap")
        self._write_events(epic, "")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertTrue(any("platform-bootstrap" in e for e in errors))

    def test_bootstrap_slug_waived_via_lane_escalated(self) -> None:
        epic = "legacy-bootstrap"
        self._write_state(epic, status="planned", lane="bootstrap")
        self._write_events(
            epic,
            "2026-01-01T00:00:00Z | lane_escalated | from=standard to=bootstrap | reason=re-use\n",
        )
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertFalse(any("platform-bootstrap" in e for e in errors))

    def test_shared_slug_excluded_from_diff(self) -> None:
        import subprocess

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs/process").mkdir(parents=True)
            (root / "docs/process/config.yaml").write_text("lanes:\n  standard: {}\n", encoding="utf-8")
            (root / "docs/epic/shared").mkdir(parents=True)
            (root / "docs/epic/shared/foo.md").write_text("x", encoding="utf-8")
            subprocess.run(["git", "init"], cwd=root, capture_output=True, check=True)
            subprocess.run(["git", "add", "."], cwd=root, capture_output=True, check=True)
            subprocess.run(
                ["git", "commit", "-m", "init", "--author", "t <t@example.com>"],
                cwd=root,
                capture_output=True,
                check=True,
                env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@e.com", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@e.com"},
            )
            epics = vpa.epics_from_diff("HEAD", root)
            self.assertEqual(epics, set())

    def test_is_epic_slug_rejects_shared(self) -> None:
        self.assertFalse(vpa.is_epic_slug("shared"))
        self.assertFalse(vpa.is_epic_slug("archive"))
        self.assertTrue(vpa.is_epic_slug("demo-feature"))

    def test_archive_slug_excluded_from_diff(self) -> None:
        import subprocess

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs/process").mkdir(parents=True)
            (root / "docs/process/config.yaml").write_text("lanes:\n  standard: {}\n", encoding="utf-8")
            (root / "docs/epic/archive/admin-panel/2026-08-12").mkdir(parents=True)
            (root / "docs/epic/archive/admin-panel/2026-08-12/README.md").write_text("x", encoding="utf-8")
            subprocess.run(["git", "init"], cwd=root, capture_output=True, check=True)
            subprocess.run(["git", "add", "."], cwd=root, capture_output=True, check=True)
            subprocess.run(
                ["git", "commit", "-m", "init", "--author", "t <t@example.com>"],
                cwd=root,
                capture_output=True,
                check=True,
                env={
                    "GIT_AUTHOR_NAME": "t",
                    "GIT_AUTHOR_EMAIL": "t@e.com",
                    "GIT_COMMITTER_NAME": "t",
                    "GIT_COMMITTER_EMAIL": "t@e.com",
                },
            )
            epics = vpa.epics_from_diff("HEAD", root)
            self.assertEqual(epics, set())

    def test_audit_notes_required(self) -> None:
        epic = "demo"
        self._write_state(epic, status="blocked")
        self._write_events(
            epic,
            "2026-01-01T00:00:00Z | stage_done | requirements-auditor | verdict=approved\n",
        )
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertTrue(any("audit-notes.md" in e for e in errors))


    def test_infrastructure_required_via_scope_overrides(self) -> None:
        epic = "platform-ci"
        p = self.root / f"docs/epic/{epic}/pipeline"
        p.mkdir(parents=True, exist_ok=True)
        (p / "state.yaml").write_text(
            f"""version: 2
epic: {epic}
lane: critical
status: done
current_stage: release-auditor
owner: pipeline-orchestrator
scope_overrides:
  infrastructure: required
""",
            encoding="utf-8",
        )
        self._write_events(
            epic,
            "2026-01-01T00:00:00Z | stage_done | requirements-auditor | verdict=approved\n"
            "2026-01-01T00:01:00Z | stage_done | architecture-auditor | verdict=approved\n"
            "2026-01-01T00:02:00Z | stage_done | contracts-auditor | verdict=approved\n"
            "2026-01-01T00:03:00Z | stage_done | release-auditor | verdict=approved\n",
        )
        for stage in ("requirements", "architecture", "contracts", "release"):
            d = self.root / f"docs/epic/{epic}/plans/{stage}-auditor"
            d.mkdir(parents=True, exist_ok=True)
            (d / "audit-notes.md").write_text("# ok", encoding="utf-8")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertTrue(any("required stage `infrastructure`" in e for e in errors))

    def _write_notes(self, epic: str, *stages: str) -> None:
        for stage in stages:
            d = self.root / f"docs/epic/{epic}/plans/{stage}-auditor"
            d.mkdir(parents=True, exist_ok=True)
            (d / "audit-notes.md").write_text("# ok", encoding="utf-8")

    def _write_artifact_config(self, *, frontend: str = "required", extra: str = "") -> None:
        (self.root / "docs/process/config.yaml").write_text(
            f"""
version: 1
lanes:
  standard:
    design: required
    frontend: {frontend}
    qa: required
  fast:
    design: optional
    frontend: scope
    qa: required
hard_gates:
  - artifact: visual-verdict
    path: plans/qa-planner/visual-verdict.md
    lanes: [standard, critical]
    unless_stage_skipped: frontend
    when_ui: frontend_in_play
    trigger_role: qa-auditor
    also_trigger_role: visual-qa-reviewer
  - artifact: screen-recipe
    path: plans/design-generator/screen-recipe.md
    unless_stage_skipped: design
    trigger_role: design-auditor
    absorb_draft: plans/frontend-designer-coder/screen-recipe.md
artifact_gates:
  effective_at: "2026-08-27T00:00:00Z"
  waiver_event: artifact_gate_waived
orchestrator_optional_roles:
  - id: visual-qa-reviewer
    artifact: docs/epic/<epic>/plans/qa-planner/visual-verdict.md
    required_lanes: [standard, critical]
verdicts:
  - approved
  - rejected
  - blocked
{extra}
""",
            encoding="utf-8",
        )

    def test_repo_config_optional_role_parity(self) -> None:
        repo = Path(__file__).resolve().parents[2]
        config = vpa.load_config(repo)
        self.assertEqual(vpa.validate_optional_role_artifact_parity(config), [])

    def test_optional_role_parity_fails_without_hard_gate(self) -> None:
        (self.root / "docs/process/config.yaml").write_text(
            """
lanes:
  standard: {}
hard_gates: []
orchestrator_optional_roles:
  - id: visual-qa-reviewer
    artifact: docs/epic/<epic>/plans/qa-planner/visual-verdict.md
    required_lanes: [standard, critical]
""",
            encoding="utf-8",
        )
        config = vpa.load_config(self.root)
        errors = vpa.validate_optional_role_artifact_parity(config)
        self.assertTrue(any("visual-qa-reviewer" in e and "missing from hard_gates" in e for e in errors))

    def test_visual_verdict_required_after_grandfather(self) -> None:
        epic = "ui-new"
        self._write_artifact_config()
        self._write_state(epic, status="done")
        self._write_events(
            epic,
            "2026-08-28T00:00:00Z | stage_done | design-auditor | verdict=approved\n"
            "2026-08-28T00:01:00Z | stage_done | frontend-auditor | verdict=approved\n"
            "2026-08-28T00:02:00Z | stage_done | qa-auditor | verdict=approved\n",
        )
        self._write_notes(epic, "design", "frontend", "qa")
        gen = self.root / f"docs/epic/{epic}/plans/design-generator"
        gen.mkdir(parents=True)
        (gen / "screen-recipe.md").write_text("# recipe\n", encoding="utf-8")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertTrue(any("visual-verdict.md" in e for e in errors))

    def test_visual_verdict_grandfathered_before_effective_at(self) -> None:
        epic = "ui-old"
        self._write_artifact_config()
        self._write_state(epic, status="done")
        self._write_events(
            epic,
            "2026-08-24T00:00:00Z | stage_done | design-auditor | verdict=approved\n"
            "2026-08-24T00:01:00Z | stage_done | frontend-auditor | verdict=approved\n"
            "2026-08-24T00:02:00Z | stage_done | qa-auditor | verdict=approved\n",
        )
        self._write_notes(epic, "design", "frontend", "qa")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertFalse(any("visual-verdict.md" in e or "screen-recipe.md" in e for e in errors))

    def test_visual_verdict_present_passes(self) -> None:
        epic = "ui-ok"
        self._write_artifact_config()
        self._write_state(epic, status="done")
        self._write_events(
            epic,
            "2026-08-28T00:00:00Z | stage_done | design-auditor | verdict=approved\n"
            "2026-08-28T00:01:00Z | stage_done | frontend-auditor | verdict=approved\n"
            "2026-08-28T00:02:00Z | stage_done | qa-auditor | verdict=approved\n",
        )
        self._write_notes(epic, "design", "frontend", "qa")
        gen = self.root / f"docs/epic/{epic}/plans/design-generator"
        gen.mkdir(parents=True)
        (gen / "screen-recipe.md").write_text("# recipe\n", encoding="utf-8")
        qa = self.root / f"docs/epic/{epic}/plans/qa-planner"
        qa.mkdir(parents=True)
        (qa / "visual-verdict.md").write_text("# ok\n", encoding="utf-8")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertEqual(errors, [])

    def test_visual_verdict_waived(self) -> None:
        epic = "ui-waive"
        self._write_artifact_config()
        self._write_state(epic, status="done")
        self._write_events(
            epic,
            "2026-08-28T00:00:00Z | stage_done | design-auditor | verdict=approved\n"
            "2026-08-28T00:01:00Z | stage_done | frontend-auditor | verdict=approved\n"
            "2026-08-28T00:02:00Z | stage_done | qa-auditor | verdict=approved\n"
            "2026-08-28T00:03:00Z | artifact_gate_waived | visual-verdict | reason=no-live-routes\n",
        )
        self._write_notes(epic, "design", "frontend", "qa")
        gen = self.root / f"docs/epic/{epic}/plans/design-generator"
        gen.mkdir(parents=True)
        (gen / "screen-recipe.md").write_text("# recipe\n", encoding="utf-8")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertFalse(any("visual-verdict.md" in e for e in errors))

    def test_visual_verdict_skipped_when_frontend_skipped(self) -> None:
        epic = "api-only"
        self._write_artifact_config()
        p = self.root / f"docs/epic/{epic}/pipeline"
        p.mkdir(parents=True, exist_ok=True)
        (p / "state.yaml").write_text(
            f"version: 2\nepic: {epic}\nlane: standard\nstatus: done\n"
            "current_stage: qa-auditor\nowner: pipeline-orchestrator\n"
            "scope_overrides:\n  frontend: skipped\n  design: skipped\n",
            encoding="utf-8",
        )
        self._write_events(
            epic,
            "2026-08-28T00:02:00Z | stage_done | qa-auditor | verdict=approved\n",
        )
        self._write_notes(epic, "qa")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertFalse(any("visual-verdict.md" in e or "screen-recipe.md" in e for e in errors))

    def test_visual_verdict_not_required_when_frontend_scope_undispatched(self) -> None:
        epic = "docs-epic"
        self._write_artifact_config(frontend="scope")
        self._write_state(epic, status="done")
        self._write_events(
            epic,
            "2026-08-28T00:00:00Z | stage_done | design-auditor | verdict=approved\n"
            "2026-08-28T00:02:00Z | stage_done | qa-auditor | verdict=approved\n",
        )
        self._write_notes(epic, "design", "qa")
        gen = self.root / f"docs/epic/{epic}/plans/design-generator"
        gen.mkdir(parents=True)
        (gen / "screen-recipe.md").write_text("# recipe\n", encoding="utf-8")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertFalse(any("visual-verdict.md" in e for e in errors))

    def test_visual_verdict_fast_lane_not_required(self) -> None:
        epic = "fast-ui"
        self._write_artifact_config()
        self._write_state(epic, status="done", lane="fast")
        self._write_events(
            epic,
            "2026-08-28T00:01:00Z | stage_done | frontend-auditor | verdict=approved\n"
            "2026-08-28T00:02:00Z | stage_done | qa-auditor | verdict=approved\n",
        )
        self._write_notes(epic, "frontend", "qa")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertFalse(any("visual-verdict.md" in e for e in errors))

    def test_screen_recipe_required_after_grandfather(self) -> None:
        epic = "ui-recipe"
        self._write_artifact_config()
        self._write_state(epic, status="executing")
        self._write_events(
            epic,
            "2026-08-28T00:00:00Z | stage_done | design-auditor | verdict=approved\n",
        )
        self._write_notes(epic, "design")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertTrue(any("plans/design-generator/screen-recipe.md" in e for e in errors))

    def test_coder_draft_requires_absorb_line(self) -> None:
        epic = "ui-absorb"
        self._write_artifact_config()
        self._write_state(epic, status="executing")
        self._write_events(
            epic,
            "2026-08-28T00:00:00Z | stage_done | design-auditor | verdict=approved\n",
        )
        self._write_notes(epic, "design")
        gen = self.root / f"docs/epic/{epic}/plans/design-generator"
        gen.mkdir(parents=True)
        (gen / "screen-recipe.md").write_text("# recipe without absorb note\n", encoding="utf-8")
        draft = self.root / f"docs/epic/{epic}/plans/frontend-designer-coder"
        draft.mkdir(parents=True)
        (draft / "screen-recipe.md").write_text("# coder draft\n", encoding="utf-8")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertTrue(any("absorb" in e for e in errors))

    def test_waiver_event_token_read_from_yaml(self) -> None:
        epic = "ui-custom-waive"
        (self.root / "docs/process/config.yaml").write_text(
            """
version: 1
lanes:
  standard:
    design: required
    frontend: required
    qa: required
hard_gates:
  - artifact: visual-verdict
    path: plans/qa-planner/visual-verdict.md
    lanes: [standard, critical]
    unless_stage_skipped: frontend
    when_ui: frontend_in_play
    trigger_role: qa-auditor
    also_trigger_role: visual-qa-reviewer
  - artifact: screen-recipe
    path: plans/design-generator/screen-recipe.md
    unless_stage_skipped: design
    trigger_role: design-auditor
artifact_gates:
  effective_at: "2026-08-27T00:00:00Z"
  waiver_event: custom_gate_waived
verdicts:
  - approved
  - rejected
  - blocked
""",
            encoding="utf-8",
        )
        self._write_state(epic, status="done")
        self._write_events(
            epic,
            "2026-08-28T00:00:00Z | stage_done | design-auditor | verdict=approved\n"
            "2026-08-28T00:01:00Z | stage_done | frontend-auditor | verdict=approved\n"
            "2026-08-28T00:02:00Z | stage_done | qa-auditor | verdict=approved\n"
            "2026-08-28T00:03:00Z | custom_gate_waived | visual-verdict | reason=no-live-routes\n",
        )
        self._write_notes(epic, "design", "frontend", "qa")
        gen = self.root / f"docs/epic/{epic}/plans/design-generator"
        gen.mkdir(parents=True)
        (gen / "screen-recipe.md").write_text("# recipe\n", encoding="utf-8")
        config = vpa.load_config(self.root)
        self.assertEqual(vpa.artifact_gates_waiver_event(config), "custom_gate_waived")
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertFalse(any("visual-verdict.md" in e for e in errors))

    def test_waiver_event_default_token_ignored_when_yaml_differs(self) -> None:
        epic = "ui-stale-waive"
        (self.root / "docs/process/config.yaml").write_text(
            """
version: 1
lanes:
  standard:
    design: required
    frontend: required
    qa: required
hard_gates:
  - artifact: visual-verdict
    path: plans/qa-planner/visual-verdict.md
    lanes: [standard, critical]
    unless_stage_skipped: frontend
    when_ui: frontend_in_play
    trigger_role: qa-auditor
    also_trigger_role: visual-qa-reviewer
  - artifact: screen-recipe
    path: plans/design-generator/screen-recipe.md
    unless_stage_skipped: design
    trigger_role: design-auditor
artifact_gates:
  effective_at: "2026-08-27T00:00:00Z"
  waiver_event: custom_gate_waived
verdicts:
  - approved
  - rejected
  - blocked
""",
            encoding="utf-8",
        )
        self._write_state(epic, status="done")
        self._write_events(
            epic,
            "2026-08-28T00:00:00Z | stage_done | design-auditor | verdict=approved\n"
            "2026-08-28T00:01:00Z | stage_done | frontend-auditor | verdict=approved\n"
            "2026-08-28T00:02:00Z | stage_done | qa-auditor | verdict=approved\n"
            "2026-08-28T00:03:00Z | artifact_gate_waived | visual-verdict | reason=stale-token\n",
        )
        self._write_notes(epic, "design", "frontend", "qa")
        gen = self.root / f"docs/epic/{epic}/plans/design-generator"
        gen.mkdir(parents=True)
        (gen / "screen-recipe.md").write_text("# recipe\n", encoding="utf-8")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertTrue(any("visual-verdict.md" in e for e in errors))

    def test_repo_config_waiver_event_matches_yaml(self) -> None:
        repo = Path(__file__).resolve().parents[2]
        config = vpa.load_config(repo)
        self.assertEqual(vpa.artifact_gates_waiver_event(config), "artifact_gate_waived")
        block = config.get("artifact_gates") or {}
        self.assertEqual(block.get("waiver_event"), "artifact_gate_waived")

    def test_coder_draft_absorbed_passes(self) -> None:
        epic = "ui-recipe-ok"
        self._write_artifact_config()
        self._write_state(epic, status="executing")
        self._write_events(
            epic,
            "2026-08-28T00:00:00Z | stage_done | design-auditor | verdict=approved\n",
        )
        self._write_notes(epic, "design")
        gen = self.root / f"docs/epic/{epic}/plans/design-generator"
        gen.mkdir(parents=True)
        (gen / "screen-recipe.md").write_text(
            "Absorbed: plans/frontend-designer-coder/screen-recipe.md on 2026-08-28\n",
            encoding="utf-8",
        )
        draft = self.root / f"docs/epic/{epic}/plans/frontend-designer-coder"
        draft.mkdir(parents=True)
        (draft / "screen-recipe.md").write_text("# coder draft\n", encoding="utf-8")
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertFalse(any("must record absorb" in e for e in errors))

    def test_status_alias_awaiting_po_eye_is_awaiting_approval(self) -> None:
        epic = "alias-status"
        p = self.root / f"docs/epic/{epic}/pipeline"
        p.mkdir(parents=True, exist_ok=True)
        (p / "state.yaml").write_text(
            f"version: 2\nepic: {epic}\nlane: standard\nstatus: awaiting_po_eye\n"
            "current_stage: release\nowner: pipeline-orchestrator\n",
            encoding="utf-8",
        )
        self._write_events(
            epic,
            "2026-01-01T00:00:00Z | stage_done | intake-auditor | verdict=approved\n"
            "2026-01-01T00:01:00Z | stage_done | requirements-auditor | verdict=approved\n"
            "2026-01-01T00:02:00Z | stage_done | architecture-auditor | verdict=approved\n"
            "2026-01-01T00:03:00Z | stage_done | contracts-auditor | verdict=approved\n"
            "2026-01-01T00:04:00Z | stage_done | qa-auditor | verdict=approved\n"
            "2026-01-01T00:05:00Z | stage_done | release-auditor | verdict=approved\n",
        )
        self._write_notes(
            epic, "intake", "requirements", "architecture", "contracts", "qa", "release",
        )
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertEqual(errors, [])

    def test_browser_smoke_scope_flag_is_not_a_required_stage(self) -> None:
        epic = "flag-smoke"
        p = self.root / f"docs/epic/{epic}/pipeline"
        p.mkdir(parents=True, exist_ok=True)
        (p / "state.yaml").write_text(
            f"version: 2\nepic: {epic}\nlane: standard\nstatus: executing\n"
            "current_stage: qa\nowner: pipeline-orchestrator\n"
            "scope_overrides:\n  browser_smoke: required\n  frontend: skipped\n",
            encoding="utf-8",
        )
        self._write_events(
            epic,
            "2026-01-01T00:00:00Z | stage_done | intake-auditor | verdict=approved\n"
            "2026-01-01T00:01:00Z | stage_done | requirements-auditor | verdict=approved\n"
            "2026-01-01T00:02:00Z | stage_done | architecture-auditor | verdict=approved\n"
            "2026-01-01T00:03:00Z | stage_done | contracts-auditor | verdict=approved\n"
            "2026-01-01T00:04:00Z | stage_done | qa-auditor | verdict=approved\n"
            "2026-01-01T00:05:00Z | stage_done | release-auditor | verdict=approved\n",
        )
        self._write_notes(
            epic, "intake", "requirements", "architecture", "contracts", "qa", "release",
        )
        config = vpa.load_config(self.root)
        errors = vpa.validate_epic(self.root, epic, config)
        self.assertFalse(any("browser_smoke" in e for e in errors))
        self.assertEqual(errors, [])

    def test_verdict_alias_approved_out_of_scope(self) -> None:
        self.assertEqual(
            vpa.normalize_verdict("approved_out_of_scope"),
            "approved",
        )
        self.assertEqual(vpa.normalize_status("in_progress"), "executing")
        self.assertEqual(vpa.normalize_status("ready_po_eye"), "awaiting_approval")


class RealConfigGatesTest(unittest.TestCase):
    """Hard gates of the shipped docs/process/config.yaml (acceptance before release, lane-scoped gates)."""

    def setUp(self) -> None:
        self.config = vpa.load_config(Path(__file__).resolve().parents[2])

    def gate_errors(self, lane: str, lines: list[str], lane_map: dict | None = None) -> list[str]:
        errors: list[str] = []
        lm = dict((self.config.get("lanes") or {})[lane])
        lm.update(lane_map or {})
        text = "\n".join(f"2026-01-01T00:00:0{i}Z | {ln}" for i, ln in enumerate(lines)) + "\n"
        vpa.validate_hard_gates("e1", lane, text, self.config, "executing", lm, errors)
        return errors

    def test_release_before_acceptance_is_violation(self) -> None:
        errs = self.gate_errors("standard", ["stage_enter | release-planner | lane=standard"])
        self.assertTrue(any("acceptance-auditor" in e for e in errs), errs)

    def test_release_after_acceptance_ok(self) -> None:
        errs = self.gate_errors("standard", [
            "stage_done | acceptance-auditor | verdict=approved",
            "stage_enter | release-planner | lane=standard",
        ])
        self.assertFalse(any("acceptance-auditor" in e for e in errs), errs)

    def test_acceptance_skipped_lifts_release_gate(self) -> None:
        errs = self.gate_errors("fast", ["stage_enter | release-planner | lane=fast"], {"acceptance": "skipped"})
        self.assertFalse(any("acceptance-auditor" in e for e in errs), errs)

    def test_early_acceptance_planner_has_no_gate(self) -> None:
        errs = self.gate_errors("standard", [
            "stage_done | requirements-auditor | verdict=approved",
            "stage_enter | acceptance-planner | lane=standard",
        ])
        self.assertEqual(errs, [])

    def test_backend_requires_contracts_on_standard(self) -> None:
        errs = self.gate_errors("standard", ["stage_enter | backend-planner | lane=standard"])
        self.assertTrue(any("contracts-auditor" in e for e in errs), errs)

    def test_lane_list_gate_not_applied_to_bootstrap(self) -> None:
        errs = self.gate_errors("bootstrap", [
            "stage_done | infrastructure-auditor | verdict=approved",
            "stage_done | architecture-auditor | verdict=approved",
            "stage_enter | backend-planner | lane=bootstrap",
        ])
        self.assertFalse(any("contracts-auditor" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
