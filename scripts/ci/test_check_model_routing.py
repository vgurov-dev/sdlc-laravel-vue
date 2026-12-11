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
lanes: {full: {gates: [spec, code, acceptance]}, fast: {merge_planner_generator: true, gates: [code]}}
gates:
  spec: {tier: reasoning, checklists: [a]}
  code: {tier: reasoning, checklists: [b]}
  acceptance: {tier: reasoning, checklists: [c]}
roles: {a-auditor: reasoning, a-generator: coding, b-auditor: reasoning, c-auditor: reasoning}
"""


class ModelRoutingTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "docs/process").mkdir(parents=True)
        (self.root / ".cursor/agents").mkdir(parents=True)
        (self.root / "docs/process/model-routing.yaml").write_text(CFG, encoding="utf-8")
        self.agent("a-auditor", "model: inherit\n")
        self.agent("a-generator", "")
        self.agent("b-auditor", "model: inherit\n")
        self.agent("c-auditor", "model: inherit\n")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def agent(self, name: str, model_line: str) -> Path:
        p = self.root / f".cursor/agents/{name}.md"
        p.write_text(f"---\nname: {name}\n{model_line}description: x\n---\n\nbody\n", encoding="utf-8")
        return p

    def test_detects_and_applies(self) -> None:
        errs = cmr.check(self.root)
        self.assertEqual(len(errs), 1)
        self.assertIn("a-generator", errs[0])
        self.assertEqual(cmr.check(self.root, apply=True), [])
        text = (self.root / ".cursor/agents/a-generator.md").read_text(encoding="utf-8")
        self.assertIn("name: a-generator\nmodel: composer-2.5[fast=false]\n", text)
        self.assertTrue(text.endswith("body\n"))
        self.assertEqual(cmr.check(self.root), [])

    def test_unmapped_agent_and_missing_agent(self) -> None:
        self.agent("b-planner", "model: inherit\n")
        (self.root / ".cursor/agents/a-auditor.md").unlink()
        errs = cmr.check(self.root, apply=True)
        self.assertTrue(any("b-planner" in e and "без роли" in e for e in errs))
        self.assertTrue(any("a-auditor" in e and "нет .cursor/agents" in e for e in errs))

    def test_bad_tier_values(self) -> None:
        (self.root / "docs/process/model-routing.yaml").write_text(
            "version: 2\ntiers: {reasoning: 'gpt 5', coding: x, fast: x, local: x}\ndefault_tier: coding\n"
            "roles: {a-auditor: reasoning, a-generator: turbo}\n", encoding="utf-8")
        errs = cmr.check(self.root)
        self.assertTrue(any("недопустимое" in e for e in errs))
        self.assertTrue(any("turbo" in e for e in errs))
        self.assertTrue(any("gates" in e for e in errs))

    def test_schema_rules(self) -> None:
        cfg = (self.root / "docs/process/model-routing.yaml").read_text(encoding="utf-8")
        cfg = cfg.replace("checklists: [b]", "checklists: [zzz, a]").replace("fast: {merge_planner_generator: true, gates: [code]}", "fast: {gates: [spec]}")
        (self.root / "docs/process/model-routing.yaml").write_text(cfg.replace("version: 2", "version: 1"), encoding="utf-8")
        errs = cmr.check(self.root)
        self.assertTrue(any("version" in e for e in errs))
        self.assertTrue(any("zzz" in e for e in errs))
        self.assertTrue(any("нескольких гейтах" in e for e in errs))
        self.assertTrue(any("lane fast" in e and "code" in e for e in errs))

    def test_repo_is_consistent(self) -> None:
        self.assertEqual(cmr.check(REPO), [])


if __name__ == "__main__":
    unittest.main()
