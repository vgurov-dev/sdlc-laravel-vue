#!/usr/bin/env python3
"""check-migrations — zero-token gate for Laravel migrations (destructive / lock-heavy DDL).

Spec: docs/process/migration-safety.md. Python 3 stdlib only. Postgres + Laravel Schema builder + raw DB::statement.

Usage:
  python3 scripts/ci/check-migrations.py [--changed | --all] [--base REF] [--path DIR ...]
                                         [--strict] [--format text|github|json] [--config FILE]
  python3 scripts/ci/check-migrations.py --self-test

  --changed (default)  only Added/Modified files: git diff --name-status --diff-filter=AM <base>...HEAD -- <path>
  --all                every *.php under --path (files older than config legacy_before are skipped)
  --base REF           default origin/$GITHUB_BASE_REF, else origin/dev, else origin/main (needs fetch-depth: 0)
  --strict             every WARN is an ERROR; allow without ticket= on drop/rename/truncate rules is an ERROR

Opt-out (comments only):
  // @migration-safety: allow <rule>[,<rule>] reason="<>=10 chars>" [ticket=KEY-1] [expires=YYYY-MM-DD]
  // @migration-safety: begin allow <rules> reason="..."   ...   // @migration-safety: end
  // @migration-safety: allow-file <rules> reason="..."     (within the first 40 lines)
Exit: 0 no ERROR · 1 at least one ERROR · 2 usage/environment error.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

ERROR, WARN = "ERROR", "WARN"
RULES: dict[str, str] = {
    "drop-column": ERROR, "drop-table": ERROR, "rename-column": ERROR, "rename-table": ERROR,
    "change-column": ERROR, "not-null-no-default": ERROR, "drop-index": WARN, "index-lock": WARN,
    "raw-index-no-concurrently": WARN, "concurrently-in-transaction": ERROR, "lock-timeout-missing": WARN,
    "raw-alter-table": WARN, "raw-drop-table": ERROR, "raw-truncate": ERROR, "raw-dml-no-where": ERROR,
    "backfill-unbounded": WARN, "edited-applied-migration": WARN, "unused-allow": WARN, "bad-annotation": ERROR,
}
TICKET_RULES = {"drop-column", "drop-table", "rename-column", "rename-table", "raw-truncate", "raw-drop-table"}
PLACEHOLDERS = {"todo", "fixme", "n/a", "na", "none", "ok", "-", "...", "tbd", "because", "fix", "temp"}

DROP_COLUMN = {"dropColumn", "dropColumns", "dropConstrainedForeignId", "dropTimestamps", "dropSoftDeletes",
               "dropMorphs", "dropRememberToken", "dropTimestampsTz", "dropSoftDeletesTz"}
DROP_INDEX = {"dropIndex", "dropUnique", "dropPrimary", "dropForeign", "dropFullText", "dropSpatialIndex"}
INDEX_LOCK = {"index", "unique", "fullText", "spatialIndex", "foreign", "constrained", "primary"}
SAFE_NULL = {"nullable", "default", "useCurrent", "generatedAs", "storedAs", "virtualAs", "autoIncrement"}
AUTO_NULLABLE = {"timestamps", "timestampsTz", "nullableTimestamps", "softDeletes", "softDeletesTz", "rememberToken",
                 "nullableMorphs", "nullableUuidMorphs", "nullableUlidMorphs", "id", "increments", "bigIncrements",
                 "smallIncrements", "tinyIncrements", "mediumIncrements", "integerIncrements"}
COLUMN_ADD = {"string", "char", "text", "tinyText", "mediumText", "longText", "integer", "tinyInteger", "smallInteger",
              "mediumInteger", "bigInteger", "unsignedInteger", "unsignedTinyInteger", "unsignedSmallInteger",
              "unsignedMediumInteger", "unsignedBigInteger", "boolean", "decimal", "unsignedDecimal", "float",
              "double", "date", "dateTime", "dateTimeTz", "timestamp", "timestampTz", "time", "timeTz", "year", "json",
              "jsonb", "uuid", "ulid", "enum", "set", "foreignId", "foreignUuid", "foreignUlid", "foreignIdFor",
              "morphs", "uuidMorphs", "ulidMorphs", "binary", "ipAddress", "macAddress", "geometry", "geography",
              "vector", "computed"}

DOWN_RE = re.compile(r"function\s+down\s*\([^)]*\)\s*(?::\s*\??\w+\s*)?\{")
SCHEMA_RE = re.compile(r"Schema::(?:connection\s*\([^)]*\)\s*->\s*)?(create|table)\s*\(")
SCHEMA_DROP_RE = re.compile(r"Schema::(?:connection\s*\([^)]*\)\s*->\s*)?(drop|dropIfExists|dropAllTables|dropAllViews|rename)\s*\(")
RAW_RE = re.compile(r"DB::(?:connection\s*\([^)]*\)\s*->\s*)?(statement|unprepared)\s*\(")
DBTABLE_RE = re.compile(r"DB::(?:connection\s*\([^)]*\)\s*->\s*)?table\s*\(")
TRUNCATE_RE = re.compile(r"(?:->|::)\s*truncate\s*\(")
METHOD_RE = re.compile(r"->\s*(\w+)\s*\(")
STMT_START_RE = re.compile(r"\$\w+\s*->\s*(\w+)\s*\(")
WITHIN_TX_RE = re.compile(r"public\s+(?:bool\s+)?\$withinTransaction\s*=\s*false\b")
LOCK_TIMEOUT_RE = re.compile(r"\bSET\s+(?:LOCAL\s+)?(?:lock_timeout|statement_timeout)\b", re.I)
ANN_RE = re.compile(r"@migration-safety:\s*(.*)")
FIRST_STR_RE = re.compile(r"""\s*['"]([^'"]+)['"]""")


@dataclass
class Finding:
    path: str
    line: int
    col: int
    rule: str
    severity: str
    msg: str

    def text(self) -> str:
        return f"{self.path}:{self.line}:{self.col}: {self.severity} [{self.rule}] {self.msg}"


@dataclass
class Allow:
    ids: set[str]
    start: int
    end: int
    line: int
    col: int
    ticket: str | None = None
    expired: bool = False
    used: bool = False


@dataclass
class Config:
    paths: list[str] = field(default_factory=lambda: ["database/migrations"])
    legacy_before: str = ""
    large_tables: set[str] = field(default_factory=set)
    disable_rules: set[str] = field(default_factory=set)


# ---------------------------------------------------------------- masking
def mask(src: str) -> tuple[str, str, list[tuple[int, str]]]:
    """Return (code_view, sql_view, comments[(offset, text)]). Views keep length and newlines."""
    code, sql = list(src), list(src)
    comments: list[tuple[int, str]] = []
    n, i = len(src), 0

    def blank(view: list[str], a: int, b: int) -> None:
        for k in range(a, b):
            if view[k] != "\n":
                view[k] = " "

    while i < n:
        c = src[i]
        if c == "/" and src.startswith("//", i) or c == "#" and not src.startswith("#[", i):
            j = src.find("\n", i)
            j = n if j == -1 else j
            comments.append((i, src[i:j]))
            blank(code, i, j)
            blank(sql, i, j)
            i = j
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2)
            j = n if j == -1 else j + 2
            comments.append((i, src[i:j]))
            blank(code, i, j)
            blank(sql, i, j)
            i = j
        elif c in "'\"":
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == "\\" else 1
            blank(code, i + 1, min(j, n))
            i = j + 1
        elif src.startswith("<<<", i):
            m = re.match(r"<<<[ \t]*(['\"]?)([A-Za-z_]\w*)\1[^\n]*\n", src[i:])
            if not m:
                i += 3
                continue
            body = i + m.end()
            end = re.compile(r"^[ \t]*" + re.escape(m.group(2)) + r"\b", re.M).search(src, body)
            j = end.start() if end else n
            blank(code, body, j)
            i = end.end() if end else n
        else:
            i += 1
    return "".join(code), "".join(sql), comments


def match_close(s: str, i: int, open_ch: str, close_ch: str) -> int:
    depth = 0
    for k in range(i, len(s)):
        if s[k] == open_ch:
            depth += 1
        elif s[k] == close_ch:
            depth -= 1
            if depth == 0:
                return k
    return len(s) - 1


def blank_range(s: str, a: int, b: int) -> str:
    return s[:a] + re.sub(r"[^\n]", " ", s[a:b]) + s[b:]


def first_string(sql: str, start: int) -> str | None:
    m = FIRST_STR_RE.match(sql, start)
    return m.group(1) if m else None


def created_tables(src: str) -> set[str]:
    code, sql, _ = mask(src)
    return {t for m in SCHEMA_RE.finditer(code) if m.group(1) == "create" and (t := first_string(sql, m.end()))}


# ---------------------------------------------------------------- annotations
def parse_annotations(src: str, code: str, comments: list[tuple[int, str]], path: str,
                      today: date) -> tuple[list[Allow], list[Finding]]:
    allows: list[Allow] = []
    bad: list[Finding] = []
    lines_code = code.split("\n")
    open_block: Allow | None = None

    def lc(off: int) -> tuple[int, int]:
        line = src.count("\n", 0, off) + 1
        return line, off - (src.rfind("\n", 0, off) + 1) + 1

    def badf(off: int, msg: str) -> None:
        ln, col = lc(off)
        bad.append(Finding(path, ln, col, "bad-annotation", ERROR, msg))

    for off, text in comments:
        for m in ANN_RE.finditer(text):
            aoff = off + m.start()
            body = m.group(1).strip().rstrip("*/").strip()
            line, col = lc(aoff)
            if re.match(r"end\b", body):
                if open_block is None:
                    badf(aoff, "`end` without `begin allow`")
                else:
                    open_block.end = line
                    allows.append(open_block)
                    open_block = None
                continue
            km = re.match(r"(allow-file|begin\s+allow|allow)\b\s*(.*)", body)
            if not km:
                badf(aoff, f"unknown annotation «{body[:40]}» — only allow / begin allow / end / allow-file")
                continue
            kind, rest = km.group(1), km.group(2)
            idm = re.match(r"([A-Za-z0-9_*,-]+)(?:\s+|$)", rest)
            if not idm or idm.group(1).startswith(("reason", "ticket", "expires")):
                badf(aoff, "allow without rule id")
                continue
            ids = {x for x in idm.group(1).split(",") if x}
            unknown = sorted(x for x in ids if x not in RULES or x in {"bad-annotation"})
            if unknown:
                badf(aoff, f"unknown/forbidden rule id(s): {', '.join(unknown)} (no wildcards)")
                continue
            rest = rest[idm.end():]
            rm = re.search(r'reason="([^"]*)"', rest)
            if not rm:
                badf(aoff, 'reason="<text>" is required (double quotes)')
                continue
            reason = rm.group(1).strip()
            if len(reason) < 10 or reason.lower().strip(" .") in PLACEHOLDERS:
                badf(aoff, f'reason "{reason}" too short or placeholder (>= 10 chars)')
                continue
            tm = re.search(r"\bticket=([A-Z][A-Z0-9]+-\d+)\b", rest)
            em = re.search(r"\bexpires=(\S+)", rest)
            expired = False
            if em:
                try:
                    expired = date.fromisoformat(em.group(1)) < today
                except ValueError:
                    badf(aoff, f"expires «{em.group(1)}» is not YYYY-MM-DD")
                    continue
            a = Allow(ids, line, line, line, col, tm.group(1) if tm else None, expired)
            if kind == "allow-file":
                if line > 40:
                    badf(aoff, "allow-file must be within the first 40 lines")
                    continue
                a.start, a.end = 1, src.count("\n") + 1
                allows.append(a)
            elif kind.startswith("begin"):
                if open_block is not None:
                    badf(aoff, "nested `begin allow`")
                    continue
                open_block = a
            else:
                prefix = lines_code[line - 1][:col - 1] if line - 1 < len(lines_code) else ""
                if prefix.strip():          # trailing comment → same line
                    allows.append(a)
                    continue
                nxt = line                 # next statement: first non-blank code line … line with `;`
                while nxt < len(lines_code) and not lines_code[nxt].strip():
                    nxt += 1
                end = nxt
                while end < len(lines_code) and ";" not in lines_code[end]:
                    end += 1
                a.start, a.end = nxt + 1, min(end + 1, len(lines_code))
                allows.append(a)
    if open_block is not None:
        ln, col = open_block.line, open_block.col
        bad.append(Finding(path, ln, col, "bad-annotation", ERROR, "`begin allow` without `end`"))
    return allows, bad


# ---------------------------------------------------------------- analysis
def analyze(src: str, path: str, cfg: Config, new_tables: set[str] | None = None,
            status: str = "A", strict: bool = False, today: date | None = None) -> list[Finding]:
    today = today or date.today()
    code, sql, comments = mask(src)
    for m in list(DOWN_RE.finditer(code)):
        ob = m.end() - 1
        cb = match_close(code, ob, "{", "}")
        code, sql = blank_range(code, ob + 1, cb), blank_range(sql, ob + 1, cb)
    out: list[Finding] = []

    def lc(off: int) -> tuple[int, int]:
        return code.count("\n", 0, off) + 1, off - (code.rfind("\n", 0, off) + 1) + 1

    def add(off: int, rule: str, msg: str, sev: str | None = None) -> None:
        ln, col = lc(off)
        out.append(Finding(path, ln, col, rule, sev or RULES[rule], msg))

    fresh = set(new_tables or set())
    blocks: list[tuple[str, str, int, int]] = []   # kind, table, open, close
    for m in SCHEMA_RE.finditer(code):
        op = m.end() - 1
        cp = match_close(code, op, "(", ")")
        table = first_string(sql, op + 1) or "?"
        if m.group(1) == "create":
            fresh.add(table)
        blocks.append((m.group(1), table, op, cp))
    within_tx_off = bool(WITHIN_TX_RE.search(code))
    ddl_offsets: list[int] = []
    lock_offsets: list[int] = []
    in_create = [(op, cp) for k, t, op, cp in blocks if k == "create" or t in fresh]

    def inside_create(off: int) -> bool:
        return any(a <= off <= b for a, b in in_create)

    # Schema::table on existing tables
    for kind, table, op, cp in blocks:
        if kind == "create" or table in fresh:
            continue
        ddl_offsets.append(op)
        large = table in cfg.large_tables
        region = code[op + 1:cp]
        pos = op + 1
        for seg in region.split(";"):
            sm = STMT_START_RE.search(seg)
            if sm:
                chain_off = pos + sm.start()
                chain = seg[sm.start():]
                methods = [(mm.group(1), pos + sm.start() + mm.start()) for mm in METHOD_RE.finditer(chain)]
                names = [x for x, _ in methods]
                first, foff = methods[0] if methods else (sm.group(1), chain_off)
                if first in DROP_COLUMN:
                    add(foff, "drop-column", f'{first} on existing table "{table}"; expand/contract: stop reading, deploy, then drop in a later release')
                if first == "renameColumn":
                    add(foff, "rename-column", f'renameColumn on existing table "{table}" breaks running code; add new column + backfill + switch')
                if first in DROP_INDEX:
                    add(foff, "drop-index", f'{first} on "{table}" — check query plans')
                if "change" in names:
                    add(foff, "change-column", f'->change() on "{table}" rewrites the column under ACCESS EXCLUSIVE lock')
                elif first in COLUMN_ADD and first not in AUTO_NULLABLE and not SAFE_NULL & set(names):
                    add(foff, "not-null-no-default", f'{first}() on existing table "{table}" without ->nullable()/->default(): fails on non-empty table / locks')
                for nm, noff in methods:
                    if nm in INDEX_LOCK:
                        add(noff, "index-lock", f'->{nm}() on existing table "{table}" cannot use CONCURRENTLY; use raw CREATE INDEX CONCURRENTLY + $withinTransaction = false',
                            ERROR if large else None)
                        break
            pos += len(seg) + 1

    created_here = {t for k, t, _, _ in blocks if k == "create"}
    for m in SCHEMA_DROP_RE.finditer(code):
        if inside_create(m.start()):
            continue
        name = first_string(sql, m.end()) or "?"
        if m.group(1) == "rename":
            add(m.start(), "rename-table", f'Schema::rename("{name}") breaks running code')
        elif name not in created_here:
            add(m.start(), "drop-table", f'Schema::{m.group(1)}("{name}") in up() destroys data')
            ddl_offsets.append(m.start())
    for m in TRUNCATE_RE.finditer(code):
        add(m.start(), "raw-truncate", "truncate() in a migration wipes data")
    for m in DBTABLE_RE.finditer(code):
        end = code.find(";", m.end())
        stmt = code[m.start(): end if end != -1 else len(code)]
        names = set(METHOD_RE.findall(stmt))
        if names & {"update", "delete"} and not any(x.startswith(("where", "chunk")) or x in {"limit", "lazyById", "find"} for x in names):
            add(m.start(), "backfill-unbounded", "DB::table()->update()/delete() without where/limit/chunk — one huge transaction; chunk by id")

    # raw SQL
    for m in RAW_RE.finditer(code):
        op = m.end() - 1
        cp = match_close(code, op, "(", ")")
        text = sql[op + 1:cp]
        for stmt in text.split(";"):
            s = re.sub(r"\s+", " ", stmt).strip(" '\"")
            u = s.upper()
            if not u:
                continue
            if LOCK_TIMEOUT_RE.search(s):
                lock_offsets.append(m.start())
                continue
            if "CONCURRENTLY" in u and not within_tx_off:
                add(m.start(), "concurrently-in-transaction", "CONCURRENTLY needs `public $withinTransaction = false;` (Postgres cannot run it inside a transaction)")
            im = re.search(r"\bCREATE\s+(?:UNIQUE\s+)?INDEX\b(.*?)\bON\s+(?:ONLY\s+)?\"?([\w.]+)\"?", s, re.I)
            if im:
                table = im.group(2).split(".")[-1]
                if "CONCURRENTLY" not in im.group(1).upper() and table not in fresh:
                    add(m.start(), "raw-index-no-concurrently", f'CREATE INDEX on existing table "{table}" without CONCURRENTLY blocks writes',
                        ERROR if table in cfg.large_tables else None)
                continue
            if re.search(r"\bDROP\s+(TABLE|SCHEMA|DATABASE)\b", u):
                add(m.start(), "raw-drop-table", "raw DROP TABLE/SCHEMA/DATABASE destroys data")
                continue
            if re.search(r"\bTRUNCATE\b", u):
                add(m.start(), "raw-truncate", "raw TRUNCATE wipes data")
                continue
            if (re.match(r"UPDATE\s+\S+\s+SET\b", u) or re.match(r"DELETE\s+FROM\b", u)) and not re.search(r"\bWHERE\b", u):
                add(m.start(), "raw-dml-no-where", "raw UPDATE/DELETE without WHERE rewrites the whole table in one transaction")
                continue
            am = re.match(r"ALTER\s+TABLE\s+(?:IF\s+EXISTS\s+)?(?:ONLY\s+)?\"?([\w.]+)\"?\s*(.*)", s, re.I)
            if am:
                table, rest = am.group(1).split(".")[-1], am.group(2).upper()
                if table in fresh:
                    continue
                ddl_offsets.append(m.start())
                if re.fullmatch(r"\s*VALIDATE\s+CONSTRAINT\s+\S+\s*", rest) or \
                        (re.search(r"\bADD\s+CONSTRAINT\b", rest) and "NOT VALID" in rest):
                    continue
                danger = (re.search(r"\bDROP\s+(?!DEFAULT\b|NOT\s+NULL\b|INDEX\s+IF\s+EXISTS)", rest)
                          or re.search(r"\bRENAME\b", rest)
                          or re.search(r"\bALTER\s+(?:COLUMN\s+)?\S+\s+(?:SET\s+DATA\s+)?TYPE\b", rest)
                          or re.search(r"\bSET\s+NOT\s+NULL\b", rest)
                          or (re.search(r"\bADD\s+(?:COLUMN\s+)?", rest) and "NOT NULL" in rest and "DEFAULT" not in rest)
                          or re.search(r"\bADD\s+CONSTRAINT\b", rest))
                add(m.start(), "raw-alter-table", f'ALTER TABLE "{table}": {rest[:60].strip()}', ERROR if danger else WARN)
    if ddl_offsets:
        first = min(ddl_offsets)
        if not any(o < first for o in lock_offsets):
            add(first, "lock-timeout-missing", "DDL on existing table without SET LOCAL lock_timeout = '5s' first")
    if status == "M":
        out.append(Finding(path, 1, 1, "edited-applied-migration", WARN,
                           "migration already exists in base branch — editing it will not re-run on servers; write a new one"))
    # annotation inside a non-comment string
    for m in re.finditer(r"@migration-safety", sql):
        if code[m.start()] == " ":
            add(m.start(), "bad-annotation", "annotation inside a string literal is ignored — use a comment")

    allows, bad = parse_annotations(src, code, comments, path, today)
    final: list[Finding] = []
    for f in out:
        if f.rule in cfg.disable_rules:
            continue
        hit = next((a for a in allows if f.rule in a.ids and a.start <= f.line <= a.end and not a.expired), None)
        if hit:
            hit.used = True
            if strict and f.rule in TICKET_RULES and not hit.ticket:
                final.append(Finding(f.path, hit.line, hit.col, f.rule, ERROR, f"allow {f.rule} needs ticket=KEY-123 in --strict"))
            continue
        final.append(f)
    final += bad
    for a in allows:
        if not a.used and not a.expired and "unused-allow" not in cfg.disable_rules:
            final.append(Finding(path, a.line, a.col, "unused-allow", WARN, f"allow {','.join(sorted(a.ids))} suppressed nothing — remove it"))
    if strict:
        for f in final:
            f.severity = ERROR
    return sorted(final, key=lambda f: (f.line, f.col, f.rule))


# ---------------------------------------------------------------- CLI
class UsageError(Exception):
    pass


def git(root: Path, *args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        raise UsageError(f"git {' '.join(args)} failed: {getattr(exc, 'stderr', '') or exc}".strip()) from exc


def ref_ok(root: Path, ref: str) -> bool:
    try:
        git(root, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
        return True
    except UsageError:
        return False


def resolve_base(root: Path, base: str | None) -> str:
    if base:
        if not ref_ok(root, base):
            raise UsageError(f"base ref {base} not found (checkout with fetch-depth: 0)")
        return base
    env = os.environ.get("GITHUB_BASE_REF")
    cands = [f"origin/{env}"] if env else ["origin/dev", "origin/main"]
    for c in cands:
        if ref_ok(root, c):
            return c
    raise UsageError(f"no base ref among {', '.join(cands)} (checkout with fetch-depth: 0)")


def load_config(root: Path, path: Path | None) -> Config:
    p = path or root / "scripts/ci/migration-safety.json"
    cfg = Config()
    if not p.is_file():
        if path:
            raise UsageError(f"config {p} not found")
        return cfg
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise UsageError(f"config {p}: {exc}") from exc
    cfg.paths = list(data.get("paths") or cfg.paths)
    cfg.legacy_before = str(data.get("legacy_before") or "")
    cfg.large_tables = set(data.get("large_tables") or [])
    cfg.disable_rules = set(data.get("disable_rules") or [])
    bad = sorted(r for r in cfg.disable_rules if RULES.get(r) != WARN)
    if bad:
        raise UsageError(f"disable_rules may only list WARN rules: {', '.join(bad)}")
    return cfg


def run(argv: list[str] | None = None, root: Path | None = None, out=sys.stdout) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--changed", action="store_true")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--base")
    ap.add_argument("--path", action="append")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--format", choices=("text", "github", "json"), default="text")
    ap.add_argument("--config", type=Path)
    ap.add_argument("--root", type=Path)
    ap.add_argument("--self-test", action="store_true")
    try:
        args = ap.parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    if args.self_test:
        return self_test()
    if args.changed and args.all:
        print("check-migrations: --changed and --all are mutually exclusive", file=sys.stderr)
        return 2
    root = (args.root or root or Path.cwd()).resolve()
    try:
        cfg = load_config(root, args.config)
        paths = args.path or cfg.paths
        for p in paths:
            if not (root / p).is_dir():
                raise UsageError(f"path {p} not found")
        files: list[tuple[str, str]] = []     # (rel, status)
        new_tables: set[str] = set()
        if args.all:
            for p in paths:
                for f in sorted((root / p).rglob("*.php")):
                    if cfg.legacy_before and f.name[:17] < cfg.legacy_before:
                        continue
                    files.append((f.relative_to(root).as_posix(), "A"))
        else:
            base = resolve_base(root, args.base)
            listing = git(root, "diff", "--name-status", "--diff-filter=AM", f"{base}...HEAD", "--", *paths)
            for line in listing.splitlines():
                st, _, rel = line.partition("\t")
                if rel.endswith(".php"):
                    files.append((rel, st[:1]))
            for rel, st in files:
                if st == "A":
                    new_tables |= created_tables((root / rel).read_text(encoding="utf-8", errors="replace"))
    except UsageError as exc:
        print(f"check-migrations: {exc}", file=sys.stderr)
        return 2
    findings: list[Finding] = []
    for rel, st in files:
        src = (root / rel).read_text(encoding="utf-8", errors="replace")
        own = created_tables(src)
        findings += analyze(src, rel, cfg, (new_tables - own) | own, st, args.strict)
    errors = sum(f.severity == ERROR for f in findings)
    warns = len(findings) - errors
    if args.format == "json":
        json.dump({"findings": [f.__dict__ for f in findings], "errors": errors, "warnings": warns,
                   "files": len(files)}, out, ensure_ascii=False, indent=2)
        out.write("\n")
    else:
        for f in findings:
            if args.format == "github":
                lvl = "error" if f.severity == ERROR else "warning"
                out.write(f"::{lvl} file={f.path},line={f.line},col={f.col},title={f.rule}::{f.msg}\n")
            else:
                out.write(f.text() + "\n")
        out.write(f"check-migrations: {errors} error(s), {warns} warning(s) in {len(files)} file(s)\n")
    return 1 if errors else 0


# ---------------------------------------------------------------- self-test fixtures
def _wrap(body: str, head: str = "") -> str:
    return ("<?php\nuse Illuminate\\Support\\Facades\\{DB, Schema};\nreturn new class extends Migration {\n"
            f"{head}\n    public function up(): void\n    {{\n{body}\n    }}\n"
            "    public function down(): void\n    {\n        Schema::dropIfExists('zz');\n    }\n};\n")


LT = "DB::statement(\"SET LOCAL lock_timeout = '5s'\");\n"
# (name, source, expected rule ids (sorted, unique) )
FIXTURES: list[tuple[str, str, list[str]]] = [
    ("drop-column", _wrap(LT + "Schema::table('orders', function (Blueprint $t) { $t->dropColumn('x'); });"), ["drop-column"]),
    ("drop-table", _wrap("Schema::dropIfExists('orders');"), ["drop-table", "lock-timeout-missing"]),
    ("rename-column", _wrap(LT + "Schema::table('orders', fn (Blueprint $t) => $t->renameColumn('a', 'b'));"), ["rename-column"]),
    ("rename-table", _wrap("Schema::rename('a', 'b');"), ["rename-table"]),
    ("change-column", _wrap(LT + "Schema::table('orders', function ($t) { $t->string('s', 20)->change(); });"), ["change-column"]),
    ("not-null", _wrap(LT + "Schema::table('orders', function ($t) {\n $t->string('code');\n});"), ["not-null-no-default"]),
    ("drop-index", _wrap(LT + "Schema::table('orders', function ($t) { $t->dropIndex('i'); });"), ["drop-index"]),
    ("index-lock", _wrap(LT + "Schema::table('orders', function ($t) { $t->index('status'); });"), ["index-lock"]),
    ("raw-index", _wrap(LT + "DB::statement('CREATE INDEX i ON orders (status)');"), ["raw-index-no-concurrently"]),
    ("concurrently-tx", _wrap(LT + "DB::statement('CREATE INDEX CONCURRENTLY i ON orders (s)');"), ["concurrently-in-transaction"]),
    ("lock-timeout", _wrap("Schema::table('orders', function ($t) { $t->string('n')->nullable(); });"), ["lock-timeout-missing"]),
    ("raw-alter-err", _wrap(LT + "DB::statement('ALTER TABLE orders ALTER COLUMN total TYPE bigint');"), ["raw-alter-table"]),
    ("raw-drop", _wrap("DB::statement('DROP TABLE legacy');"), ["raw-drop-table"]),
    ("raw-truncate", _wrap("DB::table('orders')->truncate();"), ["raw-truncate"]),
    ("raw-dml", _wrap("DB::statement('UPDATE orders SET archived = true');"), ["raw-dml-no-where"]),
    ("backfill", _wrap("DB::table('orders')->update(['a' => 1]);"), ["backfill-unbounded"]),
    ("bad-ignore", _wrap("// @migration-safety: ignore\nDB::statement('DROP TABLE legacy');"), ["bad-annotation", "raw-drop-table"]),
    ("annotated", _wrap(LT + "// @migration-safety: allow drop-column reason=\"legacy_note unused since 2026-10\" ticket=RIV-1\n"
                        "Schema::table('orders', fn ($t) => $t->dropColumn('legacy_note'));"), []),
    ("safe", _wrap(LT + "Schema::create('s', function ($t) { $t->id(); $t->string('code')->unique(); });\n"
                   "Schema::table('product_cards', function ($t) { $t->string('a')->nullable(); $t->unsignedInteger('p')->default(1); });\n"
                   "DB::statement('ALTER TABLE orders ADD CONSTRAINT fk FOREIGN KEY (u) REFERENCES users (id) NOT VALID');\n"
                   "DB::statement('ALTER TABLE orders VALIDATE CONSTRAINT fk');\n"
                   "DB::table('settings')->insert(['k' => 'v']);\n$m = 'ALTER TABLE orders DROP COLUMN x';\n// $t->dropColumn('x');"), []),
    ("safe-concurrently", _wrap(LT + "DB::statement('CREATE INDEX CONCURRENTLY IF NOT EXISTS i ON orders (s)');",
                                head="    public $withinTransaction = false;"), []),
]


def self_test() -> int:
    fails = 0
    for name, src, want in FIXTURES:
        got = sorted({f.rule for f in analyze(src, f"{name}.php", Config(), today=date(2026, 1, 1))})
        if got != want:
            fails += 1
            print(f"FAIL {name}: want {want}, got {got}")
    print(f"check-migrations self-test: {len(FIXTURES) - fails}/{len(FIXTURES)} OK")
    return 1 if fails else 0


def main(argv: list[str] | None = None) -> int:
    return run(argv)


if __name__ == "__main__":
    sys.exit(main())
