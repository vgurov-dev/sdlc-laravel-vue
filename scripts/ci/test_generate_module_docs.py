#!/usr/bin/env python3
"""Unit tests for generate-module-docs.py (stdlib unittest)."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
spec = importlib.util.spec_from_file_location("gmd", HERE / "generate-module-docs.py")
gmd = importlib.util.module_from_spec(spec)
sys.modules["gmd"] = gmd
spec.loader.exec_module(gmd)

SPEC = """version: 1
module: orders
id_prefix: ORD
title: Заказы
summary: Создание и просмотр заказов.
contracts: [contracts/orders.openapi.yaml]
requirements:
  - id: ORD-REQ-001
    title: Создать заказ
    priority: must
    acceptance:
      - {id: ORD-AC-001, text: "Given корзина When оформить Then заказ создан"}
  - id: ORD-REQ-002
    title: Отменить заказ
    priority: must
  - id: ORD-REQ-003
    title: Экспорт CSV
    priority: could
"""

IMPL = """<?php
namespace App\\Orders;
use App\\Support\\Attributes\\Implements;

/** Пример: #[Implements('ORD-REQ-777')] */
#[Implements('ORD-REQ-001')]
final class CreateOrder {
    #[\\App\\Support\\Attributes\\Implements("ORD-REQ-002", 'ORD-REQ-003')]
    public function cancel(): void {}
}
"""

TEST = """<?php
use App\\Support\\Attributes\\Covers;
final class CreateOrderTest {
    #[Covers('ORD-AC-001')]
    public function test_creates(): void {}
    #[Covers('ORD-REQ-999')]
    public function test_ghost(): void {}
}
"""


class GenerateModuleDocsTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "docs/modules/orders").mkdir(parents=True)
        (self.root / "docs/modules/orders/spec.yaml").write_text(SPEC, encoding="utf-8")
        (self.root / "app/Orders").mkdir(parents=True)
        (self.root / "app/Orders/CreateOrder.php").write_text(IMPL, encoding="utf-8")
        (self.root / "tests/Feature").mkdir(parents=True)
        (self.root / "tests/Feature/CreateOrderTest.php").write_text(TEST, encoding="utf-8")
        (self.root / "vendor/x").mkdir(parents=True)
        (self.root / "vendor/x/V.php").write_text("<?php #[Implements('ORD-REQ-002')] class V {}", encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_main(self, *args: str) -> int:
        return gmd.main(["--root", str(self.root), *args])

    def test_scan_attributes(self) -> None:
        refs = gmd.scan(self.root, ["app", "tests", "vendor"])
        self.assertEqual(refs.implements["ORD-REQ-001"], ["app/Orders/CreateOrder.php:6"])
        self.assertEqual(refs.implements["ORD-REQ-002"], ["app/Orders/CreateOrder.php:8"])  # vendor пропущен
        self.assertIn("ORD-REQ-003", refs.implements)
        self.assertNotIn("ORD-REQ-777", refs.implements)  # docblock
        self.assertEqual(refs.covers["ORD-AC-001"], ["tests/Feature/CreateOrderTest.php:4"])

    def test_generate_and_matrix(self) -> None:
        (self.root / "tests/Feature/CreateOrderTest.php").write_text(TEST.replace("ORD-REQ-999", "ORD-REQ-002"), encoding="utf-8")
        self.assertEqual(self.run_main(), 0)
        readme = (self.root / "docs/modules/orders/README.md").read_text(encoding="utf-8")
        self.assertTrue(readme.startswith(gmd.MARK))
        self.assertIn("# Заказы (`orders`)", readme)
        self.assertIn("covered 2, partial 1, missing 0", readme)
        self.assertRegex(readme, r"\| ORD-REQ-001 \|.*CreateOrderTest\.php:4.*\| covered \|")
        self.assertIn("**ORD-AC-001** (ORD-REQ-001)", readme)
        self.assertEqual(self.run_main("--check"), 0)
        self.assertEqual(self.run_main("--check", "--strict"), 0)

    def test_check_detects_stale_and_unknown_id(self) -> None:
        self.assertEqual(self.run_main("--check"), 1)  # README отсутствует + ORD-REQ-999
        self.run_main()
        errs = gmd.process(self.root, None, list(gmd.DEFAULT_SCAN), True, False)
        self.assertTrue(any("ORD-REQ-999" in e for e in errs), errs)
        self.assertFalse(any("устарел" in e for e in errs))
        (self.root / "docs/modules/orders/spec.yaml").write_text(SPEC.replace("Экспорт CSV", "Экспорт XLSX"), encoding="utf-8")
        errs = gmd.process(self.root, None, list(gmd.DEFAULT_SCAN), True, False)
        self.assertTrue(any("устарел" in e for e in errs))

    def test_strict_must_requirements(self) -> None:
        self.run_main()
        errs = gmd.process(self.root, None, list(gmd.DEFAULT_SCAN), True, True)
        self.assertTrue(any("ORD-REQ-002" in e and "Covers" in e for e in errs), errs)
        self.assertFalse(any("ORD-REQ-003" in e and "priority" in e for e in errs))

    def test_duplicate_ids_and_usage(self) -> None:
        (self.root / "docs/modules/orders/spec.yaml").write_text(SPEC.replace("ORD-REQ-002", "ORD-REQ-001"), encoding="utf-8")
        errs = gmd.process(self.root, None, list(gmd.DEFAULT_SCAN), True, False)
        self.assertTrue(any("дубликат" in e for e in errs))
        self.assertEqual(self.run_main("--strict"), 2)
        self.assertEqual(self.run_main("--module", "nope"), 1)

    def test_template_spec_renders(self) -> None:
        tpl = REPO / "docs/templates/module/spec.yaml"
        spec_doc, errs = gmd.load_spec(tpl)
        self.assertEqual(errs, [])
        self.assertIn("## Требования и трассировка", gmd.render(spec_doc, gmd.Refs()))

    def test_repo_modules_up_to_date(self) -> None:
        self.assertEqual(gmd.process(REPO, None, list(gmd.DEFAULT_SCAN), True, False), [])


if __name__ == "__main__":
    unittest.main()
