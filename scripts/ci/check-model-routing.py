#!/usr/bin/env python3
"""check-model-routing — frontmatter `model:` каждого агента совпадает с docs/process/model-routing.yaml.

  python3 scripts/ci/check-model-routing.py            # exit 1 при расхождении / агенте без роли / роли без агента
  python3 scripts/ci/check-model-routing.py --apply    # переписать `model:` во frontmatter по таблице

Cursor принимает `model: inherit` или ID модели (опционально `id[effort=high]`); алиасов уровней нет,
поэтому тиры (reasoning/coding/fast/local) разворачиваются в значения здесь, а не в агентах.

v2 также проверяет: ровно 4 тира, lanes (gates ⊆ {spec, code, acceptance}), gates (tier существует,
каждый чек-лист — секция `## Checklist: <домен>` в теле агента гейта; visual — существующий агент).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

MODEL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*(\[[a-z]+=[a-z0-9]+(,[a-z]+=[a-z0-9]+)*\])?$")


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def frontmatter(text: str) -> tuple[list[str], int] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines, i
    return None


REQUIRED_TIERS = ("reasoning", "coding", "fast", "local")
GATES = ("spec", "code", "acceptance")


def check_schema(cfg: dict, agents: set[str], bodies: dict[str, str] | None = None) -> list[str]:
    """v2-схема: тиры, лейны, гейты (агент гейта + его чек-листы)."""
    errs: list[str] = []
    bodies = bodies or {}
    if cfg.get("version") != 2:
        errs.append("version: ожидается 2")
    tiers = cfg.get("tiers") or {}
    if tuple(sorted(tiers)) != tuple(sorted(REQUIRED_TIERS)):
        errs.append(f"tiers: нужны ровно {', '.join(REQUIRED_TIERS)} (есть: {', '.join(tiers) or '—'})")
    if cfg.get("default_tier") not in tiers:
        errs.append(f"default_tier «{cfg.get('default_tier')}» не из tiers")
    gates = cfg.get("gates") or {}
    if tuple(sorted(gates)) != tuple(sorted(GATES)):
        errs.append(f"gates: нужны ровно {', '.join(GATES)}")
    for g, spec in gates.items():
        spec = spec or {}
        if spec.get("tier") not in tiers:
            errs.append(f"gate {g}: неизвестный tier «{spec.get('tier')}»")
        agent = spec.get("agent")
        if agent not in agents:
            errs.append(f"gate {g}: агент «{agent}» не найден в .cursor/agents/")
        body = bodies.get(agent, "")
        for c in spec.get("checklists") or []:
            if agent in agents and f"## Checklist: {c}" not in body:
                errs.append(f"gate {g}: в .cursor/agents/{agent}.md нет секции «## Checklist: {c}»")
        if spec.get("visual") and spec["visual"] not in agents:
            errs.append(f"gate {g}: visual-агент «{spec['visual']}» не найден")
        if not spec.get("checklists"):
            errs.append(f"gate {g}: пустой список checklists")
    seen = [c for spec in gates.values() for c in (spec or {}).get("checklists") or []]
    dup = sorted({c for c in seen if seen.count(c) > 1})
    if dup:
        errs.append(f"gates: чек-лист в нескольких гейтах: {', '.join(dup)}")
    lanes = cfg.get("lanes") or {}
    if not lanes:
        errs.append("lanes: пусто")
    for name, lane in lanes.items():
        lane = lane or {}
        bad = [g for g in lane.get("gates") or [] if g not in GATES]
        if bad or not lane.get("gates"):
            errs.append(f"lane {name}: gates должны быть непустым подмножеством {', '.join(GATES)}")
        if "code" not in (lane.get("gates") or []):
            errs.append(f"lane {name}: гейт code обязателен (независимый аудит кода)")
    return errs


def expected(cfg: dict) -> tuple[dict[str, str], list[str]]:
    errs: list[str] = []
    tiers = cfg.get("tiers") or {}
    for t, v in tiers.items():
        if not isinstance(v, str) or not MODEL_RE.match(v):
            errs.append(f"tier {t}: недопустимое значение model «{v}»")
    out: dict[str, str] = {}
    for role, tier in (cfg.get("roles") or {}).items():
        if tier not in tiers:
            errs.append(f"{role}: неизвестный tier «{tier}»")
            continue
        out[role] = tiers[tier]
    return out, errs


def check(root: Path, apply: bool = False) -> list[str]:
    cfg = yaml.safe_load((root / "docs/process/model-routing.yaml").read_text(encoding="utf-8")) or {}
    want, errs = expected(cfg)
    agents = {p.stem: p for p in sorted((root / ".cursor/agents").glob("*.md"))}
    errs += check_schema(cfg, set(agents), {n: p.read_text(encoding="utf-8") for n, p in agents.items()})
    for role in sorted(set(want) - set(agents)):
        errs.append(f"{role}: роль в model-routing.yaml, но нет .cursor/agents/{role}.md")
    for name, path in agents.items():
        if name not in want:
            errs.append(f"{name}: агент без роли в model-routing.yaml")
            continue
        text = path.read_text(encoding="utf-8")
        fm = frontmatter(text)
        if fm is None:
            errs.append(f"{name}: нет frontmatter")
            continue
        lines, end = fm
        idx = next((i for i in range(1, end) if lines[i].startswith("model:")), None)
        have = lines[idx].split(":", 1)[1].strip() if idx is not None else None
        if have == want[name]:
            continue
        if apply:
            new = f"model: {want[name]}"
            if idx is None:
                name_idx = next((i for i in range(1, end) if lines[i].startswith("name:")), 0)
                lines.insert(name_idx + 1, new)
            else:
                lines[idx] = new
            path.write_text("\n".join(lines) + ("\n" if text.endswith("\n") else ""), encoding="utf-8")
        else:
            errs.append(f"{name}: model «{have}» ≠ «{want[name]}» (tier {cfg['roles'][name]})")
    return errs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--root", type=Path, default=repo_root())
    args = ap.parse_args(argv)
    errs = check(args.root, args.apply)
    if errs:
        print("check-model-routing: FAIL")
        for e in errs:
            print(f"  - {e}")
        return 1
    print("check-model-routing: OK" + (" (applied)" if args.apply else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
