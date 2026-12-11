#!/usr/bin/env python3
"""Unit tests for validate-verdicts.py (stdlib unittest)."""

from __future__ import annotations

import copy
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
spec = importlib.util.spec_from_file_location("vv", HERE / "validate-verdicts.py")
vv = importlib.util.module_from_spec(spec)
sys.modules["vv"] = vv
spec.loader.exec_module(vv)

ROUTING = vv.load_routing(REPO)


def entry(gate: str, verdict: str = "approved", **kw) -> dict:
    e = {"gate": gate, "verdict": verdict, "sha": "abc1234",
         "checklists": list((ROUTING["gates"].get(gate) or {}).get("checklists") or []), "findings": [], "not_checked": []}
    e.update(kw)
    return e


FINDING = {"id": "F-1", "severity": "P1", "req": "ORD-REQ-1", "where": "app/X.php:1", "what": "w", "fix": "f"}


def doc(*entries: dict, lane: str = "standard", ui: bool = False) -> dict:
    return {"version": 1, "increment": "001-x", "lane": lane, "ui": ui, "gates": list(entries)}


class ValidateVerdictsTest(unittest.TestCase):
    def errs(self, d: dict) -> list[str]:
        return vv.validate_doc(d, ROUTING)

    def assertRule(self, d: dict, rule: str) -> None:
        errs = self.errs(d)
        self.assertTrue(any(rule in e for e in errs), errs)

    def test_valid_full_lane(self) -> None:
        self.assertEqual(self.errs(doc(entry("spec"), entry("code"), entry("acceptance"))), [])

    def test_template_is_valid(self) -> None:
        d = yaml.safe_load((REPO / "docs/templates/module/increments/001/verdicts.yaml").read_text(encoding="utf-8"))
        self.assertEqual(self.errs(d), [])

    def test_header_rules(self) -> None:
        self.assertRule({"version": 2, "lane": "x", "gates": []}, "V1 version")
        self.assertRule({"version": 1, "lane": "x", "gates": [entry("code")]}, "V1 lane")
        self.assertRule({"version": 1, "lane": "standard", "gates": []}, "V1 gates")
        self.assertRule([], "V1 корень")

    def test_gate_verdict_sha(self) -> None:
        self.assertRule(doc(entry("release")), "V2 gate")
        self.assertRule(doc(entry("code", "ok")), "V2 verdict")
        self.assertRule(doc(entry("code", sha="HEAD")), "V2 sha")

    def test_checklists(self) -> None:
        self.assertRule(doc(entry("code", checklists=["backend"])), "V3 approved без")
        self.assertRule(doc(entry("code", checklists=["backend", "frontend", "infrastructure", "qa", "design"])), "V3 чек-листы не")
        rej = entry("code", "rejected", checklists=["backend"], findings=[FINDING])
        self.assertEqual(self.errs(doc(rej)), [])

    def test_findings_fields_and_dups(self) -> None:
        bad = dict(FINDING, fix="", severity="high")
        self.assertRule(doc(entry("code", "rejected", findings=[bad])), "нет поля fix")
        self.assertRule(doc(entry("code", "rejected", findings=[bad])), "severity")
        self.assertRule(doc(entry("code", "rejected", findings=[FINDING, FINDING])), "дубликат")

    def test_verdict_consistency(self) -> None:
        self.assertRule(doc(entry("code", findings=[FINDING])), "V5 approved")
        self.assertRule(doc(entry("code", "blocked")), "V5 blocked без")
        minor = dict(FINDING, severity="P3")
        self.assertEqual(self.errs(doc(entry("code", findings=[minor]))), [])

    def test_not_checked(self) -> None:
        e = entry("code")
        del e["not_checked"]
        self.assertRule(doc(e), "V6 not_checked")
        self.assertRule(doc(entry("code", not_checked=["P0: авторизация не проверена"])), "V6 approved при P0")

    def test_inputs_no_prose(self) -> None:
        self.assertRule(doc(entry("code", inputs=["git_diff", "backend-report.md"])), "V7")
        self.assertEqual(self.errs(doc(entry("code", inputs=["git_diff", "t0_outputs"]))), [])

    def test_visual_required_on_ui(self) -> None:
        self.assertRule(doc(entry("acceptance"), ui=True), "V8")
        ok = entry("acceptance", visual={"verdict": "approved", "artifact": "ci://visual-verdict"})
        self.assertEqual(self.errs(doc(ok, ui=True)), [])

    def test_release_ready(self) -> None:
        full = doc(entry("spec"), entry("code", "rejected", findings=[FINDING]), entry("code"), entry("acceptance"))
        self.assertEqual(vv.release_ready(full, ROUTING, "abc1234def"), [])
        self.assertTrue(any("проверял" in e for e in vv.release_ready(full, ROUTING, "fff9999")))
        missing = doc(entry("code"))
        self.assertTrue(any("spec" in e for e in vv.release_ready(missing, ROUTING)))
        self.assertEqual(vv.release_ready(doc(entry("code"), lane="fast"), ROUTING), [])
        last_rej = copy.deepcopy(full)
        last_rej["gates"].append(entry("acceptance", "rejected", findings=[FINDING]))
        self.assertTrue(any("acceptance = rejected" in e for e in vv.release_ready(last_rej, ROUTING)))

    def test_cli(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "docs/process").mkdir(parents=True)
            (root / "docs/process/model-routing.yaml").write_text(
                (REPO / "docs/process/model-routing.yaml").read_text(encoding="utf-8"), encoding="utf-8")
            f = root / "docs/modules/m/increments/001-a/verdicts.yaml"
            f.parent.mkdir(parents=True)
            f.write_text(yaml.safe_dump(doc(entry("code"), lane="fast")), encoding="utf-8")
            self.assertEqual(vv.main(["--root", str(root), "--all"]), 0)
            self.assertEqual(vv.main(["--root", str(root), "--release-ready", "--file", str(f)]), 0)
            self.assertEqual(vv.main(["--root", str(root), "--release-ready", "--all", "--file", str(f)]), 2)
            f.write_text(yaml.safe_dump(doc(entry("code", "ok"))), encoding="utf-8")
            self.assertEqual(vv.main(["--root", str(root), "--all"]), 1)
            self.assertEqual(vv.main(["--root", str(root / "nope")]), 0)


if __name__ == "__main__":
    unittest.main()
