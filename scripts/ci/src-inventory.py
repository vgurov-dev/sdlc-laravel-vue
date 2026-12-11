#!/usr/bin/env python3
"""src-inventory — режет сырой источник требований (ТЗ, inbox, замечания PO) на атомарные фразы SRC-NNN.

Инвентаризацию делает код, а не агент: агент склонен пересказывать и терять мелочи.
Каждый пункт списка / нумерованный пункт / предложение (≥ 4 слов) становится строкой с дословной цитатой.
Повторный запуск сохраняет уже проставленные `Maps to` (по нормализованной цитате) и дописывает новые фразы
со следующими номерами; исчезнувшие из источника фразы помечаются `removed-from-source` (не удаляются).

Usage:
  python3 scripts/ci/src-inventory.py --source docs/epic/<epic>/inbox/raw-requirements.md \
      --out docs/epic/<epic>/traceability/source-inventory.md
  python3 scripts/ci/src-inventory.py --source a.md --source b.txt --out … --check   # exit 1, если есть новые фразы

Колонку `Maps to` заполняет requirements-generator: FR/NFR ID, `out-of-scope: причина` или `Q-NNN`.
Проверяет её scripts/ci/validate-requirements-coverage.py (RC1).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROW_RE = re.compile(r"^\|\s*(SRC-\d{3,})\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$")
BULLET_RE = re.compile(r"^\s*(?:[-*•]|\d+[.)]|[a-zа-я][.)])\s+(.*)$", re.I)
SENT_SPLIT = re.compile(r"(?<=[.!?;])\s+(?=[A-ZА-ЯЁ«\"(])")


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[«»\"'`*_]", "", s)).strip().lower().rstrip(".;")


def statements(text: str) -> list[str]:
    out: list[str] = []
    para: list[str] = []

    def flush() -> None:
        if para:
            for s in SENT_SPLIT.split(" ".join(para)):
                s = s.strip()
                if len(s.split()) >= 4:
                    out.append(s)
            para.clear()

    in_code = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            flush()
            continue
        if in_code:
            continue
        if not line.strip() or line.lstrip().startswith(("#", "|", ">")) or re.fullmatch(r"\s*[-=*_]{3,}\s*", line):
            flush()
            continue
        m = BULLET_RE.match(line)
        if m:
            flush()
            para.append(m.group(1).strip())
            flush()
        else:
            para.append(line.strip())
    flush()
    # dedupe preserving order
    seen: set[str] = set()
    uniq = []
    for s in out:
        k = norm(s)
        if k not in seen:
            seen.add(k)
            uniq.append(s)
    return uniq


def read_existing(path: Path) -> list[tuple[str, str, str, str]]:
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = ROW_RE.match(line)
        if m:
            rows.append((m.group(1), m.group(2), m.group(3), m.group(4)))
    return rows


def build(sources: list[Path], out: Path) -> tuple[str, int]:
    existing = read_existing(out)
    by_quote = {norm(q): (sid, q, src, mp) for sid, q, src, mp in existing}
    next_n = max([int(r[0].split("-")[1]) for r in existing] or [0]) + 1
    rows: list[tuple[str, str, str, str]] = []
    present: set[str] = set()
    new = 0
    for src in sources:
        for s in statements(src.read_text(encoding="utf-8")):
            k = norm(s)
            present.add(k)
            if k in by_quote:
                sid, _q, _src, mp = by_quote[k]
                rows.append((sid, s.replace("|", "\\|"), str(src), mp))
            else:
                rows.append((f"SRC-{next_n:03d}", s.replace("|", "\\|"), str(src), "—"))
                next_n += 1
                new += 1
    for sid, q, src, mp in existing:
        if norm(q) not in present:
            mark = mp if mp.startswith("removed-from-source") else f"removed-from-source ({mp})"
            rows.append((sid, q, src, mark))
    rows.sort(key=lambda r: int(r[0].split("-")[1]))
    lines = [
        "# Source inventory",
        "",
        "Сгенерировано `scripts/ci/src-inventory.py` — не редактируйте цитаты руками; заполняйте только `Maps to`",
        "(FR/NFR ID, `out-of-scope: причина` или `Q-NNN`). Проверка: `validate-requirements-coverage.py` (RC1).",
        "",
        "| SRC-ID | Quote | Source | Maps to |",
        "| --- | --- | --- | --- |",
    ]
    lines += [f"| {sid} | {q} | {src} | {mp} |" for sid, q, src, mp in rows]
    return "\n".join(lines) + "\n", new


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", action="append", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--check", action="store_true", help="не писать файл; exit 1 если появились новые фразы")
    args = ap.parse_args(argv)
    for s in args.source:
        if not s.is_file():
            print(f"src-inventory: нет файла {s}", file=sys.stderr)
            return 2
    text, new = build(args.source, args.out)
    if args.check:
        print(f"src-inventory: новых фраз: {new}")
        return 1 if new else 0
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    print(f"src-inventory: {args.out} (новых фраз: {new})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
