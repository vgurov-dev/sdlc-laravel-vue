#!/usr/bin/env python3
"""next-wave.py — детерминированно вычисляет следующую волну конвейера инкремента (docflow v2).

Оркестратор не должен решать «что дальше» по памяти. Скрипт читает:
  * docs/process/config.yaml  (domains/order, lanes, order_overrides, hard_gates,
                               orchestrator_optional_roles)
  * docs/modules/<module>/increments/<NNN-slug>/pipeline/state.yaml  (lane, status, current_stage, scope_overrides)
  * docs/modules/<module>/increments/<NNN-slug>/pipeline/events.log   (stage_enter / stage_done / handoff_rejected / ...)
и печатает: какие роли запускать в следующей волне, какие решения нужны от человека/оркестратора
(scope), какие гейты не выполнены, дрейф `current_stage`, и готовые строки для events.log.

Парсеры config/state и нормализация вердиктов — .cursor/scripts/pipeline_state.py.
Вердикты гейтов — increments/<NNN-slug>/verdicts.yaml (scripts/ci/validate-verdicts.py).

Использование:
  python3 .cursor/scripts/next-wave.py --increment <module>/<NNN-slug> [--json] [--root <repo>]
  python3 .cursor/scripts/next-wave.py --self-test

Коды возврата: 0 — волна для запуска или эпик завершён; 3 — нет волны (blocked / нужно решение /
гейт не выполнен); 2 — ошибка использования/конфигурации.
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

TRIAD = ("planner", "generator", "auditor")
TERMINAL_STATUSES = frozenset({"done", "archived", "failed"})


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_validator(root: Path):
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
class DomainProgress:
    domain: str
    verdict: str | None = None          # approved | rejected | blocked | None (свежий вердикт)
    next_role: str | None = None
    action: str | None = None           # run | continue | remediate | re-audit
    reason: str = ""
    approved: bool = False
    blocked: bool = False


def role_events(events: list[Event], role: str) -> list[Event]:
    return [e for e in events if e.role == role and e.kind in ("stage_enter", "stage_done")]


def domain_progress(domain: str, events: list[Event], vpa) -> DomainProgress:
    """Автомат по событиям одного домена (planner → generator → auditor, с ремедиацией)."""
    p, g, a = (f"{domain}-{r}" for r in TRIAD)
    p_ev, g_ev, a_ev = (role_events(events, r) for r in (p, g, a))
    aud_done = [
        e for e in a_ev
        if e.kind == "stage_done" and vpa.VERDICT.search(e.tail)
    ]
    prog = DomainProgress(domain)
    last_aud = aud_done[-1] if aud_done else None
    after = last_aud.idx if last_aud else -1

    def done(evs: list[Event]) -> bool:
        return any(e.kind == "stage_done" and e.idx > after for e in evs)

    def entered(evs: list[Event]) -> bool:
        return any(e.idx > after for e in evs)

    if last_aud:
        prog.verdict = vpa.normalize_verdict(vpa.VERDICT.search(last_aud.tail).group(1))
        fresh_work = entered(p_ev) or entered(g_ev)
        if prog.verdict == "approved" and not fresh_work:
            prog.approved = True
            return prog
        if prog.verdict == "blocked" and not fresh_work:
            prog.blocked = True
            prog.reason = f"{a} verdict=blocked — снять блокер, затем перезапустить роль"
            return prog
        if prog.verdict == "rejected" and not fresh_work:
            to_planner = any(
                e.kind == "handoff_rejected" and e.idx > last_aud.idx and e.role.endswith(f"->{p}")
                for e in events
            )
            prog.next_role = p if to_planner else g
            prog.action = "remediate"
            prog.reason = f"{a} verdict=rejected — доработка"
            return prog
        if prog.verdict == "approved" and fresh_work:
            prog.reason = "после approved были новые события planner/generator — нужен повторный аудит"

    # нет актуального вердикта: смотрим, докуда дошли после последнего аудита
    if done(g_ev) or entered(a_ev):
        prog.next_role = a
        prog.action = "continue" if entered(a_ev) else ("re-audit" if last_aud else "run")
    elif entered(g_ev) or done(p_ev):
        prog.next_role = g
        prog.action = "continue" if entered(g_ev) else "run"
    elif entered(p_ev):
        prog.next_role = p
        prog.action = "continue"
    else:
        prog.next_role = p
        prog.action = "run"
    return prog


def effective_lane_map(config: dict, lane: str, scope_overrides: dict[str, str], vpa) -> dict[str, str]:
    lanes = config.get("lanes") or {}
    lane_map = dict(lanes.get(lane) or lanes.get(config.get("default_lane", "standard")) or {})
    for dom, req in scope_overrides.items():
        if dom in vpa.SCOPE_FLAG_KEYS:
            continue
        if req in ("required", "optional", "scope", "skipped"):
            lane_map[dom] = req
    return lane_map


def ordered_groups(config: dict, lane: str) -> list[tuple[int, list[str]]]:
    over = (config.get("order_overrides") or {}).get(lane)
    items = over if over else config.get("domains") or []
    groups: dict[int, list[str]] = {}
    for d in items:
        groups.setdefault(int(d["order"]), []).append(d["id"])
    return sorted(groups.items())


def frontend_in_play(lane_map: dict[str, str], progress: dict[str, DomainProgress]) -> bool:
    req = lane_map.get("frontend")
    if req == "skipped":
        return False
    if req == "required":
        return True
    return progress.get("frontend") is not None and progress["frontend"].verdict is not None


def pending_optional_roles(
    config: dict, lane: str, lane_map: dict[str, str], progress: dict[str, DomainProgress],
    events: list[Event], inc_dir: Path, target_role: str,
) -> list[dict]:
    """Опциональные роли с required_lanes, которые обязаны отработать до `target_role`."""
    out: list[dict] = []
    for role in config.get("orchestrator_optional_roles") or []:
        lanes = role.get("required_lanes")
        if not lanes or lane not in lanes:
            continue
        before = role.get("before_domain")
        if not before or f"{before}-auditor" != target_role:
            continue
        if role.get("when") == "ui_scope" and not frontend_in_play(lane_map, progress):
            continue
        after = role.get("after_domain")
        if after and not (progress.get(after) and progress[after].approved):
            continue
        rid = role["id"]
        if any(e.kind == "stage_done" and e.role == rid for e in events):
            continue
        artifact = role.get("artifact", "")
        waiver = config.get("waiver_event", "artifact_gate_waived")
        if any(e.kind == waiver and e.role == artifact for e in events):
            continue
        out.append({"role": rid, "skill": role.get("skill"), "artifact": artifact})
    return out


def early_planner_steps(
    config: dict, lane: str, lane_map: dict[str, str], progress: dict[str, DomainProgress], current_order: int,
) -> list[dict]:
    """Ранние planner-ы (`planner_after` в domains[]): например acceptance-planner сразу после
    requirements-auditor approved замораживает чек-лист приёмки, хотя generator/auditor домена
    идут позже по order. Только для доменов, которые `required` на текущем lane (с учётом overrides)."""
    over = (config.get("order_overrides") or {}).get(lane)
    items = over if over else config.get("domains") or []
    out: list[dict] = []
    for d in items:
        dom, after = d.get("id"), d.get("planner_after")
        if not after or lane_map.get(dom) != "required" or int(d["order"]) <= current_order:
            continue
        pa, pr = progress.get(after), progress.get(dom)
        if not (pa and pa.approved) or pr is None or pr.verdict is not None:
            continue
        if pr.next_role != f"{dom}-planner":
            continue
        out.append({
            "domain": dom, "role": pr.next_role, "action": pr.action, "early": True,
            "reason": f"ранний planner: после {after}-auditor approved (planner_after) — параллельно с текущей волной",
            "agent_file": f".cursor/agents/{pr.next_role}.md",
        })
    return out


@dataclass
class Plan:
    increment: str
    lane: str
    state_status: str
    recorded_stage: str | None
    status: str = "wave"                 # wave | done_ready | blocked | needs_decision | gate_unmet | not_started
    order: int | None = None
    steps: list[dict] = field(default_factory=list)
    blocked_domains: list[dict] = field(default_factory=list)
    decisions_needed: list[dict] = field(default_factory=list)
    unmet_gates: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    approved_domains: list[str] = field(default_factory=list)
    skipped_domains: list[str] = field(default_factory=list)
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


def compute_plan(root: Path, increment: str, now: datetime | None = None) -> Plan:
    vpa = load_validator(root)
    config = vpa.load_config(root)
    inc_dir = increment_dir(root, increment)
    state_path = inc_dir / "pipeline/state.yaml"
    events_path = inc_dir / "pipeline/events.log"
    if not state_path.is_file():
        raise FileNotFoundError(f"нет {state_path.relative_to(root)} — инкремент не инициализирован (intake)")
    state_text = state_path.read_text(encoding="utf-8")
    state = vpa.parse_state(state_text)
    scope = vpa.parse_scope_overrides(state_text)
    status = vpa.normalize_status(state.get("status", "executing"))
    lane = state.get("lane") or config.get("default_lane", "standard")
    if lane not in (config.get("lanes") or {}):
        raise ValueError(f"lane `{lane}` отсутствует в config.yaml → lanes")
    events = parse_events(events_path.read_text(encoding="utf-8")) if events_path.is_file() else []
    plan = Plan(increment=increment, lane=lane, state_status=status, recorded_stage=state.get("current_stage"))
    now = now or datetime.now(timezone.utc)
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")

    if status in TERMINAL_STATUSES:
        plan.status = "done_ready" if status == "done" else "blocked"
        plan.message = f"state.status={status} — волн нет"
        return plan
    if status == "blocked":
        plan.warnings.append(
            f"state.status=blocked ({state_text and _blocking_reason(state_text)}); волна ниже посчитана справочно"
        )

    lane_map = effective_lane_map(config, lane, scope, vpa)
    groups = ordered_groups(config, lane)
    all_domains = [d for _, ds in groups for d in ds]
    progress = {d: domain_progress(d, events, vpa) for d in all_domains}

    def req(d: str) -> str:
        return lane_map.get(d, "scope")

    for d in all_domains:
        if req(d) == "skipped":
            plan.skipped_domains.append(d)

    # домены, которые в игре: required, либо scope/optional с уже начатой работой или override=required
    def active(d: str) -> bool:
        r = req(d)
        if r == "required":
            return True
        if r == "skipped":
            return False
        return progress[d].verdict is not None or progress[d].action in ("continue", "remediate", "re-audit") \
            or (progress[d].next_role not in (None, f"{d}-planner")) or progress[d].approved

    for order, doms in groups:
        act = [d for d in doms if active(d)]
        undecided = [d for d in doms if req(d) in ("scope", "optional") and not active(d)]
        if undecided and not any(not progress[d].approved for d in act):
            for d in undecided:
                plan.decisions_needed.append({
                    "domain": d,
                    "matrix": req(d),
                    "how": f"задать scope_overrides.{d}: required|skipped в state.yaml и записать причину в events.log",
                })
            plan.status = "needs_decision"
            plan.order = order
            plan.message = f"order {order}: нужно решение по scope: {', '.join(undecided)}"
            return plan
        pending = [d for d in act if not progress[d].approved]
        plan.approved_domains.extend(d for d in act if progress[d].approved)
        if not pending:
            continue

        # волна для order
        plan.order = order
        for d in undecided:
            plan.warnings.append(
                f"{d}: `{req(d)}` в матрице lane и не активирован — задайте scope_overrides.{d} (required|skipped)"
            )
        for d in pending:
            pr = progress[d]
            if pr.blocked:
                plan.blocked_domains.append({"domain": d, "reason": pr.reason})
                continue
            plan.steps.append({
                "domain": d, "role": pr.next_role, "action": pr.action, "reason": pr.reason,
                "agent_file": f".cursor/agents/{pr.next_role}.md",
            })
        # hard gates перед входом в домен (первая роль домена в этой волне — planner, action=run)
        approved_roles = {f"{d}-auditor" for d, pr in progress.items() if pr.approved}
        entering = {s["domain"] for s in plan.steps if s["action"] == "run" and s["role"] == f"{s['domain']}-planner"}
        for gate in vpa.hard_gates_for_lane(config, lane):
            if not vpa.hard_gate_applies(gate, lane_map):
                continue
            gdom, need = gate.get("before"), gate.get("requires")
            if gdom in entering and need and gate.get("verdict", "approved") == "approved" \
                    and need not in approved_roles:
                plan.unmet_gates.append(f"{need} → verdict=approved перед `{gdom}`")
        if plan.unmet_gates:
            plan.steps = []
        # артефактные гейты (visual-verdict) перед qa-auditor
        for s in list(plan.steps):
            opts = pending_optional_roles(config, lane, lane_map, progress, events, inc_dir, s["role"])
            if opts:
                opt = opts[0]
                plan.steps.remove(s)
                plan.steps.append({
                    "domain": s["domain"], "role": opt["role"], "action": "run",
                    "reason": f"обязателен до {s['role']} (hard_gates artifact {opt['artifact']})",
                    "agent_file": f".cursor/agents/{opt['role']}.md", "skill": opt["skill"],
                })
        if not plan.unmet_gates and plan.steps:
            plan.steps.extend(early_planner_steps(config, lane, lane_map, progress, order))
        if plan.unmet_gates:
            plan.status = "gate_unmet"
            plan.message = "hard_gates не выполнены — волну не запускать"
        elif not plan.steps:
            plan.status = "blocked"
            plan.message = "все домены волны заблокированы вердиктом blocked"
        else:
            plan.status = "wave"
        if plan.status == "wave":
            merge_steps(config, lane, plan)
            plan.message = f"order {order}: {len(plan.steps)} шаг(ов)" + (
                " (параллельно)" if len(plan.steps) > 1 else "")
            for s in plan.steps:
                if s["action"] in ("run", "remediate", "re-audit"):
                    plan.suggested_events.append(f"{stamp} | stage_enter | {s['role']} | lane={lane}")
                    if s.get("merged_with"):
                        plan.suggested_events.append(f"{stamp} | stage_enter | {s['merged_with']} | lane={lane} mode=planner+generator")
        if plan.blocked_domains and plan.status == "wave":
            plan.warnings.append("часть доменов волны заблокирована — см. blocked_domains")
        _drift(plan)
        return plan

    # все группы пройдены
    done_gate = next((g["done_requires"] for g in (config.get("hard_gates") or []) if "done_requires" in g), None)
    plan.status = "done_ready"
    missing: list[str] = []
    if done_gate:
        role = done_gate.get("role")
        if role and role not in {f"{d}-auditor" for d, pr in progress.items() if pr.approved}:
            missing.append(f"{role} verdict=approved")
    if not (inc_dir / "verdicts.yaml").is_file():
        missing.append("verdicts.yaml (validate-verdicts.py --release-ready)")
    if missing:
        plan.status = "blocked"
        plan.message = "все стадии approved, но для done не хватает: " + ", ".join(missing)
    else:
        plan.message = "все стадии approved: можно выставить state.status=done"
        plan.suggested_events.append(f"{stamp} | stage_done | pipeline-orchestrator | status=done")
    return plan


def _blocking_reason(state_text: str) -> str:
    m = re.search(r"^blocking_reason:\s*(.+)$", state_text, re.M)
    return m.group(1).strip() if m else "—"


def _drift(plan: Plan) -> None:
    roles = [s["role"] for s in plan.steps]
    if plan.recorded_stage and roles and plan.recorded_stage not in roles:
        plan.warnings.append(
            f"дрейф: state.current_stage=`{plan.recorded_stage}`, а по events.log следующая(ие) роль(и): {', '.join(roles)}"
        )


def merge_steps(config: dict, lane: str, plan: Plan) -> None:
    """fast-лейн: planner+generator одного домена — один проход (lane_modes.<lane>.merge_planner_generator).
    Auditor не склеивается никогда: независимая проверка кода остаётся отдельным запуском."""
    mode = ((config.get("lane_modes") or {}).get(lane) or {})
    if not mode.get("merge_planner_generator"):
        return
    for s in plan.steps:
        if s.get("action") == "run" and s["role"].endswith("-planner"):
            s["merged_with"] = f"{s['domain']}-generator"
            s["mode"] = "planner+generator"
            note = "fast-лейн: planner+generator одним проходом (tier coding); auditor — отдельно"
            s["reason"] = f"{s['reason']}; {note}" if s.get("reason") else note


def render(plan: Plan) -> str:
    lines = [f"# next-wave: increment={plan.increment} lane={plan.lane} status={plan.state_status}",
             f"result: {plan.status} — {plan.message}"]
    if plan.steps:
        lines.append(f"wave (order {plan.order}), запускать {'параллельно' if len(plan.steps) > 1 else 'одну роль'}:")
        for s in plan.steps:
            role = f"{s['role']} + {s['merged_with']}" if s.get("merged_with") else s["role"]
            lines.append(f"  - {role}  [{s['action']}]  {s['agent_file']}" + (f"  — {s['reason']}" if s.get('reason') else ""))
    for d in plan.blocked_domains:
        lines.append(f"blocked: {d['domain']} — {d['reason']}")
    for d in plan.decisions_needed:
        lines.append(f"decision: {d['domain']} ({d['matrix']}) — {d['how']}")
    for g in plan.unmet_gates:
        lines.append(f"unmet gate: {g}")
    for w in plan.warnings:
        lines.append(f"warning: {w}")
    if plan.approved_domains:
        lines.append("approved: " + ", ".join(plan.approved_domains))
    if plan.skipped_domains:
        lines.append("skipped: " + ", ".join(plan.skipped_domains))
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
