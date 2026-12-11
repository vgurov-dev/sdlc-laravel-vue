#!/usr/bin/env python3
"""next-wave.py — детерминированно вычисляет следующую волну конвейера инкремента (docflow v2, roster v2).

Оркестратор не решает «что дальше» по памяти. Скрипт читает:
  * docs/process/config.yaml  (stages/order, lanes, optional_roles, done_requires)
  * docs/modules/<module>/increments/<NNN-slug>/pipeline/state.yaml  (lane, status, current_stage, scope_overrides)
  * docs/modules/<module>/increments/<NNN-slug>/pipeline/events.log   (stage_enter / stage_done / handoff_rejected / ...)
и печатает: какие роли запускать в следующей волне, какие решения нужны (scope), дрейф `current_stage`
и готовые строки для events.log.

Модель: author-стадия (spec-author, architect, …) — один проход, завершена по `stage_done`;
gate-стадия (spec-gate, code-gate, acceptance-gate) — завершена по `stage_done | <gate> | verdict=approved`.
`rejected` гейта возвращает работу авторам из `covers` (или адресатам `handoff_rejected | <gate>-><role>`),
после их `stage_done` гейт запускается повторно (re-audit).

Использование:
  python3 .cursor/scripts/next-wave.py --increment <module>/<NNN-slug> [--json] [--root <repo>]
  python3 .cursor/scripts/next-wave.py --self-test

Коды возврата: 0 — волна для запуска или инкремент готов к done; 3 — нет волны (blocked / нужно решение);
2 — ошибка использования/конфигурации.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import unittest
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None  # type: ignore

TERMINAL_STATUSES = frozenset({"done", "archived", "failed"})


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_state_helpers():
    path = Path(__file__).resolve().with_name("pipeline_state.py")
    spec = importlib.util.spec_from_file_location("pipeline_state_nw", path)
    if not spec or not spec.loader:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


@dataclass
class Event:
    idx: int
    ts: str
    kind: str
    role: str
    tail: str


def parse_events(text: str) -> list[Event]:
    out: list[Event] = []
    for i, raw in enumerate(text.splitlines()):
        parts = [p.strip() for p in raw.strip().split("|")]
        if len(parts) < 3 or not parts[1]:
            continue
        out.append(Event(i, parts[0], parts[1], parts[2], " | ".join(parts[3:])))
    return out


@dataclass
class Stage:
    id: str
    order: int
    role: str
    gate: str | None = None
    covers: list[str] = field(default_factory=list)


@dataclass
class Progress:
    stage: str
    complete: bool = False
    blocked: bool = False
    verdict: str | None = None
    action: str | None = None           # run | continue | remediate | re-audit
    roles: list[str] = field(default_factory=list)
    reason: str = ""
    started: bool = False


def load_stages(config: dict, lane: str) -> list[Stage]:
    over = (config.get("order_overrides") or {}).get(lane) or {}
    out: list[Stage] = []
    for d in config.get("stages") or []:
        order = int((over.get(d["id"]) if isinstance(over, dict) else None) or d["order"])
        out.append(Stage(d["id"], order, d["role"], d.get("gate"), list(d.get("covers") or [])))
    if not out:
        raise ValueError("config.yaml: пустой stages[]")
    return out


def _role_events(events: list[Event], role: str) -> list[Event]:
    return [e for e in events if e.role == role and e.kind in ("stage_enter", "stage_done")]


def author_progress(st: Stage, events: list[Event]) -> Progress:
    evs = _role_events(events, st.role)
    pr = Progress(st.id, started=bool(evs))
    last_done = max((e.idx for e in evs if e.kind == "stage_done"), default=-1)
    if last_done >= 0 and not any(e.kind == "stage_enter" and e.idx > last_done for e in evs):
        pr.complete = True
        return pr
    pr.action = "continue" if evs and evs[-1].kind == "stage_enter" else "run"
    pr.roles = [st.role]
    return pr


def gate_progress(st: Stage, events: list[Event], authors: dict[str, Stage], active: set[str], hs) -> Progress:
    evs = _role_events(events, st.role)
    pr = Progress(st.id, started=bool(evs))
    verdicts = [e for e in evs if e.kind == "stage_done" and hs.VERDICT.search(e.tail)]
    last = verdicts[-1] if verdicts else None
    after = last.idx if last else -1
    covered = [authors[c].role for c in st.covers if c in authors and c in active]
    fresh = [r for r in covered if any(e.kind == "stage_done" and e.idx > after for e in _role_events(events, r))]
    if last:
        pr.verdict = hs.normalize_verdict(hs.VERDICT.search(last.tail).group(1))
        if pr.verdict == "approved" and not fresh:
            pr.complete = True
            return pr
        if pr.verdict == "blocked" and not fresh:
            pr.blocked = True
            pr.reason = f"{st.role} verdict=blocked — снять блокер, затем перезапустить гейт"
            return pr
        if pr.verdict == "rejected" and not fresh:
            targets = [e.role.split("->", 1)[1] for e in events
                       if e.kind == "handoff_rejected" and e.idx > after and e.role.startswith(f"{st.role}->")]
            pr.roles = [r for r in dict.fromkeys(targets)] or covered
            pr.action = "remediate"
            pr.reason = f"{st.role} verdict=rejected — доработка авторами"
            return pr
        pr.action = "re-audit"
        pr.reason = "после вердикта есть новая работа авторов — повторный прогон гейта"
        pr.roles = [st.role]
        return pr
    entered = any(e.kind == "stage_enter" for e in evs)
    pr.action = "continue" if entered else "run"
    pr.roles = [st.role]
    return pr


@dataclass
class Plan:
    increment: str
    lane: str
    state_status: str
    recorded_stage: str | None
    status: str = "wave"                 # wave | done_ready | blocked | needs_decision
    order: int | None = None
    steps: list[dict] = field(default_factory=list)
    blocked_stages: list[dict] = field(default_factory=list)
    decisions_needed: list[dict] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    completed_stages: list[str] = field(default_factory=list)
    skipped_stages: list[str] = field(default_factory=list)
    suggested_events: list[str] = field(default_factory=list)
    message: str = ""

    def to_dict(self) -> dict:
        return self.__dict__.copy()


def increment_dir(root: Path, increment: str) -> Path:
    """`<module>/<NNN-slug>` → docs/modules/<module>/increments/<NNN-slug>."""
    module, _, inc = increment.partition("/")
    if not module or not inc or "/" in inc:
        raise ValueError(f"--increment ожидает `<module>/<NNN-slug>`, получено `{increment}`")
    return root / "docs/modules" / module / "increments" / inc


def lane_matrix(config: dict, lane: str, scope: dict[str, str], hs) -> dict[str, str]:
    lanes = config.get("lanes") or {}
    out = dict(lanes.get(lane) or {})
    for key, val in scope.items():
        if key not in hs.SCOPE_FLAG_KEYS and val in ("required", "optional", "scope", "skipped"):
            out[key] = val
    return out


def visual_pending(config: dict, lane: str, req: dict[str, str], events: list[Event],
                   done: set[str], frontend_active: bool, before: str) -> dict | None:
    for role in config.get("optional_roles") or []:
        if role.get("before_stage") != before or lane not in (role.get("required_lanes") or []):
            continue
        if role.get("when") == "ui_scope" and not frontend_active:
            continue
        if role.get("after_stage") and role["after_stage"] not in done:
            continue
        rid = role["id"]
        if any(e.kind == "stage_done" and e.role == rid for e in events):
            continue
        waiver = config.get("waiver_event", "artifact_gate_waived")
        if any(e.kind == waiver and e.role == role.get("artifact", "") for e in events):
            continue
        return role
    return None


def compute_plan(root: Path, increment: str, now: datetime | None = None) -> Plan:
    hs = load_state_helpers()
    config = hs.load_config(root)
    inc_dir = increment_dir(root, increment)
    state_path = inc_dir / "pipeline/state.yaml"
    events_path = inc_dir / "pipeline/events.log"
    if not state_path.is_file():
        raise FileNotFoundError(f"нет {state_path.relative_to(root)} — инкремент не инициализирован")
    state_text = state_path.read_text(encoding="utf-8")
    state = hs.parse_state(state_text)
    status = hs.normalize_status(state.get("status", "executing"))
    lane = state.get("lane") or config.get("default_lane", "standard")
    if lane not in (config.get("lanes") or {}):
        raise ValueError(f"lane `{lane}` отсутствует в config.yaml → lanes")
    events = parse_events(events_path.read_text(encoding="utf-8")) if events_path.is_file() else []
    plan = Plan(increment=increment, lane=lane, state_status=status, recorded_stage=state.get("current_stage"))
    stamp = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")

    if status in TERMINAL_STATUSES:
        plan.status = "done_ready" if status == "done" else "blocked"
        plan.message = f"state.status={status} — волн нет"
        return plan
    if status == "blocked":
        m = re.search(r"^blocking_reason:\s*(.+)$", state_text, re.M)
        plan.warnings.append(f"state.status=blocked ({m.group(1).strip() if m else '—'}); волна ниже посчитана справочно")

    req = lane_matrix(config, lane, hs.parse_scope_overrides(state_text), hs)
    stages = load_stages(config, lane)
    authors = {s.id: s for s in stages if not s.gate}

    def r(sid: str) -> str:
        return req.get(sid, "scope")

    def is_active(s: Stage) -> bool:
        if r(s.id) == "required":
            return True
        if r(s.id) == "skipped":
            return False
        return bool(_role_events(events, s.role))

    active = {s.id for s in stages if is_active(s)}
    plan.skipped_stages = [s.id for s in stages if r(s.id) == "skipped"]
    progress: dict[str, Progress] = {}
    for s in stages:
        progress[s.id] = gate_progress(s, events, authors, active, hs) if s.gate else author_progress(s, events)

    groups: dict[int, list[Stage]] = {}
    for s in stages:
        groups.setdefault(s.order, []).append(s)

    for order in sorted(groups):
        group = groups[order]
        act = [s for s in group if s.id in active]
        undecided = [s for s in group if r(s.id) in ("scope", "optional") and s.id not in active]
        pending = [s for s in act if not progress[s.id].complete]
        plan.completed_stages.extend(s.id for s in act if progress[s.id].complete)
        if undecided and not pending:
            for s in undecided:
                plan.decisions_needed.append({
                    "stage": s.id, "matrix": r(s.id),
                    "how": f"задать scope_overrides.{s.id}: required|skipped в state.yaml и записать причину в events.log",
                })
            plan.status, plan.order = "needs_decision", order
            plan.message = f"order {order}: нужно решение по scope: {', '.join(s.id for s in undecided)}"
            return plan
        if not pending:
            continue
        plan.order = order
        for s in undecided:
            plan.warnings.append(f"{s.id}: `{r(s.id)}` в матрице лейна и не активирована — задайте scope_overrides.{s.id}")
        for s in pending:
            pr = progress[s.id]
            if pr.blocked:
                plan.blocked_stages.append({"stage": s.id, "reason": pr.reason})
                continue
            if s.gate and pr.action == "run":
                done = {x for x, p in progress.items() if p.complete}
                vis = visual_pending(config, lane, req, events, done, "frontend" in active, s.id)
                if vis:
                    plan.steps.append({"stage": s.id, "role": vis["id"], "action": "run", "skill": vis.get("skill"),
                                       "reason": f"обязателен до {s.role} (artifact {vis.get('artifact')})",
                                       "agent_file": f".cursor/agents/{vis['id']}.md"})
                    continue
            for role in pr.roles:
                plan.steps.append({"stage": s.id, "role": role, "action": pr.action, "reason": pr.reason,
                                   "agent_file": f".cursor/agents/{role}.md"})
        if not plan.steps:
            plan.status = "blocked"
            plan.message = "все стадии волны заблокированы вердиктом blocked"
        else:
            plan.status = "wave"
            plan.message = f"order {order}: {len(plan.steps)} шаг(ов)" + (" (параллельно)" if len(plan.steps) > 1 else "")
            for st in plan.steps:
                if st["action"] in ("run", "remediate", "re-audit"):
                    plan.suggested_events.append(f"{stamp} | stage_enter | {st['role']} | lane={lane}")
            if plan.blocked_stages:
                plan.warnings.append("часть стадий волны заблокирована — см. blocked_stages")
        roles = [st["role"] for st in plan.steps]
        if plan.recorded_stage and roles and plan.recorded_stage not in roles:
            plan.warnings.append(f"дрейф: state.current_stage=`{plan.recorded_stage}`, а по events.log следующая(ие) роль(и): {', '.join(roles)}")
        return plan

    missing = [f for f in config.get("done_requires") or [] if not (inc_dir / f).is_file()]
    if missing:
        plan.status = "blocked"
        plan.message = "все стадии пройдены, но для done не хватает: " + ", ".join(missing)
    else:
        plan.status = "done_ready"
        plan.message = "все стадии пройдены: можно выставить state.status=done (релиз — validate-verdicts --release-ready)"
        plan.suggested_events.append(f"{stamp} | stage_done | pipeline-orchestrator | status=done")
    return plan


def render(plan: Plan) -> str:
    lines = [f"# next-wave: increment={plan.increment} lane={plan.lane} status={plan.state_status}",
             f"result: {plan.status} — {plan.message}"]
    if plan.steps:
        lines.append(f"wave (order {plan.order}), запускать {'параллельно' if len(plan.steps) > 1 else 'одну роль'}:")
        for s in plan.steps:
            lines.append(f"  - {s['role']}  [{s['action']}]  {s['agent_file']}" + (f"  — {s['reason']}" if s.get("reason") else ""))
    for d in plan.blocked_stages:
        lines.append(f"blocked: {d['stage']} — {d['reason']}")
    for d in plan.decisions_needed:
        lines.append(f"decision: {d['stage']} ({d['matrix']}) — {d['how']}")
    for w in plan.warnings:
        lines.append(f"warning: {w}")
    if plan.completed_stages:
        lines.append("completed: " + ", ".join(plan.completed_stages))
    if plan.skipped_stages:
        lines.append("skipped: " + ", ".join(plan.skipped_stages))
    if plan.suggested_events:
        lines.append("events.log (добавить при старте волны):")
        lines.extend(f"  {e}" for e in plan.suggested_events)
    lines.append("после волны: обновить state.yaml (current_stage, updated_at) и добавить stage_done/handoff_* в events.log")
    return "\n".join(lines)


def exit_code(plan: Plan) -> int:
    return 0 if plan.status in ("wave", "done_ready") else 3


def run_self_test() -> int:
    tests = Path(__file__).resolve().parents[2] / "scripts/ci/test_next_wave.py"
    suite = unittest.defaultTestLoader.discover(str(tests.parent), pattern=tests.name)
    res = unittest.TextTestRunner(verbosity=1).run(suite)
    return 0 if res.wasSuccessful() else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--increment", help="<module>/<NNN-slug> (docs/modules/<module>/increments/<NNN-slug>)")
    ap.add_argument("--root", help="корень репозитория (по умолчанию — вычисляется от скрипта)")
    ap.add_argument("--json", action="store_true", help="машинный вывод")
    ap.add_argument("--self-test", action="store_true", help="прогнать unit-тесты scripts/ci/test_next_wave.py")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if yaml is None:
        print("ERROR: нужен PyYAML (pip install pyyaml)", file=sys.stderr)
        return 2
    if not args.increment:
        ap.error("--increment обязателен")
    root = Path(args.root).resolve() if args.root else repo_root()
    try:
        plan = compute_plan(root, args.increment)
    except (FileNotFoundError, ValueError) as exc:
        print(f"next-wave: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(plan.to_dict(), ensure_ascii=False, indent=2) if args.json else render(plan))
    return exit_code(plan)


if __name__ == "__main__":
    raise SystemExit(main())
