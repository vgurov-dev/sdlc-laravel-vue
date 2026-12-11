#!/usr/bin/env python3
"""Unit tests for scripts/ci/check-model-routing.py."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("cmr_test", REPO / "scripts/ci/check-model-routing.py")
assert _spec and _spec.loader
cmr = importlib.util.module_from_spec(_spec)
sys.modules["cmr_test"] = cmr
_spec.loader.exec_module(cmr)

CFG = """version: 2
tiers: {reasoning: inherit, coding: "composer-2.5[fast=false]", fast: composer-2.5, local: deepseek-local}
default_tier: coding
lanes: {full: {gates: [spec, code, acceptance]}, fast: {gates: [code]}}
gates:
  spec: {tier: reasoning, agent: a-gate, checklists: [a]}
  code: {tier: reasoning, agent: b-gate, checklists: [b]}
  acceptance: {tier: reasoning, agent: c-gate, checklists: [c]}
roles: {a-gate: reasoning, a-author: coding, b-gate: reasoning, c-gate: reasoning}
"""


class ModelRoutingTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "docs/process").mkdir(parents=True)
        (self.root / ".cursor/agents").mkdir(parents=True)
        (self.root / "docs/process/model-routing.yaml").write_text(CFG, encoding="utf-8")
        self.agent("a-gate", "model: inherit\n", "## Checklist: a\n")
        self.agent("a-author", "")
        self.agent("b-gate", "model: inherit\n", "## Checklist: b\n")
        self.agent("c-gate", "model: inherit\n", "## Checklist: c\n")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def agent(self, name: str, model_line: str, extra: str = "") -> Path:
        p = self.root / f".cursor/agents/{name}.md"
        p.write_text(f"---\nname: {name}\n{model_line}description: x\n---\n\n{extra}body\n", encoding="utf-8")
        return p

    def test_detects_and_applies(self) -> None:
        errs = cmr.check(self.root)
        self.assertEqual(len(errs), 1)
        self.assertIn("a-author", errs[0])
        self.assertEqual(cmr.check(self.root, apply=True), [])
        text = (self.root / ".cursor/agents/a-author.md").read_text(encoding="utf-8")
        self.assertIn("name: a-author\nmodel: composer-2.5[fast=false]\n", text)
        self.assertTrue(text.endswith("body\n"))
        self.assertEqual(cmr.check(self.root), [])

    def test_unmapped_agent_and_missing_agent(self) -> None:
        self.agent("b-extra", "model: inherit\n")
        (self.root / ".cursor/agents/a-gate.md").unlink()
        errs = cmr.check(self.root, apply=True)
        self.assertTrue(any("b-extra" in e and "без роли" in e for e in errs))
        self.assertTrue(any("a-gate" in e and "нет .cursor/agents" in e for e in errs))

    def test_bad_tier_values(self) -> None:
        (self.root / "docs/process/model-routing.yaml").write_text(
            "version: 2\ntiers: {reasoning: 'gpt 5', coding: x, fast: x, local: x}\ndefault_tier: coding\n"
            "roles: {a-gate: reasoning, a-author: turbo}\n", encoding="utf-8")
        errs = cmr.check(self.root)
        self.assertTrue(any("недопустимое" in e for e in errs))
        self.assertTrue(any("turbo" in e for e in errs))
        self.assertTrue(any("gates" in e for e in errs))

    def test_schema_rules(self) -> None:
        cfg = (self.root / "docs/process/model-routing.yaml").read_text(encoding="utf-8")
        cfg = cfg.replace("checklists: [b]", "checklists: [zzz, a]").replace("fast: {gates: [code]}", "fast: {gates: [spec]}")
        (self.root / "docs/process/model-routing.yaml").write_text(cfg.replace("version: 2", "version: 1"), encoding="utf-8")
        errs = cmr.check(self.root)
        self.assertTrue(any("version" in e for e in errs))
        self.assertTrue(any("zzz" in e for e in errs))
        self.assertTrue(any("нескольких гейтах" in e for e in errs))
        self.assertTrue(any("lane fast" in e and "code" in e for e in errs))

    def test_gate_checklist_section_required(self) -> None:
        self.agent("b-gate", "model: inherit\n")
        errs = cmr.check(self.root)
        self.assertTrue(any("Checklist: b" in e for e in errs), errs)

    def test_repo_is_consistent(self) -> None:
        self.assertEqual(cmr.check(REPO), [])


if __name__ == "__main__":
    unittest.main()
