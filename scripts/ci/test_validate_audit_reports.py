#!/usr/bin/env python3
"""Unit tests for validate-audit-reports.py (stdlib + PyYAML)."""

from __future__ import annotations

import importlib.util
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
_SPEC = importlib.util.spec_from_file_location("var", REPO / "scripts/ci/validate-audit-reports.py")
assert _SPEC and _SPEC.loader
var = importlib.util.module_from_spec(_SPEC)
sys.modules["var"] = var
_SPEC.loader.exec_module(var)


NOT_CHECKED_NONE = "## Not checked / Unknowns\n\nnone — every checklist item above was executed\n\n"


def good_note(stage: str, verdict: str = "approved", epic: str = "e1", extra: str = "",
              not_checked: str = NOT_CHECKED_NONE) -> str:
    rows = ""
    for rid in var.REQUIRED_IDS.get(stage, []):
        if rid.startswith(var.SCORE_PREFIXES):
            rows += f"| {rid} | 2 | recipe row R1 |\n"
        elif rid.startswith("QAE-"):
            rows += f"| {rid} | field | `git rev-parse HEAD` = abc123 |\n"
        else:
            rows += f"| {rid} | check | pass |\n"
    body_ids = f"## Matrix\n\n| ID | Check | Result |\n| --- | --- | --- |\n{rows}\n" if rows else ""
    finding = "| F-1 | non-blocking | naming nit in `app/Foo.php` | fix later |" if verdict != "approved" else "| — | blocking / non-blocking | — | — |"
    rem = "- [ ] generator: fix `app/Foo.php` naming\n" if verdict != "approved" else "- [ ] …\n"
    return f"""# Audit — `{epic}`

**Role:** `{stage}-auditor`
**Verdict:** `{verdict}`

## Evidence reviewed

| ID | Artifact | Result |
| --- | --- | --- |
| EVD-01 | `docs/epic/{epic}/REQUIREMENTS.md` | pass |

## Checks

- [x] Domain quality gate (see rules.md)
- [x] Handoff `evidence_links` resolve to existing files
- [ ] Security gate — n/a for this stage

Commands run: `docker compose ps`, `php artisan test --compact`

{body_ids}{extra}
{not_checked}## Findings

| ID | Severity | Finding | Disposition |
| --- | --- | --- | --- |
{finding}

## Remediation

{rem}
## Handoff

```yaml
handoff:
  from: "{stage}-auditor"
  to: "pipeline-orchestrator"
  verdict: {verdict}
  input_complete: true
  output_complete: true
  evidence_links:
    - docs/epic/{epic}/REQUIREMENTS.md
  checked_by: "{stage}-auditor"
  checked_at: "2026-01-01T00:00:00Z"
  notes: ""
```
"""


class AuditReportsTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "scripts/ci").mkdir(parents=True)
        (self.root / "docs/process").mkdir(parents=True)
        shutil.copy(REPO / "scripts/ci/validate-pipeline-auditors.py", self.root / "scripts/ci/")
        shutil.copy(REPO / "docs/process/config.yaml", self.root / "docs/process/")
        epic = self.root / "docs/epic/e1"
        (epic / "pipeline").mkdir(parents=True)
        (epic / "REQUIREMENTS.md").write_text("# r\n", encoding="utf-8")
        self.vpa = var.load_vpa(self.root)
        self.epic = epic

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def check(self, text: str, stage: str = "requirements", verdict: str | None = None) -> list[str]:
        return var.check_notes(text, stage, verdict, self.root, self.epic, self.vpa)

    def has(self, errs: list[str], code: str) -> bool:
        return any(e.startswith(code) for e in errs)

    # ---- positive -------------------------------------------------------------
    def test_valid_notes_pass_for_every_stage(self) -> None:
        for stage in ("requirements", "architecture", "backend", "frontend", "qa", "infrastructure", "design", "runtime"):
            with self.subTest(stage=stage):
                self.assertEqual(self.check(good_note(stage), stage, "approved"), [])

    def test_valid_rejected_note_passes(self) -> None:
        self.assertEqual(self.check(good_note("backend", "rejected"), "backend", "rejected"), [])

    # ---- the real template is not a valid report ------------------------------
    def test_raw_template_is_rejected(self) -> None:
        text = (REPO / "scripts/ci/fixtures/legacy-audit-notes.md").read_text(encoding="utf-8")
        self.assertTrue(self.check(text, "backend", "approved"))

    def test_template_with_only_verdict_set_is_hollow(self) -> None:
        text = (REPO / "scripts/ci/fixtures/legacy-audit-notes.md").read_text(encoding="utf-8")
        text = re.sub(r"^\*\*Verdict:\*\*.*$", "**Verdict:** `approved`", text, flags=re.M)
        errs = self.check(text, "backend", "approved")
        self.assertTrue(self.has(errs, "A2") or self.has(errs, "A3"), errs)
        self.assertTrue(self.has(errs, "A4"), errs)
        self.assertTrue(self.has(errs, "A5"), errs)

    # ---- negative: pass without evidence -------------------------------------------
    def test_no_evidence_rows(self) -> None:
        t = good_note("requirements").replace("| EVD-01 | `docs/epic/e1/REQUIREMENTS.md` | pass |\n", "")
        self.assertTrue(self.has(self.check(t), "A3"))

    def test_evidence_without_file_ref(self) -> None:
        t = good_note("requirements").replace("`docs/epic/e1/REQUIREMENTS.md` | pass", "всё согласовано | pass")
        self.assertTrue(any("без конкретного пути" in e for e in self.check(t)))

    def test_evidence_path_missing_on_disk(self) -> None:
        t = good_note("requirements").replace("docs/epic/e1/REQUIREMENTS.md` | pass", "docs/epic/e1/GHOST.md` | pass")
        self.assertTrue(any("путь не найден" in e for e in self.check(t)))

    def test_evidence_result_not_pass(self) -> None:
        t = good_note("requirements").replace("REQUIREMENTS.md` | pass", "REQUIREMENTS.md` | fail")
        self.assertTrue(self.has(self.check(t), "A3"))

    def test_empty_checks_section(self) -> None:
        t = re.sub(r"## Checks\n\n(?:- .*\n)+", "## Checks\n\n", good_note("requirements"))
        self.assertTrue(self.has(self.check(t), "A4"))

    def test_unchecked_item_without_na(self) -> None:
        t = good_note("requirements").replace("- [ ] Security gate — n/a for this stage", "- [ ] Security gate")
        self.assertTrue(any("не выполнен" in e for e in self.check(t)))

    def test_required_check_items_must_be_ticked(self) -> None:
        t = good_note("requirements").replace("- [x] Domain quality gate", "- [ ] Domain quality gate n/a")
        self.assertTrue(any("Domain quality gate" in e for e in self.check(t)))

    def test_zero_findings_and_no_checklist(self) -> None:
        t = good_note("requirements")
        t = re.sub(r"## Checks\n\n(?:- .*\n)+", "## Checks\n\n", t)
        errs = self.check(t)
        self.assertTrue(self.has(errs, "A6"), errs)

    def test_skipped_required_id_row(self) -> None:
        t = good_note("backend").replace("| SEC-03 | check | pass |\n", "")
        self.assertTrue(any("SEC-03" in e for e in self.check(t, "backend")))

    def test_unscored_id_row(self) -> None:
        t = good_note("infrastructure").replace("| INF-02 | check | pass |", "| INF-02 | check |  |")
        self.assertTrue(any("INF-02" in e and "не оценена" in e for e in self.check(t, "infrastructure")))

    def test_fail_row_in_approved(self) -> None:
        t = good_note("backend").replace("| SEC-01 | check | pass |", "| SEC-01 | check | fail |")
        self.assertTrue(any("SEC-01" in e for e in self.check(t, "backend")))

    def test_ux_zero_score_and_threshold(self) -> None:
        t = good_note("design").replace("| UX-H-01 | 2 |", "| UX-H-01 | 0 |")
        self.assertTrue(any("UX-H-01" in e and "= 0" in e for e in self.check(t, "design")))
        low = good_note("design")
        for i in range(1, 9):
            low = low.replace(f"| UX-H-{i:02d} | 2 |", f"| UX-H-{i:02d} | 1 |")
        # 8×1 + 2×2 = 12 < 70% × 20 = 14
        self.assertTrue(any("70%" in e for e in self.check(low, "design")))

    def test_ux_na_declaration_skips_tables(self) -> None:
        t = good_note("design")
        t = re.sub(r"\| UX-(H|CR)-\d+ \|[^\n]*\n", "", t) + "\nUX-H: n/a — нет P0 UI\n"
        self.assertEqual(self.check(t, "design"), [])

    def test_runtime_stage_needs_command(self) -> None:
        t = good_note("backend").replace("Commands run: `docker compose ps`, `php artisan test --compact`", "Commands run: ok")
        self.assertTrue(self.has(self.check(t, "backend"), "A7"))

    def test_non_runtime_stage_needs_no_command(self) -> None:
        t = good_note("requirements").replace("Commands run: `docker compose ps`, `php artisan test --compact`", "")
        self.assertFalse(self.has(self.check(t), "A7"))

    def test_handoff_incomplete_and_missing_links(self) -> None:
        t = good_note("requirements").replace("output_complete: true", "output_complete: false")
        self.assertTrue(self.has(self.check(t), "A8"))
        t = good_note("requirements").replace("    - docs/epic/e1/REQUIREMENTS.md", "    - docs/epic/e1/NOPE.md")
        self.assertTrue(any("evidence_link не найден" in e for e in self.check(t)))
        t = good_note("requirements")
        t = t[: t.index("## Handoff")]
        self.assertTrue(self.has(self.check(t), "A8"))

    def test_verdict_mismatch_with_events(self) -> None:
        self.assertTrue(any("events.log" in e for e in self.check(good_note("requirements"), verdict="rejected")))

    def test_rejected_without_findings_or_remediation(self) -> None:
        t = good_note("requirements", "rejected").replace("| F-1 | non-blocking | naming nit in `app/Foo.php` | fix later |", "| — | blocking / non-blocking | — | — |")
        self.assertTrue(self.has(self.check(t, verdict="rejected"), "A9"))
        t = good_note("requirements", "rejected").replace("- [ ] generator: fix `app/Foo.php` naming", "- [ ] …")
        self.assertTrue(any("Remediation" in e for e in self.check(t, verdict="rejected")))

    def test_template_verdict_line_unfilled(self) -> None:
        t = good_note("requirements").replace("**Verdict:** `approved`", "**Verdict:** `approved` | `rejected` | `blocked`")
        self.assertTrue(self.has(self.check(t), "A1"))

    # ---- epic driver --------------------------------------------------------------
    def test_validate_epic_end_to_end_and_grandfather(self) -> None:
        notes = self.epic / "plans/requirements-auditor/audit-notes.md"
        notes.parent.mkdir(parents=True)
        notes.write_text("**Verdict:** `approved`\n", encoding="utf-8")
        (self.epic / "pipeline/events.log").write_text(
            "2026-02-01T00:00:00Z | stage_done | requirements-auditor | verdict=approved\n", encoding="utf-8")
        config = self.vpa.load_config(self.root)
        self.assertTrue(var.validate_epic(self.root, "e1", config, self.vpa))
        config["artifact_gates"] = {"effective_at": "2030-01-01T00:00:00Z"}
        self.assertEqual(var.validate_epic(self.root, "e1", config, self.vpa), [])
        config["artifact_gates"] = {"effective_at": "1970-01-01T00:00:00Z"}
        notes.write_text(good_note("requirements"), encoding="utf-8")
        self.assertEqual(var.validate_epic(self.root, "e1", config, self.vpa), [])

    # ---- A10 Not checked / Unknowns -------------------------------------------------------
    def a10(self, not_checked: str) -> list[str]:
        return [e for e in self.check(good_note("backend", not_checked=not_checked), "backend") if e.startswith("A10")]

    def test_a10_missing_section(self) -> None:
        self.assertTrue(self.a10(""))

    def test_a10_empty_table(self) -> None:
        self.assertTrue(self.a10("## Not checked / Unknowns\n\n| Item | Why | Risk |\n| --- | --- | --- |\n| — | — | — |\n\n"))

    def test_a10_explicit_none_ok(self) -> None:
        self.assertEqual(self.a10(NOT_CHECKED_NONE), [])

    def test_a10_listed_p1_ok(self) -> None:
        self.assertEqual(self.a10("## Not checked / Unknowns\n\n| Item | Why | Risk |\n| --- | --- | --- |\n"
                                  "| P1 export CSV encoding | no fixture | low |\n\n"), [])

    def test_a10_unchecked_p0_blocks_approved(self) -> None:
        errs = self.a10("## Not checked / Unknowns\n\n| Item | Why | Risk |\n| --- | --- | --- |\n"
                        "| P0 checkout total | stand down | high |\n\n")
        self.assertTrue(any("P0" in e for e in errs), errs)

    def test_acceptance_requires_aca_rows(self) -> None:
        note = good_note("acceptance").replace("| ACA-03 |", "| XXX-03 |")
        errs = self.check(note, "acceptance")
        self.assertTrue(any("ACA-03" in e for e in errs), errs)

    def test_frontend_requires_uip_rows(self) -> None:
        self.assertEqual([e for e in self.check(good_note("frontend"), "frontend") if e.startswith("A5")], [])
        note = good_note("frontend").replace("| UIP-03 | check | pass |", "| UIP-03 | check | fail |")
        self.assertTrue(any("UIP-03" in e for e in self.check(note, "frontend")))

if __name__ == "__main__":
    unittest.main()
