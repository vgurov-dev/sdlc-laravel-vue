#!/usr/bin/env python3
"""Оценка токенов контекста кита: always-on правила, агенты, навыки.

Что считается «всегда в контексте» (always-on) — то, что платится в каждом запросе:
  * тела правил `.cursor/rules/*.mdc` с `alwaysApply: true`;
  * `AGENTS.md` в корне; в ките (где его нет) — `AGENTS.example.md`, помечается в отчёте как шаблон:
    проект копирует его в AGENTS.md, и именно этот размер он будет платить в каждом запросе;
  * name+description каждого агента (список субагентов) и каждого навыка (каталог навыков).
Тела агентов/навыков и glob-правила грузятся по требованию — для них даётся отдельная таблица.

Оценка токенов: по умолчанию эвристика `ASCII/4 + не-ASCII/2` (кириллица ≈ 2 символа на токен);
если установлен `tiktoken` с локальным кэшем — используется cl100k_base (`--estimator tiktoken|approx|auto`).

Usage:
  python3 scripts/ci/token-baseline.py --write            # обновить docs/process/token-baseline.md
  python3 scripts/ci/token-baseline.py --check            # CI: предупреждения при росте (exit 0)
  python3 scripts/ci/token-baseline.py --check --strict   # exit 1 при превышении бюджета
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None  # type: ignore

BASELINE_PATH = "docs/process/token-baseline.md"
BUDGET_PATH = "docs/process/token-budget.json"
FM_RE = re.compile(r"\A---\n(.*?)\n---\n?", re.S)


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def make_estimator(kind: str):
    if kind in ("auto", "tiktoken"):
        try:
            import tiktoken  # type: ignore

            enc = tiktoken.get_encoding("cl100k_base")
            return "tiktoken cl100k_base", lambda s: len(enc.encode(s))
        except Exception:  # noqa: BLE001 — нет пакета/кэша офлайн
            if kind == "tiktoken":
                print("ERROR: tiktoken недоступен (нет пакета или офлайн-кэша)", file=sys.stderr)
                sys.exit(2)

    def approx(s: str) -> int:
        ascii_n = sum(1 for c in s if ord(c) < 128)
        return math.ceil(ascii_n / 4 + (len(s) - ascii_n) / 2)

    return "approx (ASCII/4 + non-ASCII/2)", approx


def frontmatter(text: str) -> tuple[dict, str]:
    m = FM_RE.match(text)
    if not m:
        return {}, text
    meta: dict = {}
    if yaml is not None:
        try:
            loaded = yaml.safe_load(m.group(1))
            meta = loaded if isinstance(loaded, dict) else {}
        except yaml.YAMLError:
            meta = {}
    if not meta:
        for line in m.group(1).splitlines():
            if ":" in line and not line.startswith((" ", "\t")):
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    return meta, text[m.end():]


def collect(root: Path, est) -> dict:
    data: dict = {"rules": [], "agents": [], "skills": [], "agents_md": None}
    for f in sorted((root / ".cursor/rules").glob("*.mdc")):
        text = f.read_text(encoding="utf-8")
        meta, _ = frontmatter(text)
        always = bool(meta.get("alwaysApply") is True)
        mode = "always" if always else ("glob" if meta.get("globs") else "requestable")
        data["rules"].append({
            "name": f.name, "mode": mode, "tokens": est(text),
            "desc_tokens": est(str(meta.get("description", ""))),
        })
    for f in sorted((root / ".cursor/agents").glob("*.md")):
        text = f.read_text(encoding="utf-8")
        meta, _ = frontmatter(text)
        catalog = f"{meta.get('name', f.stem)}: {meta.get('description', '')}"
        data["agents"].append({"name": f.stem, "tokens": est(text), "catalog_tokens": est(catalog)})
    for d in sorted(p for p in (root / ".cursor/skills").iterdir() if p.is_dir()):
        sk = d / "SKILL.md"
        if not sk.is_file():
            continue
        text = sk.read_text(encoding="utf-8")
        meta, _ = frontmatter(text)
        extra = sum(est(p.read_text(encoding="utf-8", errors="ignore")) for p in d.rglob("*")
                    if p.is_file() and p != sk and p.suffix in {".md", ".mdc", ".yaml", ".yml", ".txt"})
        catalog = f"{meta.get('name', d.name)}: {meta.get('description', '')}"
        data["skills"].append({"name": d.name, "tokens": est(text), "catalog_tokens": est(catalog), "extra_tokens": extra})
    for name in ("AGENTS.md", "AGENTS.example.md"):
        am = root / name
        if am.is_file():
            data["agents_md"] = est(am.read_text(encoding="utf-8"))
            data["agents_md_source"] = name
            break
    return data


def totals(data: dict) -> dict:
    always_rules = sum(r["tokens"] for r in data["rules"] if r["mode"] == "always")
    req_desc = sum(r["desc_tokens"] for r in data["rules"] if r["mode"] == "requestable")
    agents_cat = sum(a["catalog_tokens"] for a in data["agents"])
    skills_cat = sum(s["catalog_tokens"] for s in data["skills"])
    agents_md = data["agents_md"] or 0
    return {
        "always_rules": always_rules, "requestable_rule_descriptions": req_desc, "agents_catalog": agents_cat,
        "skills_catalog": skills_cat, "agents_md": agents_md,
        "always_on_total": always_rules + req_desc + agents_cat + skills_cat + agents_md,
        "agents_bodies": sum(a["tokens"] for a in data["agents"]),
        "skills_bodies": sum(s["tokens"] for s in data["skills"]),
        "skills_extra": sum(s["extra_tokens"] for s in data["skills"]),
        "glob_rules": sum(r["tokens"] for r in data["rules"] if r["mode"] != "always"),
    }


def fingerprint(data: dict) -> str:
    h = hashlib.sha1(json.dumps(data, sort_keys=True).encode()).hexdigest()
    return h[:12]


def render(data: dict, tot: dict, estimator: str) -> str:
    L: list[str] = []
    L.append("# Token baseline")
    L.append("")
    L.append("> Файл генерируется: `python3 scripts/ci/token-baseline.py --write`. Не править вручную.  ")
    L.append(f"> Оценщик: **{estimator}**. Это оценка, а не биллинг; важна динамика между PR.  ")
    L.append(f"> Fingerprint: `{fingerprint(data)}`")
    L.append("")
    L.append("## Итого")
    L.append("")
    L.append("| Показатель | Токены |")
    L.append("| --- | ---: |")
    L.append(f"| **Always-on контекст (в каждом запросе)** | **{tot['always_on_total']}** |")
    L.append(f"| — always-правила (`alwaysApply: true`) | {tot['always_rules']} |")
    L.append(f"| — каталог агентов (name+description, {len(data['agents'])} шт.) | {tot['agents_catalog']} |")
    L.append(f"| — каталог навыков (name+description, {len(data['skills'])} шт.) | {tot['skills_catalog']} |")
    L.append(f"| — description requestable-правил | {tot['requestable_rule_descriptions']} |")
    src = data.get("agents_md_source") or "AGENTS.md"
    label = "AGENTS.md" if src == "AGENTS.md" else f"{src} (шаблон AGENTS.md кита)"
    L.append(f"| — {label} | {tot['agents_md']} |")
    L.append(f"| Тела агентов (по требованию, все вместе) | {tot['agents_bodies']} |")
    L.append(f"| Тела SKILL.md (по требованию, все вместе) | {tot['skills_bodies']} |")
    L.append(f"| Доп. файлы навыков (rules/, references) | {tot['skills_extra']} |")
    L.append(f"| Glob/requestable-правила, тела | {tot['glob_rules']} |")
    L.append("")
    L.append("## Правила `.cursor/rules`")
    L.append("")
    L.append("| Правило | Режим | Токены |")
    L.append("| --- | --- | ---: |")
    for r in sorted(data["rules"], key=lambda x: (-(x["mode"] == "always"), -x["tokens"])):
        L.append(f"| `{r['name']}` | {r['mode']} | {r['tokens']} |")
    L.append("")
    L.append("## Агенты `.cursor/agents`")
    L.append("")
    L.append("| Агент | Тело | В каталоге |")
    L.append("| --- | ---: | ---: |")
    for a in sorted(data["agents"], key=lambda x: -x["tokens"]):
        L.append(f"| `{a['name']}` | {a['tokens']} | {a['catalog_tokens']} |")
    L.append("")
    L.append("## Навыки `.cursor/skills`")
    L.append("")
    L.append("| Навык | SKILL.md | В каталоге | Доп. файлы |")
    L.append("| --- | ---: | ---: | ---: |")
    for s in sorted(data["skills"], key=lambda x: -(x["tokens"] + x["extra_tokens"])):
        L.append(f"| `{s['name']}` | {s['tokens']} | {s['catalog_tokens']} | {s['extra_tokens']} |")
    L.append("")
    return "\n".join(L)


def check(root: Path, data: dict, tot: dict, strict: bool, est_name: str) -> int:
    budget_file = root / BUDGET_PATH
    budget = json.loads(budget_file.read_text(encoding="utf-8")) if budget_file.is_file() else {}
    problems: list[str] = []
    lim = budget.get("always_on_max")
    if lim and tot["always_on_total"] > lim:
        problems.append(f"always-on контекст {tot['always_on_total']} > бюджета {lim} токенов")
    lim = budget.get("always_rules_max")
    if lim and tot["always_rules"] > lim:
        problems.append(f"always-правила {tot['always_rules']} > {lim}")
    for kind, key in (("agents", "agent_max"), ("skills", "skill_max")):
        lim = budget.get(key)
        for item in data[kind]:
            if lim and item["tokens"] > lim:
                problems.append(f"{kind[:-1]} `{item['name']}` {item['tokens']} > {lim} токенов")
    base = root / BASELINE_PATH
    if not base.is_file() or f"`{fingerprint(data)}`" not in base.read_text(encoding="utf-8"):
        problems.append(f"{BASELINE_PATH} устарел — выполните `python3 scripts/ci/token-baseline.py --write` и закоммитьте")
    print(f"token-baseline: always-on={tot['always_on_total']} tokens ({est_name}); "
          f"agents={len(data['agents'])}, skills={len(data['skills'])}, rules={len(data['rules'])}")
    for p in problems:
        print(f"::warning title=token budget::{p}")
    if problems and strict:
        print("token-baseline: FAIL (strict)", file=sys.stderr)
        return 1
    print("token-baseline: " + ("warnings above (non-blocking)" if problems else "OK"))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help=f"записать {BASELINE_PATH}")
    ap.add_argument("--check", action="store_true", help="сравнить с token-budget.json")
    ap.add_argument("--strict", action="store_true", help="--check: exit 1 при превышении")
    ap.add_argument("--estimator", choices=["auto", "approx", "tiktoken"], default="approx")
    ap.add_argument("--root")
    args = ap.parse_args()
    root = Path(args.root).resolve() if args.root else repo_root()
    name, est = make_estimator(args.estimator)
    data = collect(root, est)
    tot = totals(data)
    if args.write:
        (root / BASELINE_PATH).write_text(render(data, tot, name) + "\n", encoding="utf-8")
        print(f"token-baseline: wrote {BASELINE_PATH} (always-on={tot['always_on_total']})")
    if args.check:
        return check(root, data, tot, args.strict, name)
    if not args.write:
        print(render(data, tot, name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
