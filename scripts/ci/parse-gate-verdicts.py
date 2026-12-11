#!/usr/bin/env python3
"""Build markdown for PR comment «Вердикты гейтов» from an increment verdicts.yaml (docflow v2).

Last entry per gate wins (spec / code / acceptance). Stdlib only: a line parser for the
verdicts.yaml shape (docs/templates/module/increments/001/verdicts.yaml).

Usage::

    python3 scripts/ci/parse-gate-verdicts.py <docs/modules/<module>/increments/<NNN>/verdicts.yaml>
    python3 scripts/ci/parse-gate-verdicts.py --missing

The path must live under ``$WORKSPACE_ROOT/docs`` (default: cwd). Symlinks and files over
1 MiB are rejected so a PR cannot leak arbitrary file contents into the comment.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

MAX_BYTES = 1 << 20
GATES = ("spec", "code", "acceptance")
VALID = frozenset({"approved", "rejected", "blocked"})
GATE_RE = re.compile(r"^\s*-\s*gate:\s*['\"]?([a-z]+)")
FIELD_RE = re.compile(r"^\s+(verdict|sha):\s*['\"]?([^'\"#\s]+)")
FINDING_RE = re.compile(r"^\s+-\s*id:\s*\S+")


def parse(text: str) -> dict[str, dict]:
    """gate -> {verdict, sha, findings}. Last entry per gate wins."""
    out: dict[str, dict] = {}
    cur: dict | None = None
    for line in text.splitlines():
        m = GATE_RE.match(line)
        if m:
            cur = {"verdict": "", "sha": "", "findings": 0}
            out[m.group(1)] = cur
            continue
        if cur is None:
            continue
        f = FIELD_RE.match(line)
        if f and not cur[f.group(1)]:
            cur[f.group(1)] = f.group(2)
        elif FINDING_RE.match(line):
            cur["findings"] += 1
    return out


def display_path(path: Path) -> str:
    parts = path.as_posix().split("/")
    return "/".join(parts[parts.index("docs"):]) if "docs" in parts else path.as_posix()


def missing_markdown(path: str = "") -> str:
    where = f"Файл `{path}` не найден на этом ref." if path else \
        "В диффе PR нет путей `docs/modules/<module>/increments/<NNN>/`."
    return f"""## Вердикты гейтов (docflow v2)

_{where}_ Вердикты пишутся в `docs/modules/<module>/increments/<NNN>/verdicts.yaml` (docs/process/audit-gates.md).
"""


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: parse-gate-verdicts.py <verdicts.yaml>|--missing", file=sys.stderr)
        return 2
    if sys.argv[1] == "--missing":
        print(missing_markdown())
        return 0
    raw = Path(sys.argv[1])
    if raw.is_symlink():
        print(f"Refusing to follow symlink: '{raw}'", file=sys.stderr)
        return 2
    root = Path(os.environ.get("WORKSPACE_ROOT", os.getcwd())).resolve()
    resolved = raw.resolve()
    try:
        resolved.relative_to(root / "docs")
    except ValueError:
        print(f"Refusing to read outside {root}/docs: '{raw}'", file=sys.stderr)
        return 2
    if not resolved.is_file():
        print(missing_markdown(display_path(raw)))
        return 0
    if resolved.stat().st_size > MAX_BYTES:
        print(f"verdicts.yaml too large (> {MAX_BYTES} bytes); refusing to read.", file=sys.stderr)
        return 2
    by_gate = parse(resolved.read_text(encoding="utf-8", errors="replace"))
    print("## Вердикты гейтов (docflow v2)")
    print()
    print(f"_Автоматически из `{display_path(resolved)}` (последняя запись на гейт)._")
    print()
    print("| Гейт | Вердикт | SHA | Findings |")
    print("| --- | --- | --- | --- |")
    for g in GATES:
        e = by_gate.get(g)
        if not e:
            print(f"| {g} | **n/a** | — | — |")
            continue
        v = e["verdict"]
        cell = f"**{v}**" if v in VALID else f"**{v or '—'}** _(invalid — approved/rejected/blocked)_"
        print(f"| {g} | {cell} | `{e['sha'] or '—'}` | {e['findings']} |")
    print()
    print("_Release: `validate-verdicts.py --release-ready` (детерминированно, без LLM)._")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
