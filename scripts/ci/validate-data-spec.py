#!/usr/bin/env python3
"""validate-data-spec — требование → концепт данных → поле контракта → колонка БД → копии → тесты (fail-closed).

Data spec эпика: docs/epic/<epic>/traceability/data-spec.yaml (шаблон docs/templates/module/data-spec.yaml,
схема docs/process/schemas/data-spec.schema.json, процесс docs/process/data-spec.md).

Режимы:
  plan   (contracts-auditor) — только документы:
    DS1  форма: version, epic, concepts[] с id DC-*, fr[], meaning, owner{kind,ref}; kind ∈ column|derived|external
    DS2  полнота: каждый FR эпика (REQUIREMENTS.md / normative-fr-catalog.md) — в concepts[].fr или в
         non_data_fr{FR: причина}; концепт ссылается только на существующие FR (без фантомов)
    DS3  один владелец: ref колонки (table.column) владеет ровно один концепт; derived — derived_from на
         существующие концепты и формула/описание; external — source
    DS4  копии (store/ref/sync обязательны): у каждой копии parity_test; если владелец derived или
         owner.generated — refresh_required: true
    DS5  тесты: tests[] / behavior_test / parity_test существуют в traceability-matrix.yaml (или в коде в impl);
         у derived обязателен behavior_test
    DS6  контракт: contract[].file существует (относительно эпика) и упоминает contract[].field
  impl   (backend-auditor, qa) — plan + код:
    DI1  колонка владельца существует: --schema-json (выгрузка information_schema: [{table_name,column_name}])
         или grep миграций src/database/migrations (Schema::create/table('<table>') … '<column>')
    DI2  readers[] существуют и упоминают поле (имя колонки или contract field)
    DI3  forbid_literals[] не встречаются в src/ вне allow_in[] / файлов владельца
    DI4  обратная проверка: колонки, добавленные миграциями из диффа (--base), принадлежат концепту или
         перечислены в non_data_columns{table.column: причина}
    DI5  tests/behavior_test/parity_test находятся в матрице или в коде (tests/, src/tests/)
  merge  (release) — plan + слияние концептов в docs/arch/data-dictionary.yaml:
    DM1  тот же DC-ID из другого эпика с другим owner.ref — конфликт (если нет supersedes: <DC-ID>)
    DM2  один table.column — один владелец во всём словаре
    --check: не писать, exit 1 если словарь устарел
  auto   (CI) — impl, если в events.log эпика есть stage_done backend-generator|backend-auditor, иначе plan

Usage:
  python3 scripts/ci/validate-data-spec.py --epic <epic> --mode plan|impl|merge [--base origin/dev]
      [--schema-json db-columns.json] [--check] [--root .]
  python3 scripts/ci/validate-data-spec.py --from-diff origin/dev --mode plan   # эпики с изменённым data-spec
Нет data-spec.yaml — эпик пропускается (стадия contracts ещё не дошла; обязательность проверяет artifact gate).
Exit 0 — ок, 1 — нарушения, 2 — ошибка запуска.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

SPEC = "traceability/data-spec.yaml"
DICTIONARY = "docs/arch/data-dictionary.yaml"
DC_RE = re.compile(r"^DC-[A-Z0-9][A-Z0-9-]*$")
COL_REF_RE = re.compile(r"^[a-z_][a-z0-9_]*\.[a-z_][a-z0-9_]*$")
KINDS = ("column", "derived", "external")
SYNCS = ("event", "job", "trigger", "on_read")
TOP_KEYS = {"version", "epic", "module", "non_data_fr", "non_data_columns", "concepts"}  # module — docflow v2
CONCEPT_KEYS = {"id", "fr", "meaning", "owner", "contract", "readers", "forbid_literals", "allow_in", "tests",
                "behavior_test", "supersedes", "copies"}
OWNER_KEYS = {"kind", "ref", "type", "constraints", "generated", "derived_from", "formula", "source"}
COPY_KEYS = {"store", "ref", "sync", "refresh_required", "parity_test"}
MIG_TABLE_RE = re.compile(r"Schema::(?:create|table)\(\s*['\"]([a-z0-9_]+)['\"]")
MIG_COL_RE = re.compile(
    r"\$table->(?!index|unique|primary|foreign|dropColumn|dropIndex|dropForeign|renameColumn|timestamps|softDeletes|"
    r"rememberToken|id\(\)|morphs|nullableMorphs)[a-zA-Z]+\(\s*['\"]([a-z0-9_]+)['\"]"
)


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _coverage():
    name = "vrc_for_data_spec"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name("validate-requirements-coverage.py"))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def as_list(v: Any) -> list:
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def load_spec(epic_dir: Path) -> dict | None:
    p = epic_dir / SPEC
    if not p.is_file():
        return None
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{p}: корень должен быть mapping")
    return data


def matrix_test_ids(epic_dir: Path) -> set[str]:
    ids: set[str] = set()
    for e in _coverage().load_matrix(epic_dir):
        for t in as_list(e.get("tests")):
            if isinstance(t, dict) and t.get("id"):
                ids.add(str(t["id"]))
            elif isinstance(t, str):
                ids.add(t)
    return ids


def concept_tests(c: dict) -> list[tuple[str, str]]:
    out = [(str(t), "tests") for t in as_list(c.get("tests"))]
    if c.get("behavior_test"):
        out.append((str(c["behavior_test"]), "behavior_test"))
    for i, cp in enumerate(as_list(c.get("copies"))):
        if isinstance(cp, dict) and cp.get("parity_test"):
            out.append((str(cp["parity_test"]), f"copies[{i}].parity_test"))
    return out


def validate_plan(epic_dir: Path, spec: dict, *, tests_in_code: set[str] | None = None) -> list[str]:
    errs: list[str] = []
    cov = _coverage()
    if spec.get("version") != 1:
        errs.append("DS1: version должен быть 1")
    if not (spec.get("epic") or spec.get("module")):
        errs.append("DS1: нет epic (или module для docflow v2)")
    for k in sorted(set(spec) - TOP_KEYS):
        errs.append(f"DS1: неизвестный ключ {k} (схема docs/process/schemas/data-spec.schema.json)")
    concepts = spec.get("concepts")
    if not isinstance(concepts, list) or not concepts:
        errs.append("DS1: concepts[] пуст — эпик без данных не пишет data-spec (стадию отмечают skipped в events.log)")
        concepts = []
    epic_fr = {r for r in cov.epic_requirements(epic_dir) if r.startswith("FR-")}
    non_data = spec.get("non_data_fr") or {}
    if not isinstance(non_data, dict):
        errs.append("DS1: non_data_fr должен быть mapping FR → причина")
        non_data = {}
    for fr, why in non_data.items():
        if not str(why or "").strip():
            errs.append(f"DS2: non_data_fr.{fr} без причины")
        if fr not in epic_fr:
            errs.append(f"DS2: non_data_fr.{fr} — такого FR нет в эпике")
    ids: dict[str, dict] = {}
    owners: dict[str, str] = {}
    covered: set[str] = set()
    mtests = matrix_test_ids(epic_dir)
    known_tests = mtests | (tests_in_code or set())
    for i, c in enumerate(concepts):
        ctx = f"concepts[{i}]"
        if not isinstance(c, dict):
            errs.append(f"DS1: {ctx} не mapping")
            continue
        cid = str(c.get("id") or "")
        if not DC_RE.match(cid):
            errs.append(f"DS1: {ctx}.id «{cid}» не DC-*")
        elif cid in ids:
            errs.append(f"DS1: дубликат {cid}")
        ids[cid] = c
        ctx = cid or ctx
        for k in sorted(set(c) - CONCEPT_KEYS):
            errs.append(f"DS1: {ctx}: неизвестный ключ {k}")
        frs = [str(f) for f in as_list(c.get("fr"))]
        if not frs:
            errs.append(f"DS2: {ctx} без fr[]")
        for f in frs:
            if f not in epic_fr:
                errs.append(f"DS2: {ctx} ссылается на несуществующий {f}")
            covered.add(f)
        if not str(c.get("meaning") or "").strip():
            errs.append(f"DS1: {ctx} без meaning")
        owner = c.get("owner")
        if not isinstance(owner, dict):
            errs.append(f"DS1: {ctx} без owner")
            continue
        kind = owner.get("kind")
        for k in sorted(set(owner) - OWNER_KEYS):
            errs.append(f"DS1: {ctx}.owner: неизвестный ключ {k}")
        if kind not in KINDS:
            errs.append(f"DS1: {ctx}.owner.kind «{kind}» не из {KINDS}")
        ref = str(owner.get("ref") or "")
        if kind == "column":
            if not COL_REF_RE.match(ref):
                errs.append(f"DS3: {ctx}.owner.ref «{ref}» — ожидается table.column")
            elif ref in owners:
                errs.append(f"DS3: {ref} принадлежит двум концептам: {owners[ref]} и {ctx}")
            else:
                owners[ref] = ctx
            if not owner.get("type"):
                errs.append(f"DS1: {ctx}.owner.type не указан")
        elif kind == "derived":
            if not as_list(owner.get("derived_from")):
                errs.append(f"DS3: {ctx} derived без derived_from")
            if not str(owner.get("formula") or owner.get("ref") or "").strip():
                errs.append(f"DS3: {ctx} derived без formula/ref (accessor, view, query)")
            if not c.get("behavior_test"):
                errs.append(f"DS5: {ctx} derived без behavior_test")
        elif kind == "external":
            if not str(owner.get("source") or "").strip():
                errs.append(f"DS3: {ctx} external без source")
        for j, cp in enumerate(as_list(c.get("copies"))):
            cctx = f"{ctx}.copies[{j}]"
            if not isinstance(cp, dict):
                errs.append(f"DS4: {cctx} не mapping")
                continue
            for k in ("store", "ref", "sync"):
                if not cp.get(k):
                    errs.append(f"DS4: {cctx} без {k}")
            if cp.get("sync") and cp["sync"] not in SYNCS:
                errs.append(f"DS4: {cctx}.sync «{cp['sync']}» не из {SYNCS}")
            for k in sorted(set(cp) - COPY_KEYS):
                errs.append(f"DS1: {cctx}: неизвестный ключ {k}")
            if not cp.get("parity_test"):
                errs.append(f"DS4: {cctx} без parity_test — копия без теста паритета расходится молча")
            if (kind == "derived" or owner.get("generated")) and cp.get("refresh_required") is not True:
                errs.append(f"DS4: {cctx} копия вычисляемого значения — нужен refresh_required: true")
        for tid, where in concept_tests(c):
            if tid not in known_tests:
                errs.append(f"DS5: {ctx}.{where} {tid} нет в traceability-matrix.yaml" + (" и в коде" if tests_in_code is not None else ""))
        if not as_list(c.get("tests")) and not c.get("behavior_test"):
            errs.append(f"DS5: {ctx} без tests/behavior_test")
        for j, ct in enumerate(as_list(c.get("contract"))):
            if not isinstance(ct, dict) or not ct.get("file") or not ct.get("field"):
                errs.append(f"DS6: {ctx}.contract[{j}] нужны file и field")
                continue
            f = epic_dir / str(ct["file"])
            if not f.is_file():
                errs.append(f"DS6: {ctx}.contract[{j}] файл {ct['file']} не найден")
            elif not re.search(rf"(?<![\w]){re.escape(str(ct['field']))}(?![\w])", f.read_text(encoding="utf-8")):
                errs.append(f"DS6: {ctx}.contract[{j}] поле «{ct['field']}» не упомянуто в {ct['file']}")
    for i, c in enumerate(concepts):
        if isinstance(c, dict) and isinstance(c.get("owner"), dict):
            for d in as_list(c["owner"].get("derived_from")):
                if str(d) not in ids:
                    errs.append(f"DS3: {c.get('id')} derived_from {d} — нет такого концепта")
    for fr in sorted(epic_fr - covered - set(non_data)):
        errs.append(f"DS2: {fr} не покрыт ни концептом, ни non_data_fr")
    return errs


# ---------------------------------------------------------------- impl

def migration_columns(text: str) -> set[str]:
    """table.column из текста миграции Laravel (по блокам Schema::create/table)."""
    out: set[str] = set()
    parts = MIG_TABLE_RE.split(text)
    # parts: [pre, table1, body1, table2, body2, ...]
    for k in range(1, len(parts) - 1, 2):
        table, body = parts[k], parts[k + 1]
        for col_name in MIG_COL_RE.findall(body):
            out.add(f"{table}.{col_name}")
    return out


def db_columns(root: Path, src: Path, schema_json: Path | None) -> set[str]:
    if schema_json:
        rows = json.loads(schema_json.read_text(encoding="utf-8"))
        return {f"{r['table_name']}.{r['column_name']}".lower() for r in rows}
    cols: set[str] = set()
    for m in sorted((root / src / "database/migrations").glob("*.php")):
        cols |= migration_columns(m.read_text(encoding="utf-8", errors="replace"))
    return cols


def new_migration_columns(root: Path, src: Path, base: str) -> set[str]:
    try:
        out = subprocess.run(
            ["git", "diff", "--name-only", "--diff-filter=AM", f"{base}...HEAD", "--", f"{src}/database/migrations"],
            cwd=root, capture_output=True, text=True, check=True,
        ).stdout
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        raise RuntimeError(f"git diff {base}: {exc}") from exc
    cols: set[str] = set()
    for rel in out.split():
        p = root / rel
        if p.is_file():
            cols |= migration_columns(p.read_text(encoding="utf-8", errors="replace"))
    return cols


def tests_in_code(root: Path, ids: set[str], src: Path) -> set[str]:
    found: set[str] = set()
    dirs = [d for d in (root / "tests", root / src / "tests") if d.is_dir()]
    if not ids or not dirs:
        return found
    pat = re.compile("|".join(re.escape(i) for i in sorted(ids)))
    for d in dirs:
        for f in d.rglob("*"):
            if f.is_file() and f.suffix in {".php", ".ts", ".js", ".py"}:
                found |= set(pat.findall(f.read_text(encoding="utf-8", errors="replace")))
    return found


def validate_impl(epic_dir: Path, spec: dict, root: Path, *, src: Path, base: str | None,
                  schema_json: Path | None) -> list[str]:
    concepts = [c for c in as_list(spec.get("concepts")) if isinstance(c, dict)]
    wanted = {t for c in concepts for t, _ in concept_tests(c)}
    code_tests = tests_in_code(root, wanted, src)
    errs = [e.replace("DS5", "DI5", 1) if e.startswith("DS5") else e
            for e in validate_plan(epic_dir, spec, tests_in_code=code_tests)]
    cols = db_columns(root, src, schema_json)
    owned = set()
    for c in concepts:
        cid = c.get("id")
        owner = c.get("owner") or {}
        ref = str(owner.get("ref") or "")
        if owner.get("kind") == "column" and COL_REF_RE.match(ref):
            owned.add(ref)
            if ref.lower() not in cols:
                errs.append(f"DI1: {cid}: колонка {ref} не найдена ({'schema-json' if schema_json else 'миграции ' + str(src / 'database/migrations')})")
        names = {ref.split(".")[-1]} if ref else set()
        names |= {str(ct.get("field")) for ct in as_list(c.get("contract")) if isinstance(ct, dict) and ct.get("field")}
        for r in as_list(c.get("readers")):
            p = root / str(r)
            if not p.is_file():
                errs.append(f"DI2: {cid}: reader {r} не найден")
            elif names and not any(re.search(rf"(?<!\w){re.escape(n)}(?!\w)", p.read_text(encoding="utf-8", errors="replace")) for n in names):
                errs.append(f"DI2: {cid}: reader {r} не упоминает {sorted(names)}")
        lits = as_list(c.get("forbid_literals"))
        if lits:
            allow = {str(a) for a in as_list(c.get("allow_in"))}
            src_dir = root / src
            for f in (src_dir.rglob("*") if src_dir.is_dir() else []):
                if not f.is_file() or f.suffix not in {".php", ".ts", ".vue", ".js"}:
                    continue
                rel = f.relative_to(root).as_posix()
                if rel in allow or "/tests/" in f"/{rel}" or "/vendor/" in f"/{rel}" or "/node_modules/" in f"/{rel}":
                    continue
                text = f.read_text(encoding="utf-8", errors="replace")
                for lit in lits:
                    if str(lit) in text:
                        errs.append(f"DI3: {cid}: литерал {lit!r} в {rel} (разрешено только в allow_in)")
    if base:
        non_data_cols = spec.get("non_data_columns") or {}
        for col_ref in sorted(new_migration_columns(root, src, base) - owned - set(non_data_cols)):
            errs.append(f"DI4: новая колонка {col_ref} не принадлежит ни одному концепту и не в non_data_columns")
    return errs


# ---------------------------------------------------------------- merge

def merge(root: Path, spec: dict) -> tuple[dict, list[str]]:
    path = root / DICTIONARY
    data = yaml.safe_load(path.read_text(encoding="utf-8")) if path.is_file() else None
    data = data or {"version": 1, "concepts": []}
    entries = data.get("concepts") or []
    by_id = {e.get("id"): e for e in entries if isinstance(e, dict)}
    errs: list[str] = []
    epic = spec.get("epic") or spec.get("module")
    for c in as_list(spec.get("concepts")):
        if not isinstance(c, dict):
            continue
        owner = c.get("owner") or {}
        entry = {
            "id": c.get("id"),
            "meaning": c.get("meaning"),
            "owner": {k: owner[k] for k in ("kind", "ref", "type", "constraints", "derived_from", "formula", "source", "generated") if k in owner},
            "copies": [{k: cp.get(k) for k in ("store", "ref", "sync", "refresh_required") if k in cp} for cp in as_list(c.get("copies")) if isinstance(cp, dict)],
            "contract_fields": sorted({str(ct.get("field")) for ct in as_list(c.get("contract")) if isinstance(ct, dict) and ct.get("field")}),
            "epics": [epic],
        }
        if not entry["copies"]:
            del entry["copies"]
        if c.get("supersedes"):
            entry["supersedes"] = c["supersedes"]
            by_id.pop(c["supersedes"], None)
        prev = by_id.get(c.get("id"))
        if prev:
            prev_ref = (prev.get("owner") or {}).get("ref")
            if prev_ref != owner.get("ref") and epic not in prev.get("epics", []):
                errs.append(f"DM1: {c.get('id')}: owner {owner.get('ref')} ≠ словарь {prev_ref} (эпики {prev.get('epics')}); укажите supersedes или новый ID")
                continue
            entry["epics"] = sorted(set(prev.get("epics", [])) | {epic})
        by_id[c.get("id")] = entry
    owners: dict[str, str] = {}
    for cid, e in by_id.items():
        o = e.get("owner") or {}
        if o.get("kind") == "column":
            if o.get("ref") in owners:
                errs.append(f"DM2: {o.get('ref')} — два владельца в словаре: {owners[o['ref']]} и {cid}")
            owners[o.get("ref")] = cid
    data["concepts"] = [by_id[k] for k in sorted(by_id, key=str)]
    return data, errs


def dump_dictionary(data: dict) -> str:
    head = "# Data dictionary — собирается scripts/ci/validate-data-spec.py --mode merge. Руками не править.\n"
    return head + yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=120)


# ---------------------------------------------------------------- cli

def epics_from_diff(base: str, root: Path) -> list[str]:
    out = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"], cwd=root, capture_output=True, text=True, check=True).stdout
    found = set()
    for line in out.splitlines():
        m = re.match(r"docs/epic/([^/]+)/", line)
        if m and m.group(1) not in {"archive", "README.md"}:
            found.add(m.group(1))
    return sorted(e for e in found if (root / "docs/epic" / e / SPEC).is_file())


IMPL_EVENT_RE = re.compile(r"\|\s*stage_done\s*\|\s*backend-(generator|auditor)\s*\|")


def resolve_mode(epic_dir: Path, mode: str) -> str:
    if mode != "auto":
        return mode
    ev = epic_dir / "pipeline/events.log"
    if ev.is_file() and IMPL_EVENT_RE.search(ev.read_text(encoding="utf-8")):
        return "impl"
    return "plan"


def run_epic(root: Path, epic: str, args) -> int:
    epic_dir = root / "docs/epic" / epic
    mode = resolve_mode(epic_dir, args.mode)
    try:
        spec = load_spec(epic_dir)
    except (ValueError, yaml.YAMLError) as exc:
        print(f"data-spec: {epic}: {exc}", file=sys.stderr)
        return 1
    if spec is None:
        print(f"data-spec: {epic}: нет {SPEC} — пропуск")
        return 0
    if mode == "plan":
        errs = validate_plan(epic_dir, spec)
    elif mode == "impl":
        errs = validate_impl(epic_dir, spec, root, src=Path(args.src), base=args.base, schema_json=args.schema_json)
    else:
        errs = validate_plan(epic_dir, spec)
        data, merrs = merge(root, spec)
        errs += merrs
        if not errs:
            path = root / DICTIONARY
            text = dump_dictionary(data)
            current = path.read_text(encoding="utf-8") if path.is_file() else ""
            if args.check:
                if current != text:
                    errs.append(f"DM0: {DICTIONARY} устарел — запустите --mode merge без --check")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
    print(f"data-spec: {epic} (mode={mode}): {'OK' if not errs else 'FAIL'}")
    for e in errs:
        print(f"  - {e}")
    return 1 if errs else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--epic")
    g.add_argument("--from-diff", metavar="BASE")
    ap.add_argument("--mode", choices=("plan", "impl", "merge", "auto"), default="plan")
    ap.add_argument("--base", help="impl: git base для обратной проверки новых колонок (DI4)")
    ap.add_argument("--schema-json", type=Path, help="impl: выгрузка information_schema.columns в JSON")
    ap.add_argument("--src", default="src", help="корень Laravel-приложения относительно --root (default: src)")
    ap.add_argument("--check", action="store_true", help="merge: не писать словарь, exit 1 если устарел")
    ap.add_argument("--root", type=Path, default=repo_root())
    args = ap.parse_args(argv)
    root = args.root.resolve()
    try:
        epics = [args.epic] if args.epic else epics_from_diff(args.from_diff, root)
    except subprocess.CalledProcessError as exc:
        print(f"data-spec: git diff: {exc}", file=sys.stderr)
        return 2
    if args.epic and not (root / "docs/epic" / args.epic).is_dir():
        print(f"data-spec: нет эпика docs/epic/{args.epic}", file=sys.stderr)
        return 2
    if not epics:
        print("data-spec: нет эпиков с data-spec в диффе")
        return 0
    try:
        return max(run_epic(root, e, args) for e in epics)
    except RuntimeError as exc:
        print(f"data-spec: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
