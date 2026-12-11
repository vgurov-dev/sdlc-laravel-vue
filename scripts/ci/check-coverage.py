#!/usr/bin/env python3
"""Coverage gate for PHPUnit Clover reports (stage 2, reusable-php-quality.yml).

Usage:
  check-coverage.py CLOVER.xml --min 75 [--summary FILE]
                    [--diff-base origin/main --diff-min 80 --root src]

* Total line coverage = covered statements / statements from <project><metrics>.
* --diff-base: also checks coverage of PHP lines added/changed vs the base ref
  (`git diff -U0 BASE...HEAD`), so a PR cannot add untested code while the total stays green.
  Paths in Clover are absolute; they are matched by suffix against repo-relative diff paths.
Exit 1 when a threshold is not met, 2 on bad input.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def parse_clover(path: Path) -> tuple[int, int, dict[str, dict[int, int]]]:
    """Return (statements, covered, {file: {line: hits}}) for statement lines."""
    root = ET.parse(path).getroot()
    project = root.find("project")
    if project is None:
        raise ValueError("no <project> in clover report")
    files: dict[str, dict[int, int]] = {}
    for f in project.iter("file"):
        name = f.get("name") or ""
        lines = files.setdefault(name, {})
        for line in f.findall("line"):
            if line.get("type") == "stmt":
                lines[int(line.get("num", "0"))] = int(line.get("count", "0"))
    metrics = project.find("metrics")
    if metrics is not None and metrics.get("statements") is not None:
        statements = int(metrics.get("statements", "0"))
        covered = int(metrics.get("coveredstatements", "0"))
    else:
        statements = sum(len(v) for v in files.values())
        covered = sum(1 for v in files.values() for c in v.values() if c > 0)
    return statements, covered, files


def parse_diff(text: str) -> dict[str, set[int]]:
    """Added/changed line numbers per file from `git diff -U0` output."""
    changed: dict[str, set[int]] = {}
    current: str | None = None
    for line in text.splitlines():
        if line.startswith("+++ "):
            target = line[4:].strip()
            current = None if target == "/dev/null" else target.removeprefix("b/")
            if current is not None:
                changed.setdefault(current, set())
            continue
        m = HUNK.match(line)
        if m and current is not None:
            start, count = int(m.group(1)), int(m.group(2) or "1")
            changed[current].update(range(start, start + count))
    return changed


def diff_coverage(files: dict[str, dict[int, int]], changed: dict[str, set[int]]) -> tuple[int, int, list[str]]:
    total = covered = 0
    uncovered: list[str] = []
    for rel, lines in changed.items():
        if not rel.endswith(".php"):
            continue
        match = next((lines_map for name, lines_map in files.items() if name.replace("\\", "/").endswith("/" + rel) or name == rel), None)
        if match is None:
            continue
        for num in sorted(lines):
            if num in match:
                total += 1
                if match[num] > 0:
                    covered += 1
                else:
                    uncovered.append(f"{rel}:{num}")
    return total, covered, uncovered


def pct(covered: int, total: int) -> float:
    return 100.0 if total == 0 else covered * 100.0 / total


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("clover", type=Path)
    ap.add_argument("--min", type=float, default=75.0, help="minimum total line coverage %%")
    ap.add_argument("--diff-base", default="", help="git ref to diff against (e.g. origin/main)")
    ap.add_argument("--diff-min", type=float, default=0.0, help="minimum coverage %% of changed PHP lines")
    ap.add_argument("--root", default="", help="app dir relative to repo root (diff paths are stripped of it)")
    ap.add_argument("--diff-file", type=Path, help="read diff from file instead of git (tests)")
    ap.add_argument("--summary", default="", help="append a markdown summary (e.g. $GITHUB_STEP_SUMMARY)")
    args = ap.parse_args(argv)

    if not args.clover.is_file():
        print(f"check-coverage: missing {args.clover}", file=sys.stderr)
        return 2
    try:
        statements, covered, files = parse_clover(args.clover)
    except (ET.ParseError, ValueError) as exc:
        print(f"check-coverage: bad clover: {exc}", file=sys.stderr)
        return 2

    ok = True
    total_pct = pct(covered, statements)
    lines = [f"| total lines | {covered}/{statements} | {total_pct:.2f}% | ≥ {args.min:g}% |"]
    if total_pct + 1e-9 < args.min:
        ok = False
        print(f"check-coverage: FAIL total {total_pct:.2f}% < {args.min:g}%")
    else:
        print(f"check-coverage: total {total_pct:.2f}% (min {args.min:g}%)")

    if args.diff_base or args.diff_file:
        if args.diff_file:
            text = args.diff_file.read_text(encoding="utf-8")
        else:
            text = subprocess.run(
                ["git", "diff", "-U0", f"{args.diff_base}...HEAD", "--", "*.php"],
                check=True, capture_output=True, text=True,
            ).stdout
        changed = parse_diff(text)
        prefix = args.root.strip("/") + "/" if args.root else ""
        changed = {k.removeprefix(prefix): v for k, v in changed.items()}
        d_total, d_cov, uncovered = diff_coverage(files, changed)
        d_pct = pct(d_cov, d_total)
        lines.append(f"| changed lines | {d_cov}/{d_total} | {d_pct:.2f}% | ≥ {args.diff_min:g}% |")
        if d_total and d_pct + 1e-9 < args.diff_min:
            ok = False
            print(f"check-coverage: FAIL changed lines {d_pct:.2f}% < {args.diff_min:g}%; uncovered: {', '.join(uncovered[:30])}")
        else:
            print(f"check-coverage: changed lines {d_pct:.2f}% ({d_cov}/{d_total})")

    if args.summary:
        with open(args.summary, "a", encoding="utf-8") as fh:
            fh.write("### Coverage gate\n\n| scope | covered | % | threshold |\n|---|---|---|---|\n" + "\n".join(lines) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
