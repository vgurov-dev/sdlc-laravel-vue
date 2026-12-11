#!/usr/bin/env python3
"""Unit tests for ui-static-lint.py (stdlib only)."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
_SPEC = importlib.util.spec_from_file_location("usl", REPO / "scripts/ci/ui-static-lint.py")
assert _SPEC and _SPEC.loader
usl = importlib.util.module_from_spec(_SPEC)
sys.modules["usl"] = usl
_SPEC.loader.exec_module(usl)

TOK = usl.DEFAULT_TOKEN_FILES


def rules(rel: str, text: str, only=None) -> list[str]:
    return [f.rule for f in usl.lint_text(rel, text, token_patterns=TOK, only_lines=only)]


CLEAN_VUE = """<template>
  <section data-ui="UI-X-MAIN" class="bg-brand-50 p-4 text-slate-700">
    <h1>Заголовок</h1>
    <h2>Раздел</h2>
    <a href="#top">наверх</a>
    <template #default><span class="max-w-56">ok</span></template>
  </section>
</template>
<style scoped>
.x { padding: var(--space-4); border: 1px solid var(--color-border); margin: 0; }
</style>
"""


class TokenRules(unittest.TestCase):
    def test_clean_file_passes(self):
        self.assertEqual(rules("src/resources/js/Pages/X.vue", CLEAN_VUE), [])

    def test_hex_in_style(self):
        self.assertIn("TOK-01", rules("src/resources/js/C.vue", "<style>\n.a { color: #1d4ed8; }\n</style>"))

    def test_hex_allowed_in_custom_property(self):
        self.assertEqual(rules("src/resources/css/app.css", ":root {\n  --color-brand: #1d4ed8;\n}\n"), [])

    def test_rgb_function(self):
        self.assertIn("TOK-02", rules("src/resources/css/app.css", ".a { background: rgba(0, 0, 0, .5); }\n"))

    def test_tailwind_arbitrary_color_and_px(self):
        self.assertIn("TOK-03", rules("src/resources/js/C.vue", '<template><div class="bg-[#fff] p-2"></div></template>'))
        self.assertIn("TOK-03", rules("src/resources/js/C.vue", '<template><div class="md:text-[13px]"></div></template>'))
        self.assertIn("TOK-03", rules("src/resources/js/C.vue", '<template><div class="[color:red]"></div></template>'))

    def test_tailwind_theme_value_ok(self):
        self.assertEqual(rules("src/resources/js/C.vue", '<template><div class="max-w-56 w-[var(--sidebar)]"></div></template>'), [])

    def test_static_style(self):
        self.assertIn("TOK-04", rules("src/resources/js/C.vue", '<template><div style="margin-top: 12px"></div></template>'))

    def test_dynamic_style_not_flagged(self):
        self.assertNotIn("TOK-04", rules("src/resources/js/C.vue", '<template><div :style="{ width: w + \'px\' }"></div></template>'))

    def test_raw_px_spacing(self):
        self.assertIn("TOK-05", rules("src/resources/css/app.css", ".a { padding: 12px 8px; }\n"))
        self.assertNotIn("TOK-05", rules("src/resources/css/app.css", ".a { border-width: 1px; padding: 0; }\n"))

    def test_token_file_skipped(self):
        self.assertEqual(rules("src/resources/css/tokens.css", ".a { color: #fff; padding: 12px; }\n"), [])

    def test_ignore_comment_needs_reason(self):
        self.assertEqual(rules("src/resources/css/app.css", ".a { color: #fff; } /* ui-lint-ignore: brand logo */\n"), [])
        self.assertIn("TOK-01", rules("src/resources/css/app.css", ".a { color: #fff; } /* ui-lint-ignore: */\n"))


class HeadingRules(unittest.TestCase):
    def test_two_h1_in_page(self):
        self.assertIn("HDG-01", rules("src/resources/js/Pages/A.vue", "<template>\n<h1>a</h1>\n<h1>b</h1>\n</template>"))

    def test_two_h1_in_component_not_page_rule(self):
        self.assertNotIn("HDG-01", rules("src/resources/js/Components/A.vue", "<template>\n<h1>a</h1>\n<h1>b</h1>\n</template>"))

    def test_level_skip(self):
        self.assertIn("HDG-02", rules("src/resources/js/Components/A.vue", "<template>\n<h2>a</h2>\n<h4>b</h4>\n</template>"))

    def test_level_going_up_ok(self):
        self.assertEqual(rules("src/resources/js/Components/A.vue", "<template>\n<h2>a</h2>\n<h3>b</h3>\n<h2>c</h2>\n</template>"), [])


class ChangedMode(unittest.TestCase):
    def test_only_added_lines_are_linted(self):
        self.assertEqual(rules("src/resources/css/app.css", ".old { color: #fff; }\n.new { color: var(--c); }\n", only={2}), [])
        self.assertIn("TOK-01", rules("src/resources/css/app.css", ".old { color: var(--c); }\n.new { color: #fff; }\n", only={2}))

    def test_git_changed_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            run = lambda *a: subprocess.run(a, cwd=root, check=True, capture_output=True)
            run("git", "init", "-q", "-b", "main")
            run("git", "config", "user.email", "t@e.st")
            run("git", "config", "user.name", "t")
            css = root / "src/resources/css/app.css"
            css.parent.mkdir(parents=True)
            css.write_text(".legacy { color: #000; }\n")
            run("git", "add", "-A")
            run("git", "commit", "-qm", "base")
            run("git", "checkout", "-qb", "feat")
            css.write_text(".legacy { color: #000; }\n.added { padding: 14px; }\n")
            run("git", "commit", "-qam", "change")
            rc = usl.main(["--changed", "main", "--root", str(root)])
            self.assertEqual(rc, 1)
            css.write_text(".legacy { color: #000; }\n.added { padding: var(--space-3); }\n")
            run("git", "commit", "-qam", "fix")
            self.assertEqual(usl.main(["--changed", "main", "--root", str(root)]), 0)


if __name__ == "__main__":
    unittest.main()
