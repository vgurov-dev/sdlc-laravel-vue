#!/usr/bin/env python3
"""Unit tests for validate-process-kit.py (stdlib only)."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "validate_process_kit",
    Path(__file__).with_name("validate-process-kit.py"),
)
assert _SPEC and _SPEC.loader
vpk = importlib.util.module_from_spec(_SPEC)
sys.modules["validate_process_kit"] = vpk
_SPEC.loader.exec_module(vpk)


class ValidateProcessKitTest(unittest.TestCase):
    def test_live_repo_kit_complete(self) -> None:
        root = Path(__file__).resolve().parents[2]
        errors = vpk.validate_layer1(root)
        self.assertEqual(errors, [], msg="\n".join(errors))

    def test_live_repo_cursor_integrity(self) -> None:
        root = Path(__file__).resolve().parents[2]
        errors = vpk.validate_cursor_integrity(root)
        self.assertEqual(errors, [], msg="\n".join(errors))

    def test_broken_skill_reference_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".cursor/skills/a").mkdir(parents=True)
            (root / ".cursor/skills/a/SKILL.md").write_text(
                "---\nname: wrong\ndescription: d\n---\nsee `.cursor/skills/nope/SKILL.md`\n", encoding="utf-8"
            )
            errors = vpk.validate_cursor_integrity(root)
            self.assertTrue(any("expected 'a'" in e for e in errors))
            self.assertTrue(any("missing skill" in e for e in errors))

    def test_missing_file_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs/process").mkdir(parents=True)
            (root / "docs/process/config.yaml").write_text("x", encoding="utf-8")
            errors = vpk.validate_layer1(root)
            self.assertTrue(any("missing Layer 1" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
