#!/usr/bin/env python3
"""generate-release-notes — Markdown release notes из инкрементов docflow v2. 0 LLM-токенов.

Читает docs/modules/<module>/increments/<NNN-slug>/{delta.yaml, brief.md} (+ verdicts.yaml, если есть)
и пишет Markdown: цель, лейн, добавленные / изменённые / удалённые требования с AC, изменения data-spec,
флаг контрактов, вне скоупа, риски, итог гейтов.

  python3 scripts/ci/generate-release-notes.py --increment orders/001-example
  python3 scripts/ci/generate-release-notes.py --from-diff origin/main --output build/release-notes.md
  python3 scripts/ci/generate-release-notes.py --all --title "Release 1.4.0"
  python3 scripts/ci/generate-release-notes.py --self-test
Exit: 0 ok (в т.ч. «нет инкрементов»), 1 ошибки чтения, 2 использование.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

import yaml

INC_RE = re.compile(r"^docs/modules/([^/]+)/increments/([^/]+)/")
GOAL_RE = re.compile(r"\*\*Цель[^*]*\*\*\s*(.+?)\s*$")
LANE_RE = re.compile(r"\*\*Лейн:\*\*\s*`?([a-z]+)`?")
SECTION_RE = re.compile(r"^##\s+(.+?)\s*$")
GATE_TITLES = {"spec": "Spec", "code": "Code", "acceptance": "Acceptance"}


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def inc_dir(root: Path, inc_id: str) -> Path:
    module, _, slug = inc_id.partition("/")
    if not module or not slug:
        raise ValueError(f"increment id «{inc_id}» — нужен <module>/<NNN-slug>")
    return root / "docs/modules" / module / "increments" / slug


def changed_increments(root: Path, base: str) -> list[str]:
    out = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"], cwd=root,
                         capture_output=True, text=True, check=True).stdout
    ids: dict[str, None] = {}
    for line in out.splitlines():
        m = INC_RE.match(line)
        if m:
            ids[f"{m.group(1)}/{m.group(2)}"] = None
    return [i for i in ids if (inc_dir(root, i) / "delta.yaml").is_file()]


def all_increments(root: Path) -> list[str]:
    return [f"{p.parts[-4]}/{p.parts[-2]}" for p in sorted(root.glob("docs/modules/*/increments/*/delta.yaml"))]


def parse_brief(text: str) -> dict:
    info: dict = {"goal": "", "lane": "", "sections": {}}
    current = None
    for line in text.splitlines():
        if not info["goal"] and (m := GOAL_RE.search(line)):
            info["goal"] = m.group(1).strip()
        if not info["lane"] and (m := LANE_RE.search(line)):
            info["lane"] = m.group(1)
        if m := SECTION_RE.match(line):
            current = m.group(1).lower()
            info["sections"][current] = []
            continue
        if current is not None:
            item = line.strip()
            if item.startswith(("- ", "* ")) and item[2:].strip() not in ("", "…", "..."):
                info["sections"][current].append(item[2:].strip())
    return info


def section(info: dict, *prefixes: str) -> list[str]:
    for name, items in info["sections"].items():
        if name.startswith(prefixes):
            return items
    return []


def req_lines(reqs: list) -> list[str]:
    lines = []
    for r in reqs or []:
        if isinstance(r, str):
            lines.append(f"- `{r}`")
            continue
        head = f"- `{r.get('id', '?')}`"
        if r.get("title"):
            head += f" — {r['title']}"
        if r.get("priority"):
            head += f" ({r['priority']})"
        lines.append(head)
        for ac in r.get("acceptance") or []:
            if isinstance(ac, dict):
                lines.append(f"  - `{ac.get('id', '?')}`: {ac.get('text', '')}".rstrip())
    return lines


def gates_line(verdicts: dict) -> str:
    last: dict[str, dict] = {}
    for g in verdicts.get("gates") or []:
        if isinstance(g, dict) and g.get("gate"):
            last[g["gate"]] = g
    parts = [f"{GATE_TITLES.get(k, k)}: {v.get('verdict', '?')} @ `{str(v.get('sha', ''))[:7]}`" for k, v in last.items()]
    return " · ".join(parts)


def render_increment(root: Path, inc_id: str) -> str:
    d = inc_dir(root, inc_id)
    delta = yaml.safe_load((d / "delta.yaml").read_text(encoding="utf-8")) or {}
    brief = parse_brief((d / "brief.md").read_text(encoding="utf-8")) if (d / "brief.md").is_file() else parse_brief("")
    out = [f"### `{inc_id}`" + (f" — {brief['goal']}" if brief["goal"] else ""), ""]
    lane = brief["lane"] if brief["lane"] in ("fast", "standard", "critical", "bootstrap") else ""
    vfile = d / "verdicts.yaml"
    verdicts = yaml.safe_load(vfile.read_text(encoding="utf-8")) or {} if vfile.is_file() else {}
    lane = verdicts.get("lane") or lane
    meta = []
    if lane:
        meta.append(f"Лейн: `{lane}`")
    if verdicts:
        meta.append(f"Гейты: {gates_line(verdicts)}")
    if meta:
        out += [" · ".join(meta), ""]
    for title, key in (("Добавлено", "add"), ("Изменено", "change"), ("Удалено", "remove")):
        lines = req_lines((delta.get(key) or {}).get("requirements"))
        if lines:
            out += [f"**{title}:**", *lines, ""]
    data = delta.get("data") or []
    if data:
        ids = [f"`{x.get('id')}`" if isinstance(x, dict) else f"`{x}`" for x in data]
        out += [f"**Данные (data-spec):** {', '.join(ids)}", ""]
    if delta.get("contracts_changed"):
        out += ["**Контракты:** изменены (`contracts/`, OpenAPI) — см. проверку `api-contracts`.", ""]
    for title, prefixes in (("Вне скоупа", ("вне скоупа", "out of scope")), ("Риски", ("риски", "risks"))):
        items = section(brief, *prefixes)
        if items:
            out += [f"**{title}:**", *[f"- {i}" for i in items], ""]
    return "\n".join(out).rstrip() + "\n"


def render(root: Path, ids: list[str], title: str) -> str:
    head = f"# {title}\n"
    if not ids:
        return head + "\nНет инкрементов в выборке.\n"
    by_module: dict[str, list[str]] = {}
    for i in ids:
        by_module.setdefault(i.split("/", 1)[0], []).append(i)
    parts = [head]
    for module in sorted(by_module):
        parts.append(f"\n## Модуль `{module}`\n")
        parts += ["\n" + render_increment(root, i) for i in sorted(by_module[module])]
    return "".join(parts)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--increment", action="append", default=[], help="<module>/<NNN-slug>, можно несколько раз")
    ap.add_argument("--from-diff", metavar="BASE", help="инкременты, затронутые в BASE...HEAD")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--title", default="Release notes")
    ap.add_argument("--output", type=Path, help="файл; по умолчанию stdout")
    ap.add_argument("--root", type=Path, default=repo_root())
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return subprocess.call([sys.executable, str(Path(__file__).with_name("test_generate_release_notes.py"))])
    if not (args.increment or args.from_diff or args.all):
        ap.print_usage(sys.stderr)
        return 2
    root = args.root
    ids = list(args.increment)
    try:
        if args.from_diff:
            ids += changed_increments(root, args.from_diff)
        if args.all:
            ids += all_increments(root)
        ids = list(dict.fromkeys(ids))
        for i in ids:
            if not (inc_dir(root, i) / "delta.yaml").is_file():
                raise ValueError(f"{i}: нет delta.yaml")
        md = render(root, ids, args.title)
    except (ValueError, OSError, yaml.YAMLError, subprocess.CalledProcessError) as exc:
        print(f"generate-release-notes: {exc}", file=sys.stderr)
        return 1
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(md, encoding="utf-8")
        print(f"generate-release-notes: {len(ids)} increment(s) → {args.output}")
    else:
        sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
