#!/usr/bin/env python3
"""validate-acceptance — отчёт приёмки против замороженного чек-листа (fail-closed).

Файлы эпика:
  plans/acceptance-planner/acceptance-checklist.md   | ACC-ID | Req IDs | Priority | Criterion | How verified | Tests |
  plans/acceptance-generator/acceptance-report.md     | ACC-ID | Status | Result | Gap | Evidence |
  plans/acceptance-generator/customer-remarks-registry.md (опционально) | REM-ID | Source | Remark | Status | Owner | Ref |

Правила:
  AC1  чек-лист: уникальные ACC-NNN, Priority ∈ P0|P1|P2, непустые Req IDs и Criterion (≥ 10 символов)
  AC2  отчёт покрывает каждую строку чек-листа ровно один раз; лишних ACC-ID нет
  AC3  Status ∈ implemented|partial|not_implemented|not_verified|disputed
  AC4  Evidence для implemented|partial|disputed: хотя бы одна резолвящаяся ссылка — существующий путь
       в репозитории, ID теста из traceability-matrix/чек-листа, SHA коммита (7–40 hex) или URL;
       упомянутые пути docs/… / tests/… / src/… обязаны существовать
  AC5  P0: not_verified | not_implemented → fail всегда; partial | disputed → только с решением PO (Q-NNN | PO-…)
  AC6  любой статус ≠ implemented → непустой Gap (что именно не так / почему не проверено)
  AC7  реестр замечаний: open/carried без Owner или carried без Ref → fail

Usage:
  python3 scripts/ci/validate-acceptance.py --epic <epic> [--plan-only]
  python3 scripts/ci/validate-acceptance.py --from-diff origin/dev
--plan-only: только AC1 (до прогона приёмки). Без отчёта и без --plan-only — ошибка, если acceptance-generator
уже отмечен в events.log; иначе проверяется только чек-лист.
Exit 0 — ок, 1 — нарушения, 2 — ошибка запуска.
"""

from __future__ import annotations

import argparse
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

STATUSES = ("implemented", "partial", "not_implemented", "not_verified", "disputed")
CHECKLIST = "plans/acceptance-planner/acceptance-checklist.md"
REPORT = "plans/acceptance-generator/acceptance-report.md"
REMARKS = "plans/acceptance-generator/customer-remarks-registry.md"
ACC_RE = re.compile(r"^ACC-\d{3,}$")
SHA_RE = re.compile(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b")
URL_RE = re.compile(r"https?://\S+")
PATH_RE = re.compile(r"`?((?:docs|tests|src|scripts|app|database|routes|resources)/[^\s`,;)]+)`?")
TEST_ID_RE = re.compile(r"\b(?:SM|IT|REG|UT|PAR|E2E|NFR-T)-[A-Z0-9]+(?:-[A-Z0-9]+)*\b")
PO_REF_RE = re.compile(r"\b(?:Q-\d{3,}|PO-[A-Z0-9-]+)\b")
EMPTY = {"", "—", "-", "–", "…", "...", "n/a"}


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _rc():
    path = Path(__file__).with_name("validate-requirements-coverage.py")
    spec = importlib.util.spec_from_file_location("vrc_for_acceptance", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


RC = _rc()


def matrix_test_ids(epic_dir: Path) -> set[str]:
    ids: set[str] = set()
    for e in RC.load_matrix(epic_dir):
        for t in e.get("tests") or []:
            if isinstance(t, dict) and t.get("id"):
                ids.add(str(t["id"]))
    return ids


def parse_checklist(text: str, errors: list[str]) -> dict[str, dict]:
    tbl = RC.table_with(text, "ACC-ID", "Req IDs", "Priority", "Criterion")
    if not tbl:
        errors.append("AC1: в чек-листе нет таблицы `ACC-ID | Req IDs | Priority | Criterion | …`")
        return {}
    header, rows = tbl
    ix = {n: RC.col(header, n) for n in ("ACC-ID", "Req IDs", "Priority", "Criterion")}
    i_tests = RC.col(header, "Tests") if "tests" in [h.lower() for h in header] else None
    out: dict[str, dict] = {}
    for r in rows:
        if len(r) <= max(ix.values()):
            continue
        aid = r[ix["ACC-ID"]]
        if not ACC_RE.match(aid):
            continue
        if aid in out:
            errors.append(f"AC1: {aid} встречается в чек-листе дважды")
        prio = r[ix["Priority"]].upper()
        if prio not in ("P0", "P1", "P2"):
            errors.append(f"AC1: {aid}: Priority `{r[ix['Priority']]}` вне P0|P1|P2")
        if r[ix["Req IDs"]] in EMPTY:
            errors.append(f"AC1: {aid}: пустые Req IDs")
        if len(r[ix["Criterion"]].strip("«»\" ")) < 10:
            errors.append(f"AC1: {aid}: Criterion пуст или слишком короткий — нужна дословная формулировка")
        tests = set(TEST_ID_RE.findall(r[i_tests])) if i_tests is not None and len(r) > i_tests else set()
        out[aid] = {"priority": prio, "tests": tests}
    if not out:
        errors.append("AC1: чек-лист пуст — ни одной строки ACC-NNN")
    return out


def evidence_ok(ev: str, root: Path, known_tests: set[str], errors: list[str], aid: str) -> bool:
    ok = False
    for p in PATH_RE.findall(ev):
        p = p.rstrip(".")
        if "<" in p or "*" in p:
            continue
        if (root / p).exists():
            ok = True
        else:
            errors.append(f"AC4: {aid}: путь доказательства не найден: {p}")
    if any(t in known_tests for t in TEST_ID_RE.findall(ev)):
        ok = True
    if URL_RE.search(ev) or SHA_RE.search(ev):
        ok = True
    return ok


def validate(epic_dir: Path, root: Path, plan_only: bool = False) -> list[str]:
    errors: list[str] = []
    cl = epic_dir / CHECKLIST
    if not cl.is_file():
        return [f"AC1: нет {CHECKLIST}"]
    checklist = parse_checklist(cl.read_text(encoding="utf-8"), errors)
    if plan_only:
        return errors

    rep = epic_dir / REPORT
    if not rep.is_file():
        ev = epic_dir / "pipeline/events.log"
        if ev.is_file() and re.search(r"\|\s*stage_(?:enter|done)\s*\|\s*acceptance-(?:generator|auditor)\s*\|", ev.read_text(encoding="utf-8")):
            errors.append(f"AC2: acceptance-generator отмечен в events.log, но нет {REPORT}")
        return errors

    tbl = RC.table_with(rep.read_text(encoding="utf-8"), "ACC-ID", "Status", "Gap", "Evidence")
    if not tbl:
        return errors + ["AC2: в отчёте нет таблицы `ACC-ID | Status | Result | Gap | Evidence`"]
    header, rows = tbl
    ix = {n: RC.col(header, n) for n in ("ACC-ID", "Status", "Gap", "Evidence")}
    known_tests = matrix_test_ids(epic_dir) | {t for v in checklist.values() for t in v["tests"]}
    seen: dict[str, int] = {}
    for r in rows:
        if len(r) <= max(ix.values()):
            continue
        aid = r[ix["ACC-ID"]]
        if not ACC_RE.match(aid):
            continue
        seen[aid] = seen.get(aid, 0) + 1
        if aid not in checklist:
            errors.append(f"AC2: {aid} есть в отчёте, но нет в замороженном чек-листе")
            continue
        status = r[ix["Status"]].strip("` ").lower()
        gap, ev = r[ix["Gap"]], r[ix["Evidence"]]
        prio = checklist[aid]["priority"]
        if status not in STATUSES:
            errors.append(f"AC3: {aid}: статус `{status}` вне {'|'.join(STATUSES)}")
            continue
        if status in ("implemented", "partial", "disputed"):
            if ev in EMPTY or not evidence_ok(ev, root, known_tests, errors, aid):
                errors.append(f"AC4: {aid}: нет резолвящегося доказательства (путь / ID теста из матрицы / SHA / URL)")
        if status != "implemented" and gap in EMPTY:
            errors.append(f"AC6: {aid}: статус {status} без описания разрыва в Gap")
        if prio == "P0":
            if status in ("not_verified", "not_implemented"):
                errors.append(f"AC5: {aid} (P0) = {status} — приёмка не может быть пройдена")
            elif status in ("partial", "disputed") and not PO_REF_RE.search(gap):
                errors.append(f"AC5: {aid} (P0) = {status} без решения PO (Q-NNN / PO-…) в Gap")
    for aid in checklist:
        if seen.get(aid, 0) == 0:
            errors.append(f"AC2: {aid} из чек-листа не попал в отчёт")
        elif seen[aid] > 1:
            errors.append(f"AC2: {aid} в отчёте {seen[aid]} раза")

    reg = epic_dir / REMARKS
    if reg.is_file():
        tbl = RC.table_with(reg.read_text(encoding="utf-8"), "REM-ID", "Status", "Owner", "Ref")
        if not tbl:
            errors.append("AC7: в реестре замечаний нет таблицы `REM-ID | … | Status | Owner | Ref`")
        else:
            header, rows = tbl
            ix = {n: RC.col(header, n) for n in ("REM-ID", "Status", "Owner", "Ref")}
            for r in rows:
                if len(r) <= max(ix.values()) or not re.fullmatch(r"REM-\d{3,}", r[ix["REM-ID"]]):
                    continue
                rid, st = r[ix["REM-ID"]], r[ix["Status"]].lower()
                if st not in ("open", "closed", "carried"):
                    errors.append(f"AC7: {rid}: статус `{st}` вне open|closed|carried")
                if st in ("open", "carried") and r[ix["Owner"]] in EMPTY:
                    errors.append(f"AC7: {rid}: {st} без Owner")
                if st == "carried" and r[ix["Ref"]] in EMPTY:
                    errors.append(f"AC7: {rid}: carried без Ref (куда перенесено)")
    return errors


def epics_from_diff(base: str, root: Path) -> list[str]:
    out = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"], cwd=root, capture_output=True, text=True, check=True).stdout
    return sorted({m.group(1) for m in re.finditer(r"^docs/epic/([a-z0-9][a-z0-9-]*)/plans/acceptance-", out, re.M)})


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--epic", action="append", default=[])
    ap.add_argument("--from-diff", metavar="BASE")
    ap.add_argument("--plan-only", action="store_true")
    ap.add_argument("--root")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve() if args.root else repo_root()
    epics = list(args.epic)
    if args.from_diff:
        try:
            epics += epics_from_diff(args.from_diff, root)
        except subprocess.CalledProcessError as e:
            print(f"acceptance: git diff failed: {e.stderr.strip()}", file=sys.stderr)
            return 2
    if not epics:
        print("acceptance: нет эпиков с артефактами приёмки — OK")
        return 0
    failed = False
    for epic in sorted(set(epics)):
        d = root / "docs/epic" / epic
        if not d.is_dir():
            print(f"acceptance: нет docs/epic/{epic}", file=sys.stderr)
            return 2
        errs = validate(d, root, args.plan_only)
        print(f"acceptance: {epic}: {'FAIL' if errs else 'OK'}")
        for e in errs:
            print(f"  - {e}")
        failed |= bool(errs)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
