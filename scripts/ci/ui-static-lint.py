#!/usr/bin/env python3
"""ui-static-lint — детерминированный линт UI-исходников (токены дизайн-системы и заголовки).

Правила:
  TOK-01  сырой hex-цвет (#fff, #1d4ed8) вне определения CSS-переменной (--x: #...)
  TOK-02  rgb()/rgba()/hsl()/hsla()/oklch() литерал вне определения CSS-переменной
  TOK-03  произвольное значение Tailwind с цветом/размером: bg-[#fff], text-[13px], w-[317px], [color:red]
  TOK-04  статический style="..." с px/hex/rgb в шаблоне
  TOK-05  сырой px (>=2px) в отступах/шрифтах/позиции в <style>/CSS вне CSS-переменных
  HDG-01  больше одного <h1> в шаблоне страницы (Pages/**)
  HDG-02  пропуск уровня заголовка в шаблоне (h2 -> h4)

Исключения: комментарий `ui-lint-ignore: <причина>` на той же строке (причина обязательна);
файлы токенов (--token-file, по умолчанию **/tokens.css, **/theme.css, tailwind.config.*) не проверяются на TOK.

Usage:
  python3 scripts/ci/ui-static-lint.py [paths...]            # по умолчанию src/resources/js src/resources/css
  python3 scripts/ci/ui-static-lint.py --changed origin/dev  # только файлы/добавленные строки из diff
  python3 scripts/ci/ui-static-lint.py --json report.json

Exit 0 — чисто, 1 — есть нарушения, 2 — ошибка запуска.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

EXTS = {".vue", ".css", ".scss", ".ts", ".js", ".tsx", ".jsx", ".php"}
DEFAULT_PATHS = ["src/resources/js", "src/resources/css"]
DEFAULT_TOKEN_FILES = ["**/tokens.css", "**/theme.css", "**/tailwind.config.*", "**/design-tokens.*"]

IGNORE_RE = re.compile(r"ui-lint-ignore:\s*[^\s*/>-]")
CUSTOM_PROP_RE = re.compile(r"^\s*--[\w-]+\s*:")
HEX_RE = re.compile(r"(?<![\w&/])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b")
FUNC_COLOR_RE = re.compile(r"\b(?:rgba?|hsla?|oklch|oklab|lab|lch)\(\s*[\d.]")
TW_ARBITRARY_RE = re.compile(
    r"(?<![\w-])(?:[a-z]+:)*-?[a-z][a-z0-9-]*-\[(?:#[0-9a-fA-F]{3,8}|-?\d+(?:\.\d+)?(?:px|rem|em|vh|vw)|(?:rgba?|hsla?)\()"
    r"|(?<![\w-])\[(?:color|background|background-color|font-size|padding|margin|width|height)\s*:"
)
STATIC_STYLE_RE = re.compile(r"(?<![:\w-])style\s*=\s*\"([^\"]*)\"")
STYLE_VALUE_RE = re.compile(r"\d+px|#[0-9a-fA-F]{3,8}\b|rgba?\(")
PX_PROP_RE = re.compile(
    r"\b(?:margin|padding|gap|row-gap|column-gap|font-size|line-height|letter-spacing|top|left|right|bottom|inset)"
    r"(?:-[a-z]+)?\s*:\s*[^;{}]*?(?<![\w.])(?:[2-9]|\d{2,})(?:\.\d+)?px"
)
HEADING_RE = re.compile(r"<h([1-6])\b", re.I)
TEMPLATE_RE = re.compile(r"<template\b[^>]*>(.*)</template>", re.S | re.I)
STYLE_BLOCK_RE = re.compile(r"<style\b[^>]*>(.*?)</style>", re.S | re.I)


@dataclass
class Finding:
    rule: str
    path: str
    line: int
    message: str


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def is_token_file(rel: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(rel, p) or fnmatch.fnmatch("/" + rel, p) for p in patterns)


def line_ranges(text: str, block_re: re.Pattern[str]) -> list[tuple[int, int]]:
    """Return 1-based inclusive line ranges covered by regex group(1)."""
    out = []
    for m in block_re.finditer(text):
        start = text.count("\n", 0, m.start(1)) + 1
        end = text.count("\n", 0, m.end(1)) + 1
        out.append((start, end))
    return out


def in_ranges(n: int, ranges: list[tuple[int, int]]) -> bool:
    return any(a <= n <= b for a, b in ranges)


def lint_text(rel: str, text: str, *, token_patterns: list[str], only_lines: set[int] | None = None) -> list[Finding]:
    findings: list[Finding] = []
    suffix = Path(rel).suffix.lower()
    lines = text.splitlines()
    token_file = is_token_file(rel, token_patterns)

    if suffix == ".vue":
        style_ranges = line_ranges(text, STYLE_BLOCK_RE)
        tpl_ranges = line_ranges(text, TEMPLATE_RE)
    elif suffix in {".css", ".scss"}:
        style_ranges = [(1, len(lines))]
        tpl_ranges = []
    else:
        style_ranges = []
        tpl_ranges = [(1, len(lines))] if suffix in {".php", ".tsx", ".jsx"} else []

    def want(n: int) -> bool:
        return only_lines is None or n in only_lines

    for n, raw in enumerate(lines, 1):
        if not want(n) or IGNORE_RE.search(raw):
            continue
        if token_file:
            continue
        in_style = in_ranges(n, style_ranges)
        custom_prop = bool(CUSTOM_PROP_RE.match(raw))
        code = raw
        # Colors: in styles and templates (and string literals in scripts), except custom-property definitions.
        if not custom_prop:
            for m in HEX_RE.finditer(code):
                # skip URL fragments / ids like href="#top" and Vue `#slot`
                before = code[: m.start()]
                # URL fragments (href="#top") and Vue slot shorthand (<template #def>) are not colors.
                if re.search(r"(href|to|id|v-slot|xlink:href)\s*=\s*[\"'][^\"']*$", before) or re.search(r"<template\b[^>]*$", before):
                    continue
                findings.append(Finding("TOK-01", rel, n, f"raw hex color {m.group(0)} — use a design token"))
                break
            if FUNC_COLOR_RE.search(code):
                findings.append(Finding("TOK-02", rel, n, "raw color function — use a design token"))
        if suffix in {".vue", ".ts", ".js", ".tsx", ".jsx", ".php"}:
            m = TW_ARBITRARY_RE.search(code)
            if m:
                findings.append(Finding("TOK-03", rel, n, f"Tailwind arbitrary value `{m.group(0)}…` — use a theme token"))
        if in_ranges(n, tpl_ranges) or suffix == ".vue":
            for m in STATIC_STYLE_RE.finditer(code):
                if STYLE_VALUE_RE.search(m.group(1)):
                    findings.append(Finding("TOK-04", rel, n, f'static style="{m.group(1)[:40]}" with raw px/color'))
        if in_style and not custom_prop and PX_PROP_RE.search(code):
            findings.append(Finding("TOK-05", rel, n, "raw px spacing/typography — use a token (var(--space-*) / theme)"))

    # Headings: whole template (structural rules need context).
    if suffix == ".vue" and (only_lines is None or only_lines):
        m = TEMPLATE_RE.search(text)
        if m:
            tpl = m.group(1)
            base = text.count("\n", 0, m.start(1))
            hs = [(int(h.group(1)), base + tpl.count("\n", 0, h.start()) + 1) for h in HEADING_RE.finditer(tpl)]
            hs = [(lvl, ln) for lvl, ln in hs if not IGNORE_RE.search(lines[ln - 1])]
            if "/Pages/" in "/" + rel and sum(1 for lvl, _ in hs if lvl == 1) > 1:
                ln = [ln for lvl, ln in hs if lvl == 1][1]
                findings.append(Finding("HDG-01", rel, ln, "more than one <h1> in a page template"))
            prev = 0
            for lvl, ln in hs:
                if prev and lvl > prev + 1:
                    findings.append(Finding("HDG-02", rel, ln, f"heading level skipped: h{prev} -> h{lvl}"))
                prev = lvl
    return findings


def changed_lines(base: str, root: Path) -> dict[str, set[int]]:
    out = subprocess.run(
        ["git", "diff", "-U0", "--no-color", f"{base}...HEAD"], cwd=root, capture_output=True, text=True, check=True
    ).stdout
    files: dict[str, set[int]] = {}
    cur = None
    for line in out.splitlines():
        if line.startswith("+++ "):
            p = line[4:]
            cur = p[2:] if p.startswith("b/") else None
            if cur is not None:
                files.setdefault(cur, set())
        elif line.startswith("@@") and cur is not None:
            m = re.search(r"\+(\d+)(?:,(\d+))?", line)
            if m:
                start, count = int(m.group(1)), int(m.group(2) or "1")
                files[cur].update(range(start, start + count))
    return files


def iter_files(paths: list[str], root: Path):
    for p in paths:
        base = (root / p) if not Path(p).is_absolute() else Path(p)
        if base.is_file():
            yield base
        elif base.is_dir():
            for f in sorted(base.rglob("*")):
                if not f.is_file() or "node_modules" in f.parts:
                    continue
                if f.suffix.lower() == ".php" and not f.name.endswith(".blade.php"):
                    continue
                if f.suffix.lower() in EXTS:
                    yield f


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--changed", metavar="BASE", help="lint only added lines of files changed vs BASE")
    ap.add_argument("--token-file", action="append", default=None, help="glob of token-definition files (repeatable)")
    ap.add_argument("--json", metavar="FILE")
    ap.add_argument("--root", default=None)
    args = ap.parse_args(argv)

    root = Path(args.root).resolve() if args.root else repo_root()
    tokens = args.token_file or DEFAULT_TOKEN_FILES
    findings: list[Finding] = []

    if args.changed:
        try:
            ch = changed_lines(args.changed, root)
        except subprocess.CalledProcessError as e:
            print(f"ui-static-lint: git diff failed: {e.stderr.strip()}", file=sys.stderr)
            return 2
        prefixes = [p.rstrip("/") + "/" for p in (args.paths or DEFAULT_PATHS)]
        for rel, lines in sorted(ch.items()):
            f = root / rel
            if not f.is_file() or Path(rel).suffix.lower() not in EXTS:
                continue
            if rel.endswith(".php") and not rel.endswith(".blade.php"):
                continue
            if not any(rel.startswith(p) for p in prefixes):
                continue
            findings += lint_text(rel, f.read_text(encoding="utf-8", errors="replace"), token_patterns=tokens, only_lines=lines)
    else:
        for f in iter_files(args.paths or DEFAULT_PATHS, root):
            if f.suffix == ".php" and not f.name.endswith(".blade.php"):
                continue
            rel = str(f.relative_to(root)) if f.is_relative_to(root) else str(f)
            findings += lint_text(rel, f.read_text(encoding="utf-8", errors="replace"), token_patterns=tokens)

    for x in findings:
        print(f"{x.path}:{x.line}: {x.rule} {x.message}")
    if args.json:
        Path(args.json).write_text(json.dumps([asdict(x) for x in findings], ensure_ascii=False, indent=2), encoding="utf-8")
    if findings:
        print(f"ui-static-lint: FAIL ({len(findings)} finding(s)); fix or add `ui-lint-ignore: <reason>`", file=sys.stderr)
        return 1
    print("ui-static-lint: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
