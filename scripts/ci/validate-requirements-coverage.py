#!/usr/bin/env python3
"""validate-requirements-coverage — детерминированная полнота требований эпика (fail-closed).

Цепочка: SRC (атомарные фразы ТЗ) → FR/NFR → строка traceability-matrix → тест | waiver → строка чек-листа приёмки.
Мелкие требования теряются, когда их пересказывают; этот валидатор не даёт потерять ни один ID.

Правила:
  RC1  каждая строка `traceability/source-inventory.md` (SRC-NNN) замаплена: FR/NFR ID из эпика,
       `out-of-scope: <причина>` или вопрос `Q-NNN`; ссылки на несуществующие FR/NFR — ошибка
  RC2  каждый FR/NFR ID эпика есть в traceability-matrix.yaml (`entries[].fr` / `nfr`)
  RC3  (stage qa|acceptance) каждая строка матрицы — любой tier, не только P0 — имеет tests или waiver
  RC4  (stage acceptance-plan|acceptance) каждый FR/NFR ID (кроме waiver «out-of-scope») есть в колонке
       Req IDs чек-листа `plans/acceptance-planner/acceptance-checklist.md`
  RC5  (stage acceptance-plan|acceptance) чек-лист не ссылается на несуществующие FR/NFR/SRC (фантомы)
  RC6  матрица ссылается только на существующие FR/NFR (фантомы в матрице)

Источники ID эпика: REQUIREMENTS.md, traceability/normative-fr-catalog.md, traceability/nfr-matrix.md.
Строку с `coverage-ignore` (например `<!-- coverage-ignore: ссылка на родительский эпик -->`) валидатор пропускает.

Usage:
  python3 scripts/ci/validate-requirements-coverage.py --epic <epic> [--stage requirements|acceptance-plan|qa|acceptance]
  python3 scripts/ci/validate-requirements-coverage.py --from-diff origin/dev
Без --stage стадия выводится из events.log (requirements-generator|auditor / acceptance-planner / qa-auditor /
acceptance-*); пока requirements-generator не закончил — эпик пропускается (draft).
Exit 0 — ок, 1 — нарушения, 2 — ошибка запуска.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None  # type: ignore

REQ_ID_RE = re.compile(r"\b(N?FR)-?(\d+(?:\.\d+)*)\b")
SRC_ID_RE = re.compile(r"\bSRC-\d{3,}\b")
Q_RE = re.compile(r"\bQ-\d{3,}\b")
OOS_RE = re.compile(r"(?i)\b(out[- ]of[- ]scope|вне скоупа|вне объёма)\b")
IGNORE_MARK = "coverage-ignore"
STAGES = ("requirements", "acceptance-plan", "qa", "acceptance")
REQ_SOURCES = ("REQUIREMENTS.md", "traceability/normative-fr-catalog.md", "traceability/nfr-matrix.md")
CHECKLIST = "plans/acceptance-planner/acceptance-checklist.md"
MATRIX = "traceability/traceability-matrix.yaml"
INVENTORY = "traceability/source-inventory.md"


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def norm(kind: str, num: str) -> str:
    return f"{kind.upper()}-{num}"


def req_ids(text: str) -> set[str]:
    return {norm(k, n) for k, n in REQ_ID_RE.findall(text)}


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def md_tables(text: str) -> list[tuple[list[str], list[list[str]]]]:
    """Markdown tables → [(header, rows)] (separator row dropped)."""
    out: list[tuple[list[str], list[list[str]]]] = []
    block: list[str] = []
    for line in text.splitlines() + [""]:
        if line.strip().startswith("|"):
            block.append(line)
            continue
        if len(block) >= 2 and re.fullmatch(r"[\s|:-]+", block[1]):
            out.append((split_row(block[0]), [split_row(b) for b in block[2:]]))
        block = []
    return out


def table_with(text: str, *cols: str) -> tuple[list[str], list[list[str]]] | None:
    for header, rows in md_tables(text):
        low = [h.lower() for h in header]
        if all(any(c.lower() == h for h in low) for c in cols):
            return header, rows
    return None


def col(header: list[str], name: str) -> int:
    return [h.lower() for h in header].index(name.lower())


def epic_requirements(epic_dir: Path) -> set[str]:
    ids: set[str] = set()
    for rel in REQ_SOURCES:
        f = epic_dir / rel
        if not f.is_file():
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            if IGNORE_MARK in line:
                continue
            ids |= req_ids(line)
    return ids


def load_matrix(epic_dir: Path) -> list[dict]:
    f = epic_dir / MATRIX
    if not f.is_file():
        return []
    if yaml is None:
        raise RuntimeError("PyYAML required: pip install pyyaml")
    data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
    entries = data.get("entries") or []
    return [e for e in entries if isinstance(e, dict)]


def entry_ids(entry: dict) -> set[str]:
    out: set[str] = set()
    for key in ("fr", "nfr"):
        v = entry.get(key)
        for item in (v if isinstance(v, list) else [v]):
            if item:
                out |= req_ids(str(item))
    return out


def infer_stage(epic_dir: Path) -> str:
    ev = epic_dir / "pipeline/events.log"
    text = ev.read_text(encoding="utf-8") if ev.is_file() else ""

    def done(role: str) -> bool:
        return re.search(rf"\|\s*stage_done\s*\|\s*{re.escape(role)}\s*\|", text) is not None

    if done("acceptance-generator") or done("acceptance-auditor"):
        return "acceptance"
    if done("qa-auditor"):
        return "qa"
    if done("acceptance-planner"):
        return "acceptance-plan"
    if done("requirements-auditor") or done("requirements-generator"):
        return "requirements"
    return "draft"  # требования ещё пишутся — авто-режим не проверяет


def validate(epic_dir: Path, stage: str | None = None) -> tuple[str, list[str]]:
    stage = stage or infer_stage(epic_dir)
    errors: list[str] = []
    if stage == "draft":
        return stage, []
    reqs = epic_requirements(epic_dir)
    if not reqs:
        return stage, [f"нет ни одного FR/NFR ID в {', '.join(REQ_SOURCES)} — нечего покрывать (fail-closed)"]

    # RC1 source inventory
    inv = epic_dir / INVENTORY
    src_ids: set[str] = set()
    if inv.is_file():
        tbl = table_with(inv.read_text(encoding="utf-8"), "SRC-ID", "Maps to")
        if not tbl:
            errors.append(f"RC1: {INVENTORY}: нет таблицы с колонками `SRC-ID | … | Maps to`")
        else:
            header, rows = tbl
            i_id, i_map = col(header, "SRC-ID"), col(header, "Maps to")
            for r in rows:
                if len(r) <= max(i_id, i_map) or not SRC_ID_RE.fullmatch(r[i_id]):
                    continue
                sid, target = r[i_id], r[i_map]
                src_ids.add(sid)
                refs = req_ids(target)
                if not target or target in ("—", "-", "…"):
                    errors.append(f"RC1: {sid} не замаплен (FR/NFR, `out-of-scope: причина` или Q-NNN)")
                elif OOS_RE.search(target):
                    if not re.search(r":\s*\S", target):
                        errors.append(f"RC1: {sid}: out-of-scope без причины")
                elif not refs and not Q_RE.search(target):
                    errors.append(f"RC1: {sid}: `{target[:40]}` — не FR/NFR, не out-of-scope и не Q-NNN")
                for ref in sorted(refs - reqs):
                    errors.append(f"RC1: {sid} → {ref}, но {ref} не определён в требованиях эпика")

    # RC2 / RC3 / RC6 matrix
    entries = load_matrix(epic_dir)
    if not entries:
        errors.append(f"RC2: нет {MATRIX} или в нём нет entries")
    in_matrix: set[str] = set()
    oos: set[str] = set()
    for idx, e in enumerate(entries):
        ids = entry_ids(e)
        in_matrix |= ids
        label = ", ".join(sorted(ids)) or f"entries[{idx}]"
        if e.get("waiver") and OOS_RE.search(str(e.get("waiver"))):
            oos |= ids
        for ref in sorted(ids - reqs):
            errors.append(f"RC6: матрица ссылается на {ref}, которого нет в требованиях эпика")
        if stage in ("qa", "acceptance") and not (e.get("tests") or e.get("waiver")):
            errors.append(f"RC3: {label} (tier {e.get('tier', '?')}) без tests и без waiver — мелкие требования тоже тестируются")
    for rid in sorted(reqs - in_matrix):
        errors.append(f"RC2: {rid} нет в {MATRIX}")

    # RC4 / RC5 acceptance checklist
    if stage in ("acceptance-plan", "acceptance"):
        cl = epic_dir / CHECKLIST
        if not cl.is_file():
            errors.append(f"RC4: нет {CHECKLIST} (acceptance-planner)")
        else:
            tbl = table_with(cl.read_text(encoding="utf-8"), "ACC-ID", "Req IDs")
            if not tbl:
                errors.append(f"RC4: {CHECKLIST}: нет таблицы `ACC-ID | Req IDs | …`")
            else:
                header, rows = tbl
                i_id, i_req = col(header, "ACC-ID"), col(header, "Req IDs")
                covered: set[str] = set()
                for r in rows:
                    if len(r) <= max(i_id, i_req) or not re.fullmatch(r"ACC-\d{3,}", r[i_id]):
                        continue
                    refs = req_ids(r[i_req])
                    covered |= refs
                    for ref in sorted(refs - reqs):
                        errors.append(f"RC5: {r[i_id]} ссылается на {ref}, которого нет в требованиях (фантом)")
                    for sref in sorted(set(SRC_ID_RE.findall(r[i_req])) - src_ids) if src_ids else []:
                        errors.append(f"RC5: {r[i_id]} ссылается на {sref}, которого нет в source-inventory")
                for rid in sorted(reqs - covered - oos):
                    errors.append(f"RC4: {rid} не покрыт ни одной строкой чек-листа приёмки")
    return stage, errors


def epics_from_diff(base: str, root: Path) -> list[str]:
    out = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"], cwd=root, capture_output=True, text=True, check=True).stdout
    epics = sorted({m.group(1) for m in re.finditer(r"^docs/epic/([a-z0-9][a-z0-9-]*)/", out, re.M)})
    return [e for e in epics if (root / "docs/epic" / e / MATRIX).is_file() or (root / "docs/epic" / e / "REQUIREMENTS.md").is_file()]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--epic", action="append", default=[])
    ap.add_argument("--from-diff", metavar="BASE")
    ap.add_argument("--stage", choices=STAGES)
    ap.add_argument("--root")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve() if args.root else repo_root()
    epics = list(args.epic)
    if args.from_diff:
        try:
            epics += epics_from_diff(args.from_diff, root)
        except subprocess.CalledProcessError as e:
            print(f"requirements-coverage: git diff failed: {e.stderr.strip()}", file=sys.stderr)
            return 2
    if not epics:
        print("requirements-coverage: нет эпиков для проверки — OK")
        return 0
    failed = False
    for epic in sorted(set(epics)):
        d = root / "docs/epic" / epic
        if not d.is_dir():
            print(f"requirements-coverage: нет docs/epic/{epic}", file=sys.stderr)
            return 2
        stage, errs = validate(d, args.stage)
        if errs:
            failed = True
            print(f"requirements-coverage: {epic} (stage={stage}): FAIL")
            for e in errs:
                print(f"  - {e}")
        else:
            print(f"requirements-coverage: {epic} (stage={stage}): OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
