#!/usr/bin/env python3
"""Unit tests for validate-requirements-coverage.py, validate-acceptance.py, src-inventory.py."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, REPO / "scripts/ci" / file)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


rc = load("vrc_test", "validate-requirements-coverage.py")
acc = load("vac_test", "validate-acceptance.py")
inv = load("srci_test", "src-inventory.py")

REQ = """# Requirements
- FR-1.1 Фильтр скрывает снятые позиции.
- FR-1.2 Колонки: Дата, Сумма, Статус.
- NFR-1 Ответ поиска < 300 мс.
- Ссылка на родителя FR-9.9 <!-- coverage-ignore: parent epic -->
"""

MATRIX = """version: 1
epic: e1
entries:
  - fr: FR-1.1
    tier: P0
    tests:
      - id: SM-E1-01
        layer: smoke
        tags: {epic: e1, tier: P0, delta: none}
  - fr: FR-1.2
    tier: P2
    tests: []
  - nfr: NFR-1
    tier: P1
    waiver: "NFR bench in nfr-matrix"
"""

CHECKLIST = """| ACC-ID | Req IDs | Priority | Criterion | How verified | Tests |
| --- | --- | --- | --- | --- | --- |
| ACC-001 | FR-1.1, SRC-001 | P0 | «Фильтр скрывает снятые с продажи позиции» | Playwright | SM-E1-01 |
| ACC-002 | FR-1.2 | P1 | «Колонки: Дата, Сумма, Статус — в этом порядке» | PHPUnit | IT-E1-02 |
| ACC-003 | NFR-1 | P2 | «Ответ поиска быстрее 300 мс на 1 RPS» | bench | — |
"""

REPORT = """| ACC-ID | Status | Result | Gap | Evidence |
| --- | --- | --- | --- | --- |
| ACC-001 | implemented | скрывает | — | `SM-E1-01` pass, `docs/epic/e1/evidence/a1.png` |
| ACC-002 | partial | порядок другой | Сумма/Статус переставлены; PO: Q-007 | commit 3f9c2ab |
| ACC-003 | not_verified | — | нет стенда для бенча | — |
"""


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.epic = self.root / "docs/epic/e1"
        (self.epic / "traceability").mkdir(parents=True)
        (self.epic / "evidence").mkdir(parents=True)
        (self.epic / "evidence/a1.png").write_bytes(b"png")
        self.write("REQUIREMENTS.md", REQ)
        self.write("traceability/traceability-matrix.yaml", MATRIX)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, rel: str, text: str) -> None:
        p = self.epic / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(text), encoding="utf-8")


class CoverageTest(Base):
    def errs(self, stage: str) -> list[str]:
        return rc.validate(self.epic, stage)[1]

    def test_requirements_stage_ok(self) -> None:
        self.assertEqual(self.errs("requirements"), [])

    def test_missing_requirement_in_matrix(self) -> None:
        self.write("REQUIREMENTS.md", REQ + "- FR-1.3 Сортировка по дате по умолчанию.\n")
        self.assertTrue(any(e.startswith("RC2") and "FR-1.3" in e for e in self.errs("requirements")))

    def test_ignore_marker(self) -> None:
        self.assertFalse(any("FR-9.9" in e for e in self.errs("requirements")))

    def test_small_requirement_without_tests_fails_at_qa(self) -> None:
        errs = self.errs("qa")
        self.assertTrue(any(e.startswith("RC3") and "FR-1.2" in e and "P2" in e for e in errs), errs)

    def test_phantom_in_matrix(self) -> None:
        self.write("traceability/traceability-matrix.yaml", MATRIX + "  - fr: FR-7.7\n    tier: P1\n    waiver: x\n")
        self.assertTrue(any(e.startswith("RC6") and "FR-7.7" in e for e in self.errs("requirements")))

    def test_source_inventory_mapping(self) -> None:
        self.write("traceability/source-inventory.md", """| SRC-ID | Quote | Source | Maps to |
        | --- | --- | --- | --- |
        | SRC-001 | Фильтр скрывает снятые позиции | tz.md | FR-1.1 |
        | SRC-002 | Экспорт в PDF когда-нибудь потом | tz.md | out-of-scope: следующий релиз |
        | SRC-003 | Цвет кнопки как у партнёра | tz.md | Q-004 |
        | SRC-004 | Показывать остаток на складе | tz.md | — |
        | SRC-005 | Что-то про FR-5.5 | tz.md | FR-5.5 |
        | SRC-006 | Без причины | tz.md | out-of-scope |
        """)
        errs = [e for e in self.errs("requirements") if e.startswith("RC1")]
        self.assertEqual(len(errs), 3, errs)
        self.assertTrue(any("SRC-004" in e for e in errs))
        self.assertTrue(any("FR-5.5" in e for e in errs))
        self.assertTrue(any("SRC-006" in e for e in errs))

    def test_acceptance_plan_requires_checklist(self) -> None:
        self.assertTrue(any(e.startswith("RC4") for e in self.errs("acceptance-plan")))
        self.write("plans/acceptance-planner/acceptance-checklist.md", CHECKLIST)
        self.assertEqual(self.errs("acceptance-plan"), [])

    def test_checklist_missing_requirement_and_phantom(self) -> None:
        cl = CHECKLIST.replace("| ACC-002 | FR-1.2 |", "| ACC-002 | FR-4.4 |")
        self.write("plans/acceptance-planner/acceptance-checklist.md", cl)
        errs = self.errs("acceptance-plan")
        self.assertTrue(any(e.startswith("RC4") and "FR-1.2" in e for e in errs), errs)
        self.assertTrue(any(e.startswith("RC5") and "FR-4.4" in e for e in errs), errs)

    def test_stage_inferred_from_events(self) -> None:
        self.write("pipeline/events.log", "2026-01-01T00:00:00Z | stage_done | qa-auditor | verdict=approved\n")
        stage, errs = rc.validate(self.epic)
        self.assertEqual(stage, "qa")
        self.assertTrue(any(e.startswith("RC3") for e in errs))

    def test_draft_epic_skipped_in_auto_mode(self) -> None:
        self.write("traceability/traceability-matrix.yaml", "version: 1\nepic: e1\nentries: []\n")
        self.assertEqual(rc.validate(self.epic), ("draft", []))

    def test_cli(self) -> None:
        self.assertEqual(rc.main(["--epic", "e1", "--stage", "requirements", "--root", str(self.root)]), 0)
        self.assertEqual(rc.main(["--epic", "e1", "--stage", "qa", "--root", str(self.root)]), 1)


class AcceptanceTest(Base):
    def setUp(self) -> None:
        super().setUp()
        self.write("plans/acceptance-planner/acceptance-checklist.md", CHECKLIST)

    def errs(self, report: str | None = REPORT) -> list[str]:
        if report is not None:
            self.write("plans/acceptance-generator/acceptance-report.md", report)
        return acc.validate(self.epic, self.root)

    def test_good_report_ok(self) -> None:
        self.assertEqual(self.errs(), [])

    def test_p0_not_verified_fails(self) -> None:
        bad = REPORT.replace("| ACC-001 | implemented | скрывает | — |", "| ACC-001 | not_verified | — | стенд упал |")
        self.assertTrue(any(e.startswith("AC5") and "ACC-001" in e for e in self.errs(bad)))

    def test_p0_partial_needs_po_ref(self) -> None:
        cl = CHECKLIST.replace("| ACC-002 | FR-1.2 | P1 |", "| ACC-002 | FR-1.2 | P0 |")
        self.write("plans/acceptance-planner/acceptance-checklist.md", cl)
        self.assertEqual([e for e in self.errs() if e.startswith("AC5")], [])
        no_ref = REPORT.replace("Сумма/Статус переставлены; PO: Q-007", "Сумма/Статус переставлены")
        self.assertTrue(any(e.startswith("AC5") and "ACC-002" in e for e in self.errs(no_ref)))

    def test_missing_row_and_unknown_row(self) -> None:
        bad = REPORT.replace("| ACC-003 |", "| ACC-009 |")
        errs = self.errs(bad)
        self.assertTrue(any("ACC-003" in e and e.startswith("AC2") for e in errs), errs)
        self.assertTrue(any("ACC-009" in e and e.startswith("AC2") for e in errs), errs)

    def test_evidence_must_resolve(self) -> None:
        bad = REPORT.replace("`SM-E1-01` pass, `docs/epic/e1/evidence/a1.png`", "проверено на стенде")
        self.assertTrue(any(e.startswith("AC4") and "ACC-001" in e for e in self.errs(bad)))
        bad2 = REPORT.replace("docs/epic/e1/evidence/a1.png", "docs/epic/e1/evidence/missing.png")
        self.assertTrue(any("missing.png" in e for e in self.errs(bad2)))

    def test_status_and_gap_rules(self) -> None:
        bad = REPORT.replace("| ACC-003 | not_verified | — | нет стенда для бенча | — |", "| ACC-003 | maybe | — | — | — |")
        self.assertTrue(any(e.startswith("AC3") for e in self.errs(bad)))
        bad2 = REPORT.replace("нет стенда для бенча", "—")
        self.assertTrue(any(e.startswith("AC6") for e in self.errs(bad2)))

    def test_checklist_shape(self) -> None:
        self.write("plans/acceptance-planner/acceptance-checklist.md",
                   CHECKLIST.replace("| P2 | «Ответ поиска быстрее 300 мс на 1 RPS» |", "| high | «кратко» |"))
        errs = acc.validate(self.epic, self.root, plan_only=True)
        self.assertTrue(any("Priority" in e for e in errs))
        self.assertTrue(any("Criterion" in e for e in errs))

    def test_report_required_once_generator_ran(self) -> None:
        self.write("pipeline/events.log", "2026-01-01T00:00:00Z | stage_enter | acceptance-generator | lane=standard\n")
        self.assertTrue(any("нет plans/acceptance-generator" in e for e in self.errs(None)))

    def test_remarks_registry(self) -> None:
        self.write("plans/acceptance-generator/customer-remarks-registry.md", """| REM-ID | Source | Remark | Status | Owner | Ref |
        | --- | --- | --- | --- | --- | --- |
        | REM-001 | PO | ок | closed | fe | ACC-001 |
        | REM-002 | PO | открыто | open | — | — |
        | REM-003 | PO | перенесено | carried | be | — |
        """)
        errs = [e for e in self.errs() if e.startswith("AC7")]
        self.assertEqual(len(errs), 2, errs)


class SrcInventoryTest(unittest.TestCase):
    def test_split_and_preserve_mapping(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            src = root / "tz.md"
            out = root / "inv.md"
            src.write_text("# ТЗ\n\n- Фильтр скрывает снятые с продажи позиции.\n- Колонки: Дата, Сумма, Статус.\n\n"
                           "Поиск отвечает быстрее 300 мс. Экспорт выполняется в формате CSV.\n", encoding="utf-8")
            self.assertEqual(inv.main(["--source", str(src), "--out", str(out)]), 0)
            rows = inv.read_existing(out)
            self.assertEqual([r[0] for r in rows], ["SRC-001", "SRC-002", "SRC-003", "SRC-004"])
            out.write_text(out.read_text(encoding="utf-8").replace(
                "| Фильтр скрывает снятые с продажи позиции. | " + str(src) + " | — |",
                "| Фильтр скрывает снятые с продажи позиции. | " + str(src) + " | FR-1.1 |"), encoding="utf-8")
            src.write_text(src.read_text(encoding="utf-8").replace("- Колонки: Дата, Сумма, Статус.\n", "") +
                           "- Сортировка по дате по умолчанию.\n", encoding="utf-8")
            self.assertEqual(inv.main(["--source", str(src), "--out", str(out), "--check"]), 1)
            inv.main(["--source", str(src), "--out", str(out)])
            rows = {r[0]: r for r in inv.read_existing(out)}
            self.assertEqual(rows["SRC-001"][3], "FR-1.1")
            self.assertTrue(rows["SRC-002"][3].startswith("removed-from-source"))
            self.assertIn("SRC-005", rows)


if __name__ == "__main__":
    unittest.main()
