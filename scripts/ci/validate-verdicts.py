#!/usr/bin/env python3
"""validate-verdicts — машинные вердикты 3 LLM-гейтов (docflow v2, docs/process/audit-gates.md).

Файл: docs/modules/<module>/increments/<NNN-slug>/verdicts.yaml (шаблон docs/templates/module/increments/001/verdicts.yaml,
схема docs/process/schemas/verdicts.schema.json). Гейты/чек-листы/лейны — из docs/process/model-routing.yaml.

Правила:
  V1  version: 1; lane ∈ lanes из model-routing.yaml; gates — непустой список (история; последний по гейту — действующий);
  V2  gate ∈ {spec, code, acceptance}; verdict ∈ approved|rejected|blocked; sha — 7–40 hex (коммит, на котором проверяли);
  V3  checklists ⊆ чек-листов гейта; approved — покрыты ВСЕ чек-листы гейта;
  V4  findings[]: id (уникален в записи), severity P0–P3, req, where, what, fix — непустые;
  V5  approved: нет findings P0/P1; rejected|blocked: ≥ 1 finding;
  V6  not_checked — обязательный список (может быть пустым); approved запрещён, если там упомянут P0;
  V7  inputs (если указаны) ⊆ {git_diff, t0_outputs, brief, delta, screenshots} — гейт не читает прозу отчётов;
  V8  acceptance approved на UI-инкременте (ui: true) — нужен visual: {verdict: approved, artifact: <путь>}.
Release (детерминированный, без LLM): --release-ready — по лейну все обязательные гейты имеют последний verdict
approved; при --sha — на этом коммите (code/acceptance).

  python3 scripts/ci/validate-verdicts.py --file docs/modules/x/increments/001-a/verdicts.yaml
  python3 scripts/ci/validate-verdicts.py --all
  python3 scripts/ci/validate-verdicts.py --from-diff origin/main
  python3 scripts/ci/validate-verdicts.py --release-ready --file … [--sha <git sha>]
  python3 scripts/ci/validate-verdicts.py --self-test
Exit: 0 ok, 1 ошибки, 2 использование.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

import yaml

VERDICTS = ("approved", "rejected", "blocked")
SEVERITIES = ("P0", "P1", "P2", "P3")
INPUTS = ("git_diff", "t0_outputs", "brief", "delta", "screenshots")
FINDING_FIELDS = ("id", "severity", "req", "where", "what", "fix")
SHA_RE = re.compile(r"^[0-9a-f]{7,40}$")
GLOB = "docs/modules/*/increments/*/verdicts.yaml"


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_routing(root: Path) -> dict:
    p = root / "docs/process/model-routing.yaml"
    cfg = yaml.safe_load(p.read_text(encoding="utf-8")) if p.is_file() else {}
    return cfg or {}


def validate_doc(doc: object, routing: dict, where: str = "verdicts.yaml") -> list[str]:
    errs: list[str] = []
    gates_cfg = routing.get("gates") or {}
    lanes = routing.get("lanes") or {}

    def e(msg: str) -> None:
        errs.append(f"{where}: {msg}")

    if not isinstance(doc, dict):
        return [f"{where}: V1 корень должен быть mapping"]
    if doc.get("version") != 1:
        e("V1 version: ожидается 1")
    if doc.get("lane") not in lanes:
        e(f"V1 lane «{doc.get('lane')}» не из model-routing.yaml lanes ({', '.join(lanes)})")
    entries = doc.get("gates")
    if not isinstance(entries, list) or not entries:
        e("V1 gates: непустой список записей")
        return errs
    ui = bool(doc.get("ui", False))
    for n, g in enumerate(entries, 1):
        tag = f"gates[{n}]"
        if not isinstance(g, dict):
            e(f"{tag}: запись должна быть mapping")
            continue
        gate, verdict = g.get("gate"), g.get("verdict")
        if gate not in gates_cfg:
            e(f"{tag} V2 gate «{gate}» не из {', '.join(gates_cfg)}")
        tag = f"{tag}({gate})"
        if verdict not in VERDICTS:
            e(f"{tag} V2 verdict «{verdict}» не из {'|'.join(VERDICTS)}")
        if not SHA_RE.match(str(g.get("sha", ""))):
            e(f"{tag} V2 sha «{g.get('sha')}» — нужен 7–40 hex коммита")
        want = list((gates_cfg.get(gate) or {}).get("checklists") or [])
        have = g.get("checklists") or []
        if not isinstance(have, list):
            e(f"{tag} V3 checklists — список")
            have = []
        extra = [c for c in have if c not in want]
        if extra and gate in gates_cfg:
            e(f"{tag} V3 чек-листы не этого гейта: {', '.join(map(str, extra))}")
        missing = [c for c in want if c not in have]
        if verdict == "approved" and missing:
            e(f"{tag} V3 approved без чек-листов: {', '.join(missing)}")
        findings = g.get("findings") or []
        if not isinstance(findings, list):
            e(f"{tag} V4 findings — список")
            findings = []
        ids: set[str] = set()
        blocking = 0
        for k, f in enumerate(findings, 1):
            if not isinstance(f, dict):
                e(f"{tag} V4 findings[{k}] — mapping")
                continue
            for fld in FINDING_FIELDS:
                if not str(f.get(fld) or "").strip():
                    e(f"{tag} V4 findings[{k}] нет поля {fld}")
            if f.get("severity") and f.get("severity") not in SEVERITIES:
                e(f"{tag} V4 findings[{k}] severity «{f.get('severity')}» не из {'/'.join(SEVERITIES)}")
            fid = str(f.get("id") or "")
            if fid and fid in ids:
                e(f"{tag} V4 дубликат finding id {fid}")
            ids.add(fid)
            if f.get("severity") in ("P0", "P1"):
                blocking += 1
        if verdict == "approved" and blocking:
            e(f"{tag} V5 approved при {blocking} finding(s) P0/P1")
        if verdict in ("rejected", "blocked") and not findings:
            e(f"{tag} V5 {verdict} без findings")
        nc = g.get("not_checked")
        if not isinstance(nc, list):
            e(f"{tag} V6 not_checked — обязательный список (пустой = всё проверено)")
        elif verdict == "approved" and any(re.search(r"\bP0\b", str(x)) for x in nc):
            e(f"{tag} V6 approved при P0 в not_checked")
        inputs = g.get("inputs")
        if inputs is not None:
            bad = [i for i in (inputs or []) if i not in INPUTS]
            if bad:
                e(f"{tag} V7 недопустимые inputs: {', '.join(map(str, bad))} (только {', '.join(INPUTS)})")
        if gate == "acceptance" and verdict == "approved" and ui:
            vis = g.get("visual") or {}
            if not isinstance(vis, dict) or vis.get("verdict") != "approved" or not vis.get("artifact"):
                e(f"{tag} V8 UI-инкремент: acceptance approved требует visual: {{verdict: approved, artifact: …}}")
    return errs


def latest_by_gate(doc: dict) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for g in doc.get("gates") or []:
        if isinstance(g, dict) and g.get("gate"):
            out[g["gate"]] = g
    return out


def release_ready(doc: dict, routing: dict, sha: str | None = None, where: str = "verdicts.yaml") -> list[str]:
    errs = validate_doc(doc, routing, where)
    if errs:
        return errs
    lane = (routing.get("lanes") or {}).get(doc.get("lane")) or {}
    last = latest_by_gate(doc)
    for gate in lane.get("gates") or []:
        g = last.get(gate)
        if g is None:
            if gate == "spec" and doc.get("spec_skipped_reason"):
                continue
            errs.append(f"{where}: release — нет вердикта гейта {gate} (лейн {doc.get('lane')})")
        elif g.get("verdict") != "approved":
            errs.append(f"{where}: release — гейт {gate} = {g.get('verdict')}")
        elif sha and gate in ("code", "acceptance") and not (sha.startswith(str(g["sha"])) or str(g["sha"]).startswith(sha)):
            errs.append(f"{where}: release — гейт {gate} проверял {g['sha']}, а релизится {sha}")
    return errs


def changed_files(root: Path, base: str) -> list[Path]:
    try:
        out = subprocess.run(["git", "diff", "--name-only", "--diff-filter=AMR", f"{base}...HEAD"],
                             cwd=root, capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        raise SystemExit(f"validate-verdicts: git diff {base}...HEAD не удался: {exc}") from exc
    return [root / line for line in out.splitlines()
            if line.endswith("/verdicts.yaml") and line.startswith("docs/modules/")]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", action="append", type=Path, default=[])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--from-diff", metavar="BASE")
    ap.add_argument("--release-ready", action="store_true")
    ap.add_argument("--sha")
    ap.add_argument("--root", type=Path, default=repo_root())
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return subprocess.call([sys.executable, str(Path(__file__).with_name("test_validate_verdicts.py"))])
    root = args.root
    files = [p if p.is_absolute() else root / p for p in args.file]
    if args.all:
        files += sorted(root.glob(GLOB))
    if args.from_diff:
        files += changed_files(root, args.from_diff)
    if args.release_ready and len(files) != 1:
        print("validate-verdicts: --release-ready требует ровно один --file", file=sys.stderr)
        return 2
    if not files:
        print("validate-verdicts: нет verdicts.yaml в scope — skip")
        return 0
    routing = load_routing(root)
    errs: list[str] = []
    for f in dict.fromkeys(files):
        rel = f.relative_to(root) if f.is_relative_to(root) else f
        if not f.is_file():
            errs.append(f"{rel}: файл не найден")
            continue
        try:
            doc = yaml.safe_load(f.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            errs.append(f"{rel}: YAML: {exc}")
            continue
        errs += release_ready(doc, routing, args.sha, str(rel)) if args.release_ready \
            else validate_doc(doc, routing, str(rel))
    if errs:
        print(f"validate-verdicts: FAIL ({len(errs)})")
        for e in errs:
            print(f"  - {e}")
        return 1
    print(f"validate-verdicts: OK ({len(set(files))} file(s))" + (" — release ready" if args.release_ready else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
