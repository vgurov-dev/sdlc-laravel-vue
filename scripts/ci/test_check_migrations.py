#!/usr/bin/env python3
"""Unit tests for check-migrations.py (stdlib unittest)."""

from __future__ import annotations

import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cm", HERE / "check-migrations.py")
cm = importlib.util.module_from_spec(spec)
sys.modules["cm"] = cm
spec.loader.exec_module(cm)

LT = cm.LT
W = cm._wrap


def rules(src: str, cfg: cm.Config | None = None, **kw) -> list[str]:
    return sorted({f.rule for f in cm.analyze(src, "m.php", cfg or cm.Config(), today=date(2026, 6, 1), **kw)})


def findings(src: str, **kw) -> list[cm.Finding]:
    return cm.analyze(src, "m.php", cm.Config(), today=date(2026, 6, 1), **kw)


class FixturesTest(unittest.TestCase):
    def test_embedded_fixtures(self) -> None:
        for name, src, want in cm.FIXTURES:
            with self.subTest(name):
                self.assertEqual(rules(src), want)

    def test_self_test_flag(self) -> None:
        self.assertEqual(cm.run(["--self-test"]), 0)


class MaskingTest(unittest.TestCase):
    def test_views_keep_length_and_lines(self) -> None:
        src = "<?php\n// a 'x'\n$a = 'it\\'s; DROP';\n#[Attr]\n# c\n/* b\n c */ $x = \"q\";\n"
        code, sql, comments = cm.mask(src)
        self.assertEqual((len(code), code.count("\n")), (len(src), src.count("\n")))
        self.assertNotIn("DROP", code)
        self.assertIn("DROP", sql)
        self.assertIn("#[Attr]", code)            # attribute is not a comment
        self.assertEqual(len(comments), 3)
        self.assertNotIn("'x'", sql)              # comments blanked in sql view too

    def test_heredoc_nowdoc(self) -> None:
        src = W(LT + "DB::unprepared(<<<'SQL'\n    DROP TABLE legacy;\n    SQL);\n$t = <<<TXT\nALTER TABLE orders DROP COLUMN x\nTXT;")
        self.assertEqual(rules(src), ["raw-drop-table"])

    def test_nested_braces_in_closure(self) -> None:
        src = W(LT + "Schema::table('orders', function ($t) {\n if (true) { $t->string('a')->nullable(); }\n $t->dropColumn('b');\n});")
        f = findings(src)
        self.assertEqual([x.rule for x in f], ["drop-column"])
        self.assertEqual(f[0].line, src.splitlines().index(" $t->dropColumn('b');") + 1)

    def test_down_is_ignored_and_multiline_chain(self) -> None:
        src = W(LT + "Schema::table('orders', function ($t) {\n  $t->string('a')\n    ->nullable()\n    ->index();\n});")
        self.assertEqual(rules(src), ["index-lock"])


class RulesTest(unittest.TestCase):
    def test_new_table_from_same_file_or_diff(self) -> None:
        src = W(LT + "Schema::create('x', fn ($t) => $t->id());\nSchema::table('x', function ($t) { $t->string('a'); $t->index('a'); });\n"
                "DB::statement('CREATE INDEX i ON x (a)');")
        self.assertEqual(rules(src), [])
        self.assertEqual(rules(W("Schema::table('y', function ($t) { $t->string('a'); });"), new_tables={"y"}), [])

    def test_auto_nullable_and_pk(self) -> None:
        src = W(LT + "Schema::table('orders', function ($t) { $t->timestamps(); $t->softDeletes(); $t->id(); $t->foreignId('u')->nullable()->constrained(); });")
        self.assertEqual(rules(src), ["index-lock"])

    def test_large_tables_promote_to_error(self) -> None:
        cfg = cm.Config(large_tables={"orders"})
        f = cm.analyze(W(LT + "Schema::table('orders', fn ($t) => $t->index('s'));"), "m.php", cfg)
        self.assertEqual((f[0].rule, f[0].severity), ("index-lock", "ERROR"))

    def test_raw_alter_severity(self) -> None:
        warn = cm.analyze(W(LT + "DB::statement('ALTER TABLE orders ADD COLUMN n text');"), "m.php", cm.Config())
        self.assertEqual([(f.rule, f.severity) for f in warn], [("raw-alter-table", "WARN")])
        for bad in ("DROP COLUMN x", "RENAME COLUMN a TO b", "ALTER COLUMN a SET NOT NULL",
                    "ADD COLUMN n text NOT NULL", "ADD CONSTRAINT c CHECK (a > 0)"):
            f = cm.analyze(W(LT + f"DB::statement('ALTER TABLE orders {bad}');"), "m.php", cm.Config())
            self.assertEqual(f[0].severity, "ERROR", bad)
        self.assertEqual(rules(W(LT + "DB::statement('ALTER TABLE orders ADD COLUMN n text NOT NULL DEFAULT 0');")), ["raw-alter-table"])

    def test_never_flag_misc(self) -> None:
        src = W("DB::statement('CREATE EXTENSION IF NOT EXISTS pg_trgm');\nDB::statement('DROP INDEX IF EXISTS old_idx');\n"
                "DB::table('a')->upsert([], ['id']);\nDB::table('a')->where('x', 1)->update(['y' => 2]);\n"
                "DB::statement(\"UPDATE orders SET a = 1 WHERE id < 100\");")
        self.assertEqual(rules(src), [])

    def test_lock_timeout_must_precede_ddl(self) -> None:
        src = W("Schema::table('orders', fn ($t) => $t->string('a')->nullable());\n" + LT)
        self.assertEqual(rules(src), ["lock-timeout-missing"])
        self.assertEqual(rules(W("DB::unprepared('SET statement_timeout = 5000');\nSchema::table('o', fn ($t) => $t->string('a')->nullable());")), [])

    def test_edited_applied_and_strict(self) -> None:
        self.assertIn("edited-applied-migration", rules(W(""), status="M"))
        f = findings(W("Schema::table('o', fn ($t) => $t->index('a'));"), strict=True)
        self.assertTrue(f and all(x.severity == "ERROR" for x in f))

    def test_disable_rules(self) -> None:
        cfg = cm.Config(disable_rules={"lock-timeout-missing"})
        self.assertEqual(rules(W("Schema::table('o', fn ($t) => $t->string('a')->nullable());"), cfg), [])


class AnnotationTest(unittest.TestCase):
    DROP = "Schema::table('orders', fn ($t) => $t->dropColumn('legacy'));"

    def test_same_line_and_next_statement(self) -> None:
        self.assertEqual(rules(W(LT + self.DROP + "  // @migration-safety: allow drop-column reason=\"archived to S3 in 2026\"")), [])
        self.assertEqual(rules(W(LT + "# @migration-safety: allow drop-column reason=\"archived to S3 in 2026\"\n\n" + self.DROP)), [])

    def test_block_and_file_scope(self) -> None:
        blk = W(LT + "// @migration-safety: begin allow raw-index-no-concurrently reason=\"table < 1k rows on prod\"\n"
                "DB::statement('CREATE INDEX i ON orders (s)');\n// @migration-safety: end")
        self.assertEqual(rules(blk), [])
        fil = "<?php\n// @migration-safety: allow-file drop-column reason=\"contract phase of RIV-9 expand\"\n" + W(LT + self.DROP)[6:]
        self.assertEqual(rules(fil), [])
        self.assertIn("bad-annotation", rules(W(LT + "// @migration-safety: begin allow drop-column reason=\"long enough reason\"\n" + self.DROP)))

    def test_rejected_forms(self) -> None:
        for ann in ("allow drop-column", "allow all reason=\"because of reasons\"", "allow * reason=\"because of reasons\"",
                    "allow drop-column reason=\"todo\"", "allow drop-column reason=unquoted_reason_text",
                    "allow nope-rule reason=\"long enough reason\"", "allow drop-column reason=\"long enough reason\" expires=2026-13-01",
                    "ignore", "allow reason=\"long enough reason\""):
            with self.subTest(ann):
                got = rules(W(LT + f"// @migration-safety: {ann}\n" + self.DROP))
                self.assertEqual(got, ["bad-annotation", "drop-column"])

    def test_annotation_in_string_is_bad(self) -> None:
        self.assertIn("bad-annotation", rules(W("$x = '@migration-safety: allow drop-column reason=\"long enough\"';")))

    def test_expires_and_unused(self) -> None:
        exp = W(LT + "// @migration-safety: allow drop-column reason=\"archived to S3 in 2026\" expires=2026-01-01\n" + self.DROP)
        self.assertEqual(rules(exp), ["drop-column"])
        unused = W(LT + "// @migration-safety: allow drop-column reason=\"archived to S3 in 2026\"\nDB::table('a')->insert([]);")
        self.assertEqual(rules(unused), ["unused-allow"])

    def test_strict_requires_ticket(self) -> None:
        src = W(LT + "// @migration-safety: allow drop-column reason=\"archived to S3 in 2026\"\n" + self.DROP)
        self.assertEqual(rules(src), [])
        self.assertEqual([f.rule for f in findings(src, strict=True)], ["drop-column"])
        self.assertEqual(rules(src.replace("2026\"", "2026\" ticket=RIV-412"), strict=True), [])


class CliTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.mig = self.root / "database/migrations"
        self.mig.mkdir(parents=True)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@t")
        self.git("config", "user.name", "t")
        (self.mig / "2026_01_01_000000_old.php").write_text(W(LT + "Schema::create('orders', fn ($t) => $t->id());"))
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.git("branch", "base")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *a: str) -> None:
        subprocess.run(["git", *a], cwd=self.root, check=True, capture_output=True)

    def cli(self, *a: str) -> tuple[int, str]:
        buf = io.StringIO()
        return cm.run(["--root", str(self.root), *a], out=buf), buf.getvalue()

    def test_changed_mode(self) -> None:
        (self.mig / "2026_02_01_000000_drop.php").write_text(W(LT + "Schema::table('orders', fn ($t) => $t->dropColumn('a'));"))
        (self.mig / "2026_02_02_000000_new.php").write_text(W(LT + "Schema::create('items', fn ($t) => $t->id());"))
        (self.mig / "2026_02_03_000000_alter.php").write_text(W(LT + "Schema::table('items', fn ($t) => $t->string('n'));"))
        with open(self.mig / "2026_01_01_000000_old.php", "a") as fh:
            fh.write("\n")
        self.git("add", ".")
        self.git("commit", "-qm", "x")
        code, out = self.cli("--base", "base")
        self.assertEqual(code, 1)
        self.assertIn("ERROR [drop-column]", out)
        self.assertIn("WARN [edited-applied-migration]", out)
        self.assertNotIn("items", out)                       # table created in same diff
        self.assertTrue(out.strip().endswith("1 error(s), 1 warning(s) in 4 file(s)"))
        code, out = self.cli("--base", "base", "--format", "github")
        self.assertIn("::error file=database/migrations/2026_02_01_000000_drop.php,line=", out)
        code, out = self.cli("--base", "base", "--format", "json")
        self.assertEqual(json.loads(out)["errors"], 1)

    def test_all_mode_legacy_and_usage(self) -> None:
        self.assertEqual(self.cli("--all")[0], 0)
        (self.root / "scripts/ci").mkdir(parents=True)
        (self.root / "scripts/ci/migration-safety.json").write_text(json.dumps({"legacy_before": "2027_01_01_000000"}))
        self.assertIn("in 0 file(s)", self.cli("--all")[1])
        (self.root / "scripts/ci/migration-safety.json").write_text(json.dumps({"disable_rules": ["drop-column"]}))
        self.assertEqual(self.cli("--all")[0], 2)
        self.assertEqual(self.cli("--all", "--changed")[0], 2)
        self.assertEqual(self.cli("--base", "nope/ref", "--config", str(self.root / "missing.json"))[0], 2)
        self.assertEqual(self.cli("--all", "--path", "no/such", "--config", str(self.root / "scripts/ci/migration-safety.json"))[0], 2)
        self.assertEqual(self.cli("--bogus")[0], 2)


if __name__ == "__main__":
    unittest.main()
