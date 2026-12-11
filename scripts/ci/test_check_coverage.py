#!/usr/bin/env python3
"""Unit tests for scripts/ci/check-coverage.py."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("ccov_test", REPO / "scripts/ci/check-coverage.py")
assert _spec and _spec.loader
cc = importlib.util.module_from_spec(_spec)
sys.modules["ccov_test"] = cc
_spec.loader.exec_module(cc)

CLOVER = """<?xml version="1.0"?>
<coverage><project timestamp="1">
  <file name="/work/src/app/Services/Cart.php">
    <line num="10" type="method" count="1"/>
    <line num="11" type="stmt" count="3"/>
    <line num="12" type="stmt" count="0"/>
    <line num="13" type="stmt" count="1"/>
    <line num="14" type="stmt" count="1"/>
  </file>
  <metrics files="1" statements="4" coveredstatements="3"/>
</project></coverage>
"""

DIFF = """diff --git a/src/app/Services/Cart.php b/src/app/Services/Cart.php
--- a/src/app/Services/Cart.php
+++ b/src/app/Services/Cart.php
@@ -11,0 +12,2 @@
+        $x = 1;
+        return $x;
"""


class CoverageTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)
        self.clover = self.dir / "clover.xml"
        self.clover.write_text(CLOVER, encoding="utf-8")
        self.diff = self.dir / "pr.diff"
        self.diff.write_text(DIFF, encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_total_passes_at_threshold(self) -> None:
        self.assertEqual(cc.main([str(self.clover), "--min", "75"]), 0)

    def test_total_fails_below_threshold(self) -> None:
        self.assertEqual(cc.main([str(self.clover), "--min", "80"]), 1)

    def test_missing_report_is_input_error(self) -> None:
        self.assertEqual(cc.main([str(self.dir / "nope.xml")]), 2)

    def test_parse_diff_lines(self) -> None:
        self.assertEqual(cc.parse_diff(DIFF), {"src/app/Services/Cart.php": {12, 13}})

    def test_diff_coverage_fails_on_uncovered_changed_line(self) -> None:
        rc = cc.main([str(self.clover), "--min", "0", "--diff-file", str(self.diff), "--root", "src", "--diff-min", "80"])
        self.assertEqual(rc, 1)

    def test_diff_coverage_passes_with_lower_threshold_and_writes_summary(self) -> None:
        summary = self.dir / "summary.md"
        rc = cc.main([str(self.clover), "--min", "0", "--diff-file", str(self.diff), "--root", "src",
                      "--diff-min", "50", "--summary", str(summary)])
        self.assertEqual(rc, 0)
        self.assertIn("changed lines | 1/2", summary.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
