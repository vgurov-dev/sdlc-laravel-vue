#!/usr/bin/env python3
"""Unit tests for scripts/ci/validate-data-spec.py."""

from __future__ import annotations

import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("vds_test", REPO / "scripts/ci/validate-data-spec.py")
assert _spec and _spec.loader
ds = importlib.util.module_from_spec(_spec)
sys.modules["vds_test"] = ds
_spec.loader.exec_module(ds)

MODULE_SPEC = {
    "version": 1, "module": "orders", "id_prefix": "ORD",
    "requirements": [
        {"id": "ORD-REQ-001", "title": "Сумма заказа", "priority": "must"},
        {"id": "ORD-REQ-002", "title": "Статус заказа", "priority": "must"},
        {"id": "ORD-REQ-003", "title": "Сортировка на клиенте", "priority": "could"},
    ],
}
CODE_TESTS = "<?php /** IT-ORD-01 IT-ORD-02 UT-ORD-03 IT-ORD-04 */ class OrdersTest {}\n"
CONTRACT = "# API orders\n\n| Поле | Тип |\n| --- | --- |\n| `total_amount` | decimal |\n| `status_label` | string |\n"
MIGRATION = """<?php
return new class extends Migration {
    public function up(): void {
        Schema::create('orders', function (Blueprint $table) {
            $table->id();
            $table->decimal('total_amount', 12, 2);
            $table->string('status', 32);
            $table->index('status');
            $table->timestamps();
        });
    }
};
"""
RESOURCE = "<?php\nclass OrderResource { public function toArray($r) { return ['total_amount' => $this->total_amount, 'status_label' => $this->status->label()]; } }\n"
ENUM = "<?php\nenum OrderStatus: string { case Cancelled = 'cancelled'; public function label(): string { return 'Отменён'; } }\n"


def template_spec() -> dict:
    data = yaml.safe_load((REPO / "docs/templates/module/data-spec.yaml").read_text(encoding="utf-8"))
    data["non_data_fr"] = {"ORD-REQ-003": "сортировка на клиенте, данные не меняются"}
    return data


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.mod = self.root / "docs/modules/orders"
        self.w("docs/modules/orders/spec.yaml", yaml.safe_dump(MODULE_SPEC, allow_unicode=True))
        self.w("docs/modules/orders/contracts/orders.openapi.yaml", CONTRACT)
        self.spec = template_spec()
        del self.spec["non_data_columns"]

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def w(self, rel: str, text: str) -> None:
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def concept(self, cid: str) -> dict:
        return next(c for c in self.spec["concepts"] if c["id"] == cid)

    def plan(self) -> list[str]:
        return ds.validate_plan(self.mod, self.spec)

    def has(self, errs: list[str], code: str, needle: str = "") -> bool:
        return any(e.startswith(code) and needle in e for e in errs)


class PlanTest(Base):
    def test_template_is_valid(self) -> None:
        self.assertEqual(self.plan(), [])

    def test_module_key_required(self) -> None:
        self.spec.pop("module")
        self.assertTrue(self.has(self.plan(), "DS1", "нет module"))
        self.spec["epic"] = "e1"
        self.assertTrue(self.has(self.plan(), "DS1", "неизвестный ключ epic"))

    def test_template_keys_match_schema(self) -> None:
        schema = json.loads((REPO / "docs/process/schemas/data-spec.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(set(schema["properties"]), ds.TOP_KEYS)
        self.assertEqual(set(schema["$defs"]["concept"]["properties"]), ds.CONCEPT_KEYS)
        self.assertEqual(set(schema["$defs"]["owner"]["properties"]), ds.OWNER_KEYS)
        self.assertEqual(set(schema["$defs"]["copy"]["properties"]), ds.COPY_KEYS)
        self.assertEqual(tuple(schema["$defs"]["copy"]["properties"]["sync"]["enum"]), ds.SYNCS)

    def test_uncovered_requirement(self) -> None:
        self.spec["non_data_fr"] = {}
        self.assertTrue(self.has(self.plan(), "DS2", "ORD-REQ-003"))

    def test_phantom_requirement(self) -> None:
        self.concept("DC-ORDER-TOTAL")["fr"] = ["ORD-REQ-001", "ORD-REQ-088"]
        self.assertTrue(self.has(self.plan(), "DS2", "ORD-REQ-088"))
        self.spec["non_data_fr"]["ORD-REQ-099"] = "x"
        self.assertTrue(self.has(self.plan(), "DS2", "ORD-REQ-099"))

    def test_two_owners_for_one_column(self) -> None:
        dup = copy.deepcopy(self.concept("DC-ORDER-TOTAL"))
        dup["id"] = "DC-ORDER-SUM"
        dup.pop("copies")
        self.spec["concepts"].append(dup)
        self.assertTrue(self.has(self.plan(), "DS3", "orders.total_amount"))

    def test_derived_needs_source_and_behavior_test(self) -> None:
        c = self.concept("DC-ORDER-STATUS-LABEL")
        c["owner"]["derived_from"] = ["DC-NOPE"]
        del c["behavior_test"]
        errs = self.plan()
        self.assertTrue(self.has(errs, "DS3", "DC-NOPE"))
        self.assertTrue(self.has(errs, "DS5", "behavior_test"))

    def test_copy_rules(self) -> None:
        cp = self.concept("DC-ORDER-TOTAL")["copies"][0]
        del cp["parity_test"]
        cp["sync"] = "cron"
        self.concept("DC-ORDER-TOTAL")["owner"]["generated"] = True
        errs = self.plan()
        self.assertTrue(self.has(errs, "DS4", "parity_test"))
        self.assertTrue(self.has(errs, "DS4", "refresh_required"))
        self.assertTrue(self.has(errs, "DS4", "sync"))

    def test_concept_without_tests(self) -> None:
        self.concept("DC-ORDER-STATUS")["tests"] = []
        self.assertTrue(self.has(self.plan(), "DS5", "без tests"))

    def test_contract_field_missing(self) -> None:
        self.concept("DC-ORDER-TOTAL")["contract"][0]["field"] = "grand_total"
        self.assertTrue(self.has(self.plan(), "DS6", "grand_total"))
        self.concept("DC-ORDER-TOTAL")["contract"][0]["file"] = "contracts/nope.md"
        self.assertTrue(self.has(self.plan(), "DS6", "nope.md"))

    def test_shape_errors(self) -> None:
        self.spec["extra"] = 1
        self.concept("DC-ORDER-STATUS")["owner"]["ref"] = "orders"
        self.concept("DC-ORDER-STATUS")["id"] = "ORDER-STATUS"
        errs = self.plan()
        self.assertTrue(self.has(errs, "DS1", "extra"))
        self.assertTrue(self.has(errs, "DS3", "table.column"))
        self.assertTrue(self.has(errs, "DS1", "DC-*"))


class ImplTest(Base):
    def setUp(self) -> None:
        super().setUp()
        self.w("src/database/migrations/2026_01_01_000000_create_orders_table.php", MIGRATION)
        self.w("src/app/Http/Resources/OrderResource.php", RESOURCE)
        self.w("src/app/Enums/OrderStatus.php", ENUM)
        self.w("src/lang/ru/orders.php", "<?php return ['cancelled' => 'Отменён'];\n")
        self.w("src/tests/Feature/OrdersTest.php", CODE_TESTS)

    def impl(self, **kw) -> list[str]:
        return ds.validate_impl(self.mod, self.spec, self.root, src=Path("src"), base=kw.get("base"),
                                schema_json=kw.get("schema_json"))

    def test_impl_ok(self) -> None:
        self.assertEqual(self.impl(), [])

    def test_migration_parser(self) -> None:
        self.assertEqual(ds.migration_columns(MIGRATION), {"orders.total_amount", "orders.status"})

    def test_missing_column(self) -> None:
        self.concept("DC-ORDER-STATUS")["owner"]["ref"] = "orders.state"
        self.assertTrue(self.has(self.impl(), "DI1", "orders.state"))

    def test_schema_json(self) -> None:
        p = self.root / "cols.json"
        p.write_text(json.dumps([{"table_name": "orders", "column_name": "total_amount"}]), encoding="utf-8")
        errs = self.impl(schema_json=p)
        self.assertTrue(self.has(errs, "DI1", "orders.status"))
        self.assertFalse(self.has(errs, "DI1", "total_amount"))

    def test_reader_must_mention_field(self) -> None:
        self.w("src/app/Http/Resources/OrderResource.php", "<?php class OrderResource {}\n")
        self.assertTrue(self.has(self.impl(), "DI2", "OrderResource"))
        self.concept("DC-ORDER-TOTAL")["readers"] = ["src/app/Nope.php"]
        self.assertTrue(self.has(self.impl(), "DI2", "Nope.php"))

    def test_forbidden_literal(self) -> None:
        self.w("src/resources/js/pages/Orders.vue", "<template><span>{{ $t('orders.cancelled') }}</span></template>\n")
        self.assertEqual(self.impl(), [])
        self.w("src/resources/js/pages/Orders.vue", "<script>const l = 'Отменён'</script>\n")
        self.assertTrue(self.has(self.impl(), "DI3", "Orders.vue"))

    def test_test_found_in_code(self) -> None:
        self.concept("DC-ORDER-STATUS")["tests"] = ["IT-CODE-77"]
        self.assertTrue(self.has(self.impl(), "DI5", "IT-CODE-77"))
        self.w("tests/Feature/OrderStatusTest.php", "<?php /** @group IT-CODE-77 */ class OrderStatusTest {}\n")
        self.assertFalse(self.has(self.impl(), "DI5", "IT-CODE-77"))

    def test_reverse_check_new_columns(self) -> None:
        git = ["git", "-c", "user.email=t@t", "-c", "user.name=t"]
        subprocess.run(git + ["init", "-q", "-b", "main"], cwd=self.root, check=True)
        subprocess.run(git + ["add", "-A"], cwd=self.root, check=True)
        subprocess.run(git + ["commit", "-qm", "base"], cwd=self.root, check=True)
        self.w("src/database/migrations/2026_02_01_000000_add_note_to_orders.php",
               "<?php Schema::table('orders', function (Blueprint $table) { $table->text('courier_note')->nullable(); $table->string('legacy_import_id'); });\n")
        subprocess.run(git + ["add", "-A"], cwd=self.root, check=True)
        subprocess.run(git + ["commit", "-qm", "add"], cwd=self.root, check=True)
        self.spec["non_data_columns"] = {"orders.legacy_import_id": "служебная"}
        errs = self.impl(base="HEAD~1")
        self.assertTrue(self.has(errs, "DI4", "orders.courier_note"))
        self.assertFalse(self.has(errs, "DI4", "legacy_import_id"))


class MergeTest(Base):
    def test_merge_and_conflict(self) -> None:
        data, errs = ds.merge(self.root, self.spec)
        self.assertEqual(errs, [])
        self.assertEqual([c["id"] for c in data["concepts"]],
                         ["DC-ORDER-STATUS", "DC-ORDER-STATUS-LABEL", "DC-ORDER-TOTAL"])
        (self.root / "docs/arch").mkdir(parents=True)
        (self.root / ds.DICTIONARY).write_text(ds.dump_dictionary(data), encoding="utf-8")
        other = copy.deepcopy(self.spec)
        other["module"] = "billing"
        next(c for c in other["concepts"] if c["id"] == "DC-ORDER-TOTAL")["owner"]["ref"] = "orders.sum"
        _, errs = ds.merge(self.root, other)
        self.assertTrue(self.has(errs, "DM1", "DC-ORDER-TOTAL"))
        same = copy.deepcopy(self.spec)
        same["module"] = "billing"
        data2, errs = ds.merge(self.root, same)
        self.assertEqual(errs, [])
        self.assertEqual(next(c for c in data2["concepts"] if c["id"] == "DC-ORDER-TOTAL")["modules"], ["billing", "orders"])

    def test_dictionary_single_owner(self) -> None:
        clash = copy.deepcopy(self.concept("DC-ORDER-STATUS"))
        clash["id"] = "DC-ORDER-STATE"
        self.spec["concepts"] = [clash]
        data, _ = ds.merge(self.root, template_spec())
        (self.root / "docs/arch").mkdir(parents=True)
        (self.root / ds.DICTIONARY).write_text(ds.dump_dictionary(data), encoding="utf-8")
        _, errs = ds.merge(self.root, self.spec)
        self.assertTrue(self.has(errs, "DM2", "orders.status"))

    def test_cli_merge_check(self) -> None:
        self.w("docs/modules/orders/data-spec.yaml", yaml.safe_dump(self.spec, allow_unicode=True))
        args = ["--module", "orders", "--root", str(self.root)]
        self.assertEqual(ds.main(args + ["--mode", "plan"]), 0)
        self.assertEqual(ds.main(args + ["--mode", "merge", "--check"]), 1)
        self.assertEqual(ds.main(args + ["--mode", "merge"]), 0)
        self.assertEqual(ds.main(args + ["--mode", "merge", "--check"]), 0)

    def test_auto_mode(self) -> None:
        self.assertEqual(ds.resolve_mode(self.mod, "auto"), "plan")
        self.w("docs/modules/orders/increments/001-a/pipeline/events.log",
               "2026-01-01T00:00:00Z | stage_done | backend-generator | ok\n")
        self.assertEqual(ds.resolve_mode(self.mod, "auto"), "impl")
        self.assertEqual(ds.resolve_mode(self.mod, "plan"), "plan")

    def test_cli_no_spec_skips(self) -> None:
        self.assertEqual(ds.main(["--module", "orders", "--root", str(self.root)]), 0)
        self.assertEqual(ds.main(["--module", "nope", "--root", str(self.root)]), 2)


if __name__ == "__main__":
    unittest.main()
