#!/usr/bin/env python3
"""Unit tests for generate-release-notes.py (stdlib unittest)."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
spec = importlib.util.spec_from_file_location("grn", HERE / "generate-release-notes.py")
grn = importlib.util.module_from_spec(spec)
sys.modules["grn"] = grn
spec.loader.exec_module(grn)

TEMPLATE = REPO / "docs/templates/module/increments/001"


class ReleaseNotesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.inc = self.tmp / "docs/modules/orders/increments/001-example"
        self.inc.mkdir(parents=True)
        for name in ("delta.yaml", "brief.md", "verdicts.yaml"):
            shutil.copy(TEMPLATE / name, self.inc / name)

    def run_main(self, *argv: str) -> tuple[int, str]:
        out = self.tmp / "notes.md"
        code = grn.main(["--root", str(self.tmp), "--output", str(out), *argv])
        return code, out.read_text(encoding="utf-8") if out.exists() else ""

    def test_template_increment(self) -> None:
        code, md = self.run_main("--increment", "orders/001-example", "--title", "Release 1.0")
        self.assertEqual(code, 0)
        self.assertIn("# Release 1.0", md)
        self.assertIn("## Модуль `orders`", md)
        self.assertIn("### `orders/001-example`", md)
        self.assertIn("`ORD-REQ-004` — Повтор заказа (could)", md)
        self.assertIn("`ORD-AC-010`", md)
        self.assertIn("Лейн: `standard`", md)
        self.assertIn("Code: rejected", md)
        self.assertIn("**Вне скоупа:**", md)
        self.assertNotIn("**Риски:**", md)  # only «…» placeholder in the template

    def test_brief_parsing(self) -> None:
        info = grn.parse_brief("**Модуль:** `o` · **Лейн:** `fast` · **Цель (1 фраза):** Повтор заказа\n"
                               "## Риски / вопросы к PO\n- нагрузка на корзину\n- …\n")
        self.assertEqual(info["goal"], "Повтор заказа")
        self.assertEqual(info["lane"], "fast")
        self.assertEqual(grn.section(info, "риски"), ["нагрузка на корзину"])

    def test_delta_sections_and_contracts(self) -> None:
        (self.inc / "verdicts.yaml").unlink()
        (self.inc / "delta.yaml").write_text(
            "version: 1\nadd: {requirements: []}\nchange:\n  requirements: [{id: ORD-REQ-001, title: Новое имя}]\n"
            "remove:\n  requirements: [ORD-REQ-002]\ndata: [{id: order}]\ncontracts_changed: true\n", encoding="utf-8")
        code, md = self.run_main("--all")
        self.assertEqual(code, 0)
        self.assertIn("**Изменено:**\n- `ORD-REQ-001` — Новое имя", md)
        self.assertIn("**Удалено:**\n- `ORD-REQ-002`", md)
        self.assertIn("**Данные (data-spec):** `order`", md)
        self.assertIn("**Контракты:** изменены", md)
        self.assertNotIn("**Добавлено:**", md)
        self.assertNotIn("Гейты:", md)

    def test_missing_increment_and_usage(self) -> None:
        self.assertEqual(self.run_main("--increment", "orders/999-none")[0], 1)
        self.assertEqual(self.run_main("--increment", "no-slash")[0], 1)
        self.assertEqual(grn.main(["--root", str(self.tmp)]), 2)

    def test_empty_selection(self) -> None:
        shutil.rmtree(self.tmp / "docs")
        code, md = self.run_main("--all")
        self.assertEqual(code, 0)
        self.assertIn("Нет инкрементов", md)

    def test_from_diff(self) -> None:
        def git(*a: str) -> None:
            subprocess.run(["git", *a], cwd=self.tmp, check=True, capture_output=True)
        git("init", "-q", "-b", "main")
        git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "--allow-empty", "-m", "base")
        git("add", "-A")
        git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "inc")
        self.assertEqual(grn.changed_increments(self.tmp, "HEAD~1"), ["orders/001-example"])
        self.assertEqual(grn.changed_increments(self.tmp, "HEAD"), [])


if __name__ == "__main__":
    unittest.main(verbosity=1)
