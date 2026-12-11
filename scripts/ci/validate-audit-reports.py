#!/usr/bin/env python3
"""Validate auditor reports (`plans/<domain>-auditor/audit-notes.md`) against empty/hollow approvals.

Дополняет validate-pipeline-auditors.py (тот проверяет *наличие* файла и порядок гейтов), а этот —
*содержание*: вердикт approved без конкретных доказательств — ошибка.

Правила (по шаблону scripts/ci/fixtures/legacy-audit-notes.md):
  A1  заголовок `**Verdict:**` — ровно approved|rejected|blocked, совпадает с последним
      `stage_done | <domain>-auditor | verdict=…` в events.log и с `handoff.verdict`;
  A2  нет оставшихся плейсхолдеров шаблона (`<epic>`, `<domain>`, `<ISO-8601`, `pass / fail / n/a`);
  A3  approved: таблица «Evidence reviewed» ≥ 1 строки, каждая — конкретный артефакт (путь), результат pass,
      пути под docs/ существуют;
  A4  approved: раздел «Checks» непустой; пункты `[ ]` допустимы только с пометкой n/a/waived;
      «Domain quality gate» и «evidence_links» обязаны быть `[x]`;
  A5  approved: обязательные ID-таблицы роли (SEC-*, INF-*, UIP-*, UX-H/CR-*, QAE-*, ACA-*) присутствуют,
      каждая строка оценена (pass|n/a / 0-1-2|n/a), нет fail; UX: сумма ≥ 70% от 2×applicable;
  A6  approved: нулевые findings допустимы только при непустом checklist/ID-таблицах («zero findings + no
      checklist» = ошибка);
  A7  approved для runtime-ролей (backend, frontend, qa, runtime, infrastructure): минимум одна
      выполненная команда в `backticks` (docker/php/composer/npm/phpunit/…);
  A8  approved: handoff.input_complete/output_complete = true, evidence_links непустой и существует;
  A9  rejected|blocked: ≥ 1 реальный finding и ≥ 1 пункт Remediation (не `…`).
  A10 approved: раздел «Not checked / Unknowns» есть и заполнен (строки или явное `none — …`);
      строка с P0 в этом разделе = approved запрещён (молчание о непроверенном не проходит).
Grandfather: auditor stage_done раньше `artifact_gates.effective_at` не проверяется.

Usage:
  python3 scripts/ci/validate-audit-reports.py --epic <epic> [--epic …]
  python3 scripts/ci/validate-audit-reports.py --from-diff origin/main
  python3 scripts/ci/validate-audit-reports.py --file path/audit-notes.md --stage backend [--verdict approved]
"""

from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None  # type: ignore

PLACEHOLDER_RE = re.compile(r"<epic>|<domain>|<ISO-8601|<project|pass\s*/\s*fail|yes\s*/\s*no|approved\s*\|\s*rejected")
EMPTY_CELLS = frozenset({"", "—", "-", "–", "…", "...", "tbd", "todo"})
NA_RE = re.compile(r"(?i)\b(n/?a|waived|not applicable|не применимо|skipped)\b")
CMD_RE = re.compile(
    r"`((?:docker|php|composer|npm|npx|pnpm|yarn|node|vendor/bin/\S+|python3?|bash|make|git|gh|curl|"
    r"phpunit|pest|playwright|artisan)\b[^`]*)`"
)
RUNTIME_STAGES = frozenset({"backend", "frontend", "qa", "runtime", "infrastructure", "acceptance"})
PATH_RE = re.compile(r"`?([A-Za-z0-9_.@-]+(?:/[A-Za-z0-9_.@*{}<>-]+)+|[A-Za-z0-9_-]+\.(?:md|ya?ml|json|log|php|vue|ts|js|png|txt))`?")
REPO_PATH_PREFIXES = ("docs/", ".cursor/", "src/", "scripts/", "tests/", "app/", "resources/", "database/", "routes/")


def ids(prefix: str, n: int, width: int = 2) -> list[str]:
    return [f"{prefix}-{i:0{width}d}" for i in range(1, n + 1)]


# Обязательные строки ID-таблиц по роли (из шаблона audit-notes.md).
REQUIRED_IDS: dict[str, list[str]] = {
    "backend": ids("SEC", 6),
    "qa": ids("SEC", 6) + ids("QAE", 5),
    "infrastructure": ids("INF", 7),
    "frontend": ids("UIP", 4),
    "design": ids("UX-H", 10) + ids("UX-CR", 6),
    "acceptance": ids("ACA", 5),
}
SCORE_PREFIXES = ("UX-H-", "UX-CR-")


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_vpa(root: Path):
    path = root / "scripts/ci/validate-pipeline-auditors.py"
    spec = importlib.util.spec_from_file_location("vpa_for_audit_reports", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- markdown helpers
def split_row(line: str) -> list[str]:
    inner = line.strip().strip("|")
    cells, cur, esc = [], "", False
    for ch in inner:
        if esc:
            cur += ch
            esc = False
        elif ch == "\\":
            esc = True
        elif ch == "|":
            cells.append(cur.strip())
            cur = ""
        else:
            cur += ch
    cells.append(cur.strip())
    return cells


def tables(text: str) -> list[tuple[str, list[list[str]]]]:
    """[(section heading, rows)] — разделитель `| --- |` и строка заголовка отбрасываются."""
    out: list[tuple[str, list[list[str]]]] = []
    heading, rows = "", []
    for line in text.splitlines():
        if line.startswith("#"):
            if rows:
                out.append((heading, rows))
                rows = []
            heading = line.lstrip("# ").strip()
        elif line.lstrip().startswith("|"):
            cells = split_row(line)
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            rows.append(cells)
        elif rows:
            out.append((heading, rows))
            rows = []
    if rows:
        out.append((heading, rows))
    return [(h, r[1:]) for h, r in out if len(r) > 1]  # первая строка = заголовок колонок


def section(text: str, title_re: str) -> str:
    m = re.search(rf"^##\s+(?:{title_re}).*$", text, re.M | re.I)
    if not m:
        return ""
    rest = text[m.end():]
    n = re.search(r"^##\s", rest, re.M)
    return rest[: n.start()] if n else rest


def clean(cell: str) -> str:
    return cell.replace("`", "").replace("*", "").strip()


def is_empty(cell: str) -> bool:
    c = clean(cell).lower()
    return c in EMPTY_CELLS or bool(PLACEHOLDER_RE.search(c))


def result_cell(row_id: str, cells: list[str]) -> str:
    if row_id.startswith(SCORE_PREFIXES):
        return cells[1] if len(cells) > 1 else ""
    return cells[-1] if len(cells) > 1 else ""


# ---------------------------------------------------------------- checks
def check_notes(
    text: str, stage: str, events_verdict: str | None, root: Path, epic_dir: Path | None, vpa,
) -> list[str]:
    errors: list[str] = []

    # A1 verdict
    m = re.search(r"^\*\*Verdict:\*\*\s*(.+)$", text, re.M)
    raw = m.group(1) if m else ""
    found = re.findall(r"\b(approved|rejected|blocked)\b", raw.lower())
    if not m or len(set(found)) != 1:
        errors.append("A1: заголовок `**Verdict:**` должен содержать ровно один вердикт approved|rejected|blocked")
        return errors
    verdict = found[0]
    if events_verdict and events_verdict != verdict:
        errors.append(f"A1: verdict в notes (`{verdict}`) ≠ events.log (`{events_verdict}`)")

    # A2 плейсхолдеры
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("**Verdict"):
            continue
        if re.search(r"<epic>|<domain>|<ISO-8601|<project-name>", line) and "`docs/epic/<epic>/plans" not in line:
            errors.append(f"A2: строка {n}: остался плейсхолдер шаблона: {line.strip()[:80]}")
            break
    if re.search(r"^\|[^|]*\|[^|]*\|\s*(pass\s*/\s*fail(\s*/\s*n/a)?|yes\s*/\s*no)\s*\|\s*$", text, re.M):
        errors.append("A2: есть строки таблиц с нетронутым `pass / fail / n/a` — каждую нужно оценить")

    tbls = tables(text)
    handoff = _handoff(text)
    all_rows = [(h, r) for h, rows in tbls for r in rows]

    findings = [
        r for h, r in all_rows
        if h.lower().startswith("findings") and r and not is_empty(r[0])
    ]

    if verdict in ("rejected", "blocked"):
        if not findings:
            errors.append(f"A9: verdict={verdict}, но в «Findings» нет ни одной реальной строки")
        rem = section(text, "Remediation")
        items = [ln for ln in rem.splitlines() if re.match(r"\s*-\s*\[[ xX]\]\s*\S", ln)]
        if not items or all(re.sub(r"^\s*-\s*\[[ xX]\]\s*", "", i).strip() in ("…", "...") for i in items):
            errors.append(f"A9: verdict={verdict}, но в «Remediation» нет конкретных пунктов (владелец и действие)")
        _check_handoff_basic(handoff, stage, verdict, errors)
        return errors

    # ---- approved ----
    # A3 evidence
    evid = [r for h, r in all_rows if h.lower().startswith("evidence reviewed")]
    real_evid = [r for r in evid if len(r) >= 3 and not is_empty(r[1])]
    if len(real_evid) < 1:
        errors.append("A3: approved без доказательств — таблица «Evidence reviewed» пуста или не заполнена")
    for r in real_evid:
        if not PATH_RE.search(r[1]):
            errors.append(f"A3: {clean(r[0])}: артефакт без конкретного пути/файла: `{clean(r[1])[:60]}`")
        if not re.match(r"(?i)\s*pass\b", clean(r[2])):
            errors.append(f"A3: {clean(r[0])}: результат `{clean(r[2])}` — для approved ожидается pass")
        for p in PATH_RE.findall(r[1]):
            if p.startswith(REPO_PATH_PREFIXES) and "*" not in p and "<" not in p and "{" not in p:
                if not (root / p).exists():
                    errors.append(f"A3: {clean(r[0])}: путь не найден: {p}")

    # A4 checks
    checks = section(text, "Checks")
    items = re.findall(r"^\s*-\s*\[([ xX])\]\s*(.+)$", checks, re.M)
    if not items:
        errors.append("A4: раздел «Checks» пуст — нет ни одного пункта checklist")
    checked = 0
    for mark, body in items:
        if mark.lower() == "x":
            checked += 1
        elif not NA_RE.search(body):
            errors.append(f"A4: пункт не выполнен и без пометки n/a: `{body.strip()[:70]}`")
    for needle in ("Domain quality gate", "evidence_links"):
        hit = [(mk, b) for mk, b in items if needle.lower() in b.lower()]
        if items and (not hit or hit[0][0].lower() != "x"):
            errors.append(f"A4: обязательный пункт checklist `{needle}` не отмечен [x]")

    # A5 ID-таблицы
    id_rows = 0
    required = REQUIRED_IDS.get(stage, [])
    by_id: dict[str, list[str]] = {}
    for _, r in all_rows:
        rid = clean(r[0]) if r else ""
        if re.fullmatch(r"[A-Z]+(?:-[A-Z]+)*-\d+", rid):
            by_id[rid] = r
    if stage == "design" and re.search(r"(?i)ux-h[^\n]*n/?a|no p0 ui|нет p0 ui", text):
        required = []  # явная пометка: P0 UI нет
    for rid in required:
        row = by_id.get(rid)
        if row is None:
            errors.append(f"A5: пропущена обязательная строка `{rid}` (shape по шаблону audit-notes.md)")
            continue
        val = clean(result_cell(rid, row))
        if is_empty(val):
            errors.append(f"A5: `{rid}` не оценена")
        elif rid.startswith("QAE-"):
            if re.match(r"(?i)fail\b", val):
                errors.append(f"A5: `{rid}` = fail при approved")
        elif rid.startswith(SCORE_PREFIXES):
            if val.lower() not in ("0", "1", "2", "n/a"):
                errors.append(f"A5: `{rid}` — оценка `{val}` вне 0|1|2|n/a")
            elif val == "0":
                errors.append(f"A5: `{rid}` = 0 при approved (design-auditor: любой applicable 0 → rejected)")
        elif not re.match(r"(?i)(pass|n/?a|waived|yes)\b", val):
            errors.append(f"A5: `{rid}` = `{val}` при approved (ожидается pass|n/a)")
        id_rows += 1
    for prefix in SCORE_PREFIXES:
        scores = [clean(result_cell(k, v)).lower() for k, v in by_id.items() if k.startswith(prefix)]
        applicable = [s for s in scores if s in ("0", "1", "2")]
        if applicable and sum(int(s) for s in applicable) < 0.7 * 2 * len(applicable):
            errors.append(f"A5: {prefix}* сумма {sum(int(s) for s in applicable)} < 70% от {2 * len(applicable)}")
    # любые другие ID-строки: fail при approved
    for rid, row in by_id.items():
        if rid in required or rid.startswith(SCORE_PREFIXES) or rid.startswith(("EVD-", "QAE-")):
            continue
        val = clean(result_cell(rid, row)).lower()
        if val.startswith("fail"):
            errors.append(f"A5: `{rid}` = fail при approved")

    # A6 zero findings + no checklist
    if not findings and checked == 0 and id_rows == 0:
        errors.append("A6: ноль findings и нет выполненного checklist/ID-таблиц — пустой аудит")

    # A7 команды
    if stage in RUNTIME_STAGES and not CMD_RE.search(text):
        errors.append(
            f"A7: для `{stage}-auditor` approved нужна хотя бы одна выполненная команда в `backticks` "
            "(например `docker compose ps`, `php artisan test`)"
        )

    # A10 Not checked / Unknowns — молчание о непроверенном должно быть явным
    nc_match = re.search(r"^##\s+(?:Not checked|Непроверено|Не проверено).*$", text, re.M | re.I)
    if not nc_match:
        errors.append("A10: нет раздела «Not checked / Unknowns» — перечислите, что не проверено (или `none — …`)")
    else:
        nc = section(text, r"Not checked|Непроверено|Не проверено")
        rows = [split_row(ln) for ln in nc.splitlines() if ln.strip().startswith("|")]
        rows = [r for r in rows[1:] if r and not re.fullmatch(r"[\s:-]*", "".join(r))]  # без заголовка/разделителя
        real = [r for r in rows if not is_empty(r[0])]
        stated_none = re.search(r"(?im)^\s*(?:[-*]\s*)?`?(none|нет|ничего)\b", nc)
        if not real and not stated_none:
            errors.append("A10: «Not checked / Unknowns» пуст — заполните строки или напишите `none — всё проверено`")
        for r in real:
            if re.search(r"\bP0\b", " ".join(r)):
                errors.append(f"A10: непроверенный P0-пункт при approved: `{clean(r[0])[:60]}`")

    # A8 handoff
    _check_handoff_basic(handoff, stage, verdict, errors)
    if handoff:
        if handoff.get("input_complete") is not True or handoff.get("output_complete") is not True:
            errors.append("A8: approved при handoff.input_complete/output_complete ≠ true")
        links = handoff.get("evidence_links") or []
        if not links:
            errors.append("A8: handoff.evidence_links пуст при approved")
        for link in links if isinstance(links, list) else []:
            s = str(link)
            if "<" in s:
                continue
            if not ((root / s).exists() or (epic_dir and (epic_dir / s).exists())):
                errors.append(f"A8: evidence_link не найден: {s}")
    return errors


def _handoff(text: str) -> dict | None:
    if yaml is None:
        return None
    for block in re.findall(r"```ya?ml\n(.*?)```", text, re.S):
        if "handoff:" not in block:
            continue
        try:
            data = yaml.safe_load(block)
        except yaml.YAMLError:
            return {"_invalid": True}
        if isinstance(data, dict) and isinstance(data.get("handoff"), dict):
            return data["handoff"]
    return None


def _check_handoff_basic(handoff: dict | None, stage: str, verdict: str, errors: list[str]) -> None:
    if handoff is None:
        errors.append("A8: нет блока ```yaml handoff:``` в audit-notes")
        return
    if handoff.get("_invalid"):
        errors.append("A8: handoff YAML не парсится")
        return
    hv = str(handoff.get("verdict", "")).strip().lower()
    if hv != verdict:
        errors.append(f"A8: handoff.verdict=`{hv}` ≠ verdict в заголовке `{verdict}`")
    if str(handoff.get("checked_by", "")) != f"{stage}-auditor":
        errors.append(f"A8: handoff.checked_by должен быть `{stage}-auditor`")
    if "<" in str(handoff.get("checked_at", "")) or not handoff.get("checked_at"):
        errors.append("A8: handoff.checked_at не заполнен")


# ---------------------------------------------------------------- epic driver
def validate_epic(root: Path, epic: str, config: dict, vpa) -> list[str]:
    errors: list[str] = []
    epic_dir = root / f"docs/epic/{epic}"
    events_path = epic_dir / "pipeline/events.log"
    events_text = events_path.read_text(encoding="utf-8") if events_path.is_file() else ""
    verdicts = vpa.parse_auditor_verdicts(events_text)
    effective = vpa.artifact_gates_effective_at(config)
    for stage in sorted(verdicts):
        notes = epic_dir / f"plans/{stage}-auditor/audit-notes.md"
        if not notes.is_file():
            continue  # отсутствие файла — зона validate-pipeline-auditors.py
        ts = vpa.latest_role_timestamp(events_text, f"{stage}-auditor")
        if ts is not None and ts < effective:
            print(f"audit-reports: skip `{epic}/{stage}` (до artifact_gates.effective_at)")
            continue
        errs = check_notes(notes.read_text(encoding="utf-8"), stage, verdicts[stage], root, epic_dir, vpa)
        errors.extend(f"{epic}/{stage}-auditor: {e}" for e in errs)
    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--epic", action="append", dest="epics")
    ap.add_argument("--from-diff", metavar="BASE_REF")
    ap.add_argument("--file", help="проверить один audit-notes.md")
    ap.add_argument("--stage", help="домен для --file (backend, qa, …)")
    ap.add_argument("--verdict", help="ожидаемый вердикт из events.log для --file")
    args = ap.parse_args()
    if yaml is None:
        print("ERROR: PyYAML required (pip install pyyaml)", file=sys.stderr)
        return 2
    root = repo_root()
    vpa = load_vpa(root)

    if args.file:
        if not args.stage:
            ap.error("--file требует --stage")
        errs = check_notes(Path(args.file).read_text(encoding="utf-8"), args.stage, args.verdict, root, None, vpa)
        if errs:
            print("audit-reports: FAIL", file=sys.stderr)
            for e in errs:
                print(f"  - {e}", file=sys.stderr)
            return 1
        print("audit-reports: OK")
        return 0

    config = vpa.load_config(root)
    epics = vpa.filter_epic_slugs(set(args.epics or []))
    if args.from_diff:
        for e in vpa.epics_from_diff(args.from_diff, root):
            if vpa.epic_requires_pipeline_validation(e, vpa_epic_files(vpa, args.from_diff, root, e)):
                epics.add(e)
    if not epics:
        print("audit-reports: no epic in scope — skip")
        return 0
    errors: list[str] = []
    for epic in sorted(epics):
        errors.extend(validate_epic(root, epic, config, vpa))
    if errors:
        print("audit-reports: FAIL", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"audit-reports: OK ({', '.join(sorted(epics))})")
    return 0


def vpa_epic_files(vpa, base: str, root: Path, epic: str) -> list[str]:
    return vpa.epic_diff_files(base, root, epic)


if __name__ == "__main__":
    raise SystemExit(main())
