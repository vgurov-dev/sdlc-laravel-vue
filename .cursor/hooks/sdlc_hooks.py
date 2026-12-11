#!/usr/bin/env python3
"""SDLC hooks для Cursor (локально и в cloud agents). Только stdlib, python3 >= 3.8.

Подключение: .cursor/hooks.json -> `python3 .cursor/hooks/sdlc_hooks.py <событие>`.
Настройки: .cursor/hooks/config.json (agents не могут править `.cursor/**/*.json` в песочнице).
Документация: docs/kit/hooks-and-guards.md.

Контракт Cursor (https://cursor.com/docs/hooks): hook читает JSON со stdin, пишет JSON в stdout, exit 0.
  beforeSubmitPrompt -> {"continue": bool, "user_message"?}          (контекст НЕ внедряет)
  subagentStart      -> {"permission": allow|deny, "user_message"?}  (контекст НЕ внедряет)
  subagentStop       -> {"followup_message"?}                        (только status=completed)
  preToolUse         -> {"permission", "user_message"?, "agent_message"?, "updated_input"?}
  postToolUse        -> {"additional_context"?}                      <- единственный способ вставить текст в контекст
  preCompact         -> {"user_message"?}                            (наблюдение, блокировать нельзя)
  beforeShellExecution / beforeReadFile -> {"permission": allow|deny|ask, ...}
  stop               -> {"followup_message"?}                        (авто-подача нового сообщения)
Поэтому «якорь роли» вставляется через postToolUse.additional_context (первый tool call хода, после
preCompact, затем каждые N вызовов), а «блокировка» stop/subagentStop — через followup_message.
"""

from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

HOOK_DIR = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("CURSOR_PROJECT_DIR") or HOOK_DIR.parents[1]).resolve()

DEFAULTS: dict[str, Any] = {
    "enabled": True,
    "orchestrator": {
        "prompt_regex": r"(?i)(pipeline-orchestrator|orchestrator|оркестратор)",
        "direct_marker": "[sdlc:direct]",
        "write_guard": "warn",
        "remind_every_tool_calls": 25,
        "allowed_write_globs": ["docs/modules/*/increments/*/pipeline/*"],
        "guarded_globs": ["src/*", "app/*", "tests/*", "*.php", "*.vue"],
    },
    "stop": {"mode": "followup", "max_followups": 2},
    "subagent": {"audit_check": "followup", "max_followups": 2},
    "shell": {
        "protected_branches": ["main", "master", "dev", "develop", "production", "prod", "release/*"],
        "safe_rm_roots": ["/tmp", "/var/tmp"], "deny_gh": ["pr merge", "repo delete", "secret set", "auth token"],
        "deny_gh_api_methods": ["DELETE"], "secret_globs": [".env", ".env.*", "*.pem", "*.key", "id_rsa*", "id_ed25519*"],
        "secret_dir_globs": ["*/.ssh/*", "*/.aws/*", "*/secrets/*"],
        "secret_allow_globs": [".env.example", ".env.sample", ".env.dist", ".env.testing", "*.pub"],
        "prod_host_patterns": ["(?i)(^|[@/._:=-])(prod|production|prd)([._:/=-]|$)"], "prod_hosts": [],
        "remote_tools": ["ssh", "scp", "sftp", "rsync", "ansible-playbook", "kubectl", "psql", "mysql", "curl", "wget", "docker"],
        "extra_deny_regex": [],
    },
    "read": {"block_secret_files": True},
    "anchors": {"orchestrator": "[SDLC anchor] You are the orchestrator.", "subagent": "[SDLC anchor] You are a subagent.",
                "violation": "[SDLC guard] orchestrator wrote {path}"},
}

EDIT_PATH_KEYS = ("path", "file_path", "target_file", "filePath", "notebook_path")
# Increment id = `<module>/<NNN-slug>` → docs/modules/<module>/increments/<NNN-slug>/
INC_PATH_RE = re.compile(r"docs/modules/([A-Za-z0-9][A-Za-z0-9._-]*)/increments/([A-Za-z0-9][A-Za-z0-9._-]*)/")
INC_TEXT_RE = re.compile(r"(?i)\bincrement\b[\s:=`'\"]+([a-z0-9][a-z0-9._-]*/[a-z0-9][a-z0-9._-]*)")
READERS = {
    "cat", "less", "more", "head", "tail", "grep", "egrep", "fgrep", "rg", "ag", "sed", "awk", "gawk", "cut",
    "sort", "uniq", "tr", "xxd", "od", "hexdump", "strings", "base64", "bat", "nl", "tac",
    "curl", "wget", "openssl", "tee", "source", ".", "jq", "yq", "diff", "cmp", "zip", "tar", "gzip",
    "nano", "vi", "vim", "view", "type", "dd", "paste", "fold", "rev", "split", "file", "stat",
}
COPY_LIKE = {"cp", "mv", "install", "ln", "rsync", "scp"}
GIT_READ_SUB = {"show", "diff", "log", "cat-file", "grep", "blame", "archive", "add", "restore", "checkout"}
WRAPPERS = {"sudo", "nohup", "time", "command", "exec", "nice", "stdbuf", "ionice", "setsid", "builtin"}
SAFE_VARS = ("PWD", "CURSOR_PROJECT_DIR", "TMPDIR", "WORKSPACE_ROOT", "GITHUB_WORKSPACE")


# --------------------------------------------------------------------------- config / state
def deep_merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_config() -> dict:
    cfg = DEFAULTS
    try:
        cfg = deep_merge(DEFAULTS, json.loads((HOOK_DIR / "config.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        pass
    return cfg


def state_dir() -> Path:
    d = HOOK_DIR / "state"
    try:
        d.mkdir(parents=True, exist_ok=True)
        probe = d / ".w"
        probe.write_text("1")
        return d
    except OSError:
        d = Path(tempfile.gettempdir()) / ("sdlc-hooks-" + hashlib.sha1(str(ROOT).encode()).hexdigest()[:10])
        d.mkdir(parents=True, exist_ok=True)
        return d


def _sid(conv: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", conv or "unknown")[:80]


def log(event: str, decision: str, detail: str = "") -> None:
    try:
        f = state_dir() / "hooks.log"
        if f.exists() and f.stat().st_size > 256_000:
            f.write_text(f.read_text(encoding="utf-8")[-100_000:], encoding="utf-8")
        with f.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "event": event,
                                 "decision": decision, "detail": detail[:300]}, ensure_ascii=False) + "\n")
    except OSError:
        pass


class Session:
    """Состояние беседы: режим, счётчики хода, активные subagent'ы."""

    FIELDS: dict[str, Any] = {
        "conversation_id": "", "orchestrator": False, "direct_turn": False, "turn_start": 0.0,
        "generation_id": "", "tool_calls": 0, "last_anchor_call": 0, "anchor_pending": False,
        "active_subagents": [], "dispatched": [], "edited": [], "increments": [], "violations": [],
        "pending_violation": "", "followups": 0,
    }

    def __init__(self, data: dict | None = None) -> None:
        self.d = dict(self.FIELDS)
        self.d.update(data or {})

    def __getattr__(self, k: str) -> Any:
        if k in Session.FIELDS:
            return self.d[k]
        raise AttributeError(k)

    def set(self, **kw: Any) -> None:
        self.d.update(kw)

    @staticmethod
    def path(conv: str) -> Path:
        return state_dir() / f"{_sid(conv)}.json"

    @classmethod
    def load(cls, conv: str) -> "Session | None":
        try:
            return cls(json.loads(cls.path(conv).read_text(encoding="utf-8")))
        except (OSError, ValueError):
            return None

    @classmethod
    def main_for(cls, conv: str) -> "tuple[Session | None, bool]":
        """(сессия, это_контекст_subagent). Неизвестный conversation_id → указатель на последнюю основную беседу."""
        s = cls.load(conv)
        if s:
            return s, False
        try:
            main = (state_dir() / "current").read_text(encoding="utf-8").strip()
        except OSError:
            return None, False
        s = cls.load(main)
        return s, s is not None

    def save(self) -> None:
        try:
            Session.path(self.conversation_id).write_text(json.dumps(self.d, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass


def cleanup_state() -> None:
    try:
        for f in state_dir().glob("*.json"):
            if time.time() - f.stat().st_mtime > 3 * 86400:
                f.unlink()
    except OSError:
        pass


def rel(path: str) -> str:
    p = Path(path)
    try:
        return str(p.resolve().relative_to(ROOT)) if p.is_absolute() else str(p)
    except (ValueError, OSError):
        return str(p)


def increments_in(text: str) -> list[str]:
    found = [f"{m}/{i}" for m, i in INC_PATH_RE.findall(text or "")] + INC_TEXT_RE.findall(text or "")
    return [e.rstrip(".") for e in dict.fromkeys(found)]


def inc_dir(inc: str) -> Path:
    module, _, slug = inc.partition("/")
    return ROOT / "docs/modules" / module / "increments" / slug


def glob_any(path: str, globs: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, g) for g in globs)


# --------------------------------------------------------------------------- handlers: session / anchors
def h_before_submit(p: dict, cfg: dict) -> dict:
    cleanup_state()
    conv = p.get("conversation_id", "")
    prompt = p.get("prompt", "") or ""
    oc = cfg["orchestrator"]
    s = Session.load(conv) or Session({"conversation_id": conv})
    direct = oc["direct_marker"] in prompt
    attachments = " ".join(str(a.get("file_path", "")) for a in p.get("attachments") or [] if isinstance(a, dict))
    triggered = bool(re.search(oc["prompt_regex"], prompt)) or "pipeline-orchestrator" in attachments
    s.set(
        conversation_id=conv, generation_id=p.get("generation_id", ""), turn_start=time.time(),
        direct_turn=direct, tool_calls=0, last_anchor_call=0, active_subagents=[], dispatched=[],
        edited=[], increments=increments_in(prompt), violations=[], pending_violation="", followups=0,
    )
    if triggered and not direct:
        s.set(orchestrator=True)
    s.set(anchor_pending=bool(s.orchestrator and not direct))
    s.save()
    try:
        (state_dir() / "current").write_text(conv, encoding="utf-8")
    except OSError:
        pass
    return {"continue": True}


def anchor_text(cfg: dict, subagent: bool) -> str:
    return cfg["anchors"]["subagent" if subagent else "orchestrator"]


def h_post_tool(p: dict, cfg: dict) -> dict:
    s, from_sub = Session.main_for(p.get("conversation_id", ""))
    if not s or not s.orchestrator or s.direct_turn:
        return {}
    sub = from_sub or bool(s.active_subagents)
    calls = s.tool_calls + 1
    parts: list[str] = []
    every = int(cfg["orchestrator"].get("remind_every_tool_calls", 25) or 0)
    if s.anchor_pending or (every and calls - s.last_anchor_call >= every):
        parts.append(anchor_text(cfg, sub))
        s.set(last_anchor_call=calls, anchor_pending=False)
    if s.pending_violation and not sub:
        parts.append(cfg["anchors"]["violation"].format(path=s.pending_violation))
        s.set(pending_violation="")
    s.set(tool_calls=calls)
    s.save()
    return {"additional_context": "\n".join(parts)} if parts else {}


def h_pre_compact(p: dict, cfg: dict) -> dict:
    s, _ = Session.main_for(p.get("conversation_id", ""))
    if s and s.orchestrator and not s.direct_turn:
        s.set(anchor_pending=True)
        s.save()
        log("preCompact", "reanchor", "")
        return {"user_message": "SDLC: контекст сжимается — якорь роли оркестратора будет введён заново после ближайшего вызова инструмента."}
    return {}


def h_subagent_start(p: dict, cfg: dict) -> dict:
    s, _ = Session.main_for(p.get("parent_conversation_id") or p.get("conversation_id", ""))
    if s:
        task = (p.get("task") or "")[:400]
        s.set(
            active_subagents=s.active_subagents + [p.get("subagent_id", "?")],
            dispatched=s.dispatched + [{"type": p.get("subagent_type", ""), "task": task}],
            increments=list(dict.fromkeys(s.increments + increments_in(task))),
        )
        s.save()
    return {"permission": "allow"}


AUDITOR_RE = re.compile(r"\b([a-z][a-z0-9]+)-auditor\b")


def run_verdicts_validator(verdicts: Path) -> list[str]:
    script = ROOT / "scripts/ci/validate-verdicts.py"
    if not script.is_file():
        return []
    try:
        r = subprocess.run([sys.executable, str(script), "--file", str(verdicts)],
                           capture_output=True, text=True, timeout=20, cwd=ROOT, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return []
    if r.returncode == 0:
        return []
    out = (r.stdout or "") + (r.stderr or "")
    return [ln.strip()[2:] for ln in out.splitlines() if ln.strip().startswith("- ")][:12]


def h_subagent_stop(p: dict, cfg: dict) -> dict:
    s, _ = Session.main_for(p.get("parent_conversation_id") or p.get("conversation_id", ""))
    if s:
        act = list(s.active_subagents)
        if act:
            act.pop()
        files = [rel(f) for f in p.get("modified_files") or []]
        s.set(active_subagents=act, increments=list(dict.fromkeys(s.increments + [e for f in files for e in increments_in(f)])),
              edited=list(dict.fromkeys(s.edited + files)))
        s.save()
    mode = cfg["subagent"].get("audit_check", "followup")
    if mode == "off" or p.get("status") != "completed":
        return {}
    m = AUDITOR_RE.search(p.get("task") or "")
    if not m:
        return {}
    stage = m.group(1)
    if stage in ("visual",):
        return {}
    files = [rel(f) for f in p.get("modified_files") or []]
    verdicts = [f for f in files if f.endswith("/verdicts.yaml") and INC_PATH_RE.search(f)]
    problems: list[str] = []
    if not verdicts:
        problems.append("verdicts.yaml не записан (ожидается docs/modules/<module>/increments/<NNN-slug>/verdicts.yaml, "
                        "см. docs/process/audit-gates.md)")
    else:
        problems = run_verdicts_validator(ROOT / verdicts[0])
    if not problems:
        return {}
    msg = (f"SDLC fail-closed: вердикт `{stage}-auditor` не принят — " + "; ".join(problems)
           + ". Доработай запись в verdicts.yaml (findings с where/what/fix, inputs, checklists) "
             "или верни verdict=blocked. Нет доказательств — нет approved.")
    log("subagentStop", mode, msg)
    if mode != "followup" or int(p.get("loop_count", 0)) >= int(cfg["subagent"].get("max_followups", 2)):
        return {}
    return {"followup_message": msg}


# --------------------------------------------------------------------------- handlers: files
def tool_paths(tool_input: Any) -> list[str]:
    if not isinstance(tool_input, dict):
        return []
    return [str(tool_input[k]) for k in EDIT_PATH_KEYS if tool_input.get(k)]


def h_pre_tool(p: dict, cfg: dict) -> dict:
    s, from_sub = Session.main_for(p.get("conversation_id", ""))
    oc = cfg["orchestrator"]
    guard = oc.get("write_guard", "warn")
    if not s or not s.orchestrator or s.direct_turn or from_sub or s.active_subagents or guard == "off":
        return {"permission": "allow"}
    for raw in tool_paths(p.get("tool_input")):
        path = rel(raw)
        if glob_any(path, oc["allowed_write_globs"]) or not glob_any(path, oc["guarded_globs"]):
            continue
        s.set(violations=s.violations + [path])
        log("preToolUse", f"orchestrator-write:{guard}", path)
        if guard == "deny":
            s.save()
            return {
                "permission": "deny",
                "user_message": f"SDLC: оркестратор не пишет `{path}` — делегируйте субагенту.",
                "agent_message": cfg["anchors"]["violation"].format(path=path)
                + " If the user explicitly asked you to edit it yourself, ask them to resend with [sdlc:direct].",
            }
        s.set(pending_violation=path)
        s.save()
    return {"permission": "allow"}


def h_after_edit(p: dict, cfg: dict) -> dict:
    s, _ = Session.main_for(p.get("conversation_id", ""))
    if s and p.get("file_path"):
        f = rel(p["file_path"])
        s.set(edited=list(dict.fromkeys(s.edited + [f])), increments=list(dict.fromkeys(s.increments + increments_in(f))))
        s.save()
    return {}


def secret_path(arg: str, sc: dict) -> bool:
    a = os.path.expanduser(arg.strip("'\"")).rstrip("/")
    if a.startswith("-") or not a:
        return False
    a = a.split(":", 1)[1] if re.match(r"^[A-Za-z0-9_./@^~-]+:[^/]", a) and "/" not in a.split(":", 1)[0] else a
    base = os.path.basename(a)
    if any(fnmatch.fnmatch(base, g) for g in sc["secret_allow_globs"]):
        return False
    norm = a if a.startswith("/") else "/" + a
    if any(fnmatch.fnmatch(norm, g) or fnmatch.fnmatch(a, g) for g in sc["secret_dir_globs"]):
        return True
    return any(fnmatch.fnmatch(base, g) for g in sc["secret_globs"])


def h_before_read(p: dict, cfg: dict) -> dict:
    if not cfg["read"].get("block_secret_files", True):
        return {"permission": "allow"}
    path = p.get("file_path", "")
    if path and secret_path(path, cfg["shell"]):
        log("beforeReadFile", "deny", rel(path))
        return {"permission": "deny", "user_message": f"SDLC: чтение секретного файла `{rel(path)}` запрещено агентам (dev-only). "
                "Используйте .env.example."}
    return {"permission": "allow"}


# --------------------------------------------------------------------------- shell guard
def tokenize(cmd: str) -> list[list[str]]:
    """Делит команду на простые команды (по ; && || | & переводам строк)."""
    try:
        lex = shlex.shlex(cmd, posix=True, punctuation_chars=True)
        lex.whitespace_split = True
        toks = list(lex)
    except ValueError:
        toks = cmd.split()
    out: list[list[str]] = [[]]
    for t in toks:
        if t and all(c in ";&|()" for c in t):
            out.append([])
        else:
            out[-1].append(t)
    return [c for c in out if c]


def strip_wrappers(argv: list[str]) -> list[str]:
    i = 0
    while i < len(argv):
        a = argv[i]
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", a):
            i += 1
        elif a in WRAPPERS:
            i += 1
            while i < len(argv) and argv[i].startswith("-"):
                i += 1
        elif a == "env":
            i += 1
            while i < len(argv) and (argv[i].startswith("-") or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", argv[i])):
                i += 1
            if i >= len(argv):
                return ["env"]
        elif a == "timeout" and i + 1 < len(argv):
            i += 2
        else:
            break
    return argv[i:]


def current_branch(cwd: str) -> str:
    try:
        r = subprocess.run(["git", "symbolic-ref", "--short", "-q", "HEAD"], cwd=cwd, capture_output=True, text=True, timeout=5, check=False)
        return r.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def is_protected(branch: str, sc: dict) -> bool:
    b = re.sub(r"^refs/heads/", "", branch.lstrip("+"))
    return any(fnmatch.fnmatch(b, g) for g in sc["protected_branches"])


def check_rm(argv: list[str], cwd: str, sc: dict) -> str | None:
    flags = [a for a in argv[1:] if a.startswith("-")]
    recursive = any(a in ("--recursive",) or (not a.startswith("--") and re.search(r"[rR]", a)) for a in flags)
    if not recursive:
        return None
    safe_roots = [str(ROOT)] + list(sc["safe_rm_roots"]) + [tempfile.gettempdir()]
    for a in argv[1:]:
        if a.startswith("-"):
            continue
        if re.search(r"\$|`", a) and not re.match(r"^\$\{?(" + "|".join(SAFE_VARS) + r")\}?(/|$)", a):
            return f"rm -r с неразрешимой переменной в пути (`{a}`) — укажите явный путь внутри workspace"
        a2 = re.sub(r"^\$\{?(" + "|".join(SAFE_VARS) + r")\}?", lambda m: os.environ.get(m.group(1), str(ROOT)), a)
        target = os.path.normpath(os.path.join(cwd, os.path.expanduser(a2)))
        if target == str(ROOT):
            return "rm -r корня workspace"
        if os.path.basename(target) == ".git" and target.startswith(str(ROOT)):
            return "rm -r .git"
        if not any(target.startswith(r.rstrip("/") + "/") for r in safe_roots):
            return f"rm -r вне workspace: `{target}`"
    return None


def check_git(argv: list[str], cwd: str, sc: dict) -> str | None:
    args = argv[1:]
    sub = next((a for a in args if not a.startswith("-")), "")
    rest = args[args.index(sub) + 1:] if sub else []
    if sub == "push":
        force = any(a in ("-f", "--force", "--mirror", "--delete", "-d", "--all", "--prune") or a.startswith("--force-with-lease")
                    or (re.fullmatch(r"-[a-zA-Z]*f[a-zA-Z]*", a) is not None) for a in rest)
        refs = [a for a in rest if not a.startswith("-")][1:]  # [remote, refspec...]
        targets: list[str] = []
        for r in refs:
            if r.startswith("+"):
                force = True
            dst = r.lstrip("+").split(":")[-1]
            targets.append(dst if dst and dst != "HEAD" else current_branch(cwd))
        if not refs or not targets:
            targets = [current_branch(cwd)]
        if any(a in ("--mirror", "--all") for a in rest):
            return "git push --mirror/--all затрагивает защищённые ветки"
        for t in targets:
            if t and is_protected(t, sc):
                return f"git push{' --force' if force else ''} в защищённую ветку `{t}` — работайте через ветку и PR"
        if any(a == "--delete" or a == "-d" for a in rest) and force:
            return "git push --delete"
    if sub == "reset" and "--hard" in rest and any(is_protected(r.split("/")[-1], sc) and "/" in r for r in rest if not r.startswith("-")):
        return "git reset --hard на защищённую ветку"
    return None


def check_gh(argv: list[str], sc: dict) -> str | None:
    args = [a for a in argv[1:] if not a.startswith("-")]
    joined = " ".join(args[:2])
    for pat in sc["deny_gh"]:
        if joined.startswith(pat):
            return f"gh {pat} запрещено агентам (merge/удаление/секреты — только человек)"
    if args and args[0] == "api":
        m = re.search(r"(?:-X|--method)[ =]?([A-Za-z]+)", " ".join(argv))
        if m and m.group(1).upper() in sc["deny_gh_api_methods"]:
            return f"gh api -X {m.group(1).upper()} запрещено агентам"
    return None


def check_secrets(argv: list[str], sc: dict) -> str | None:
    name = os.path.basename(argv[0])
    if name == "printenv" and (len(argv) == 1 or any(re.search(r"(?i)secret|key|token|pass|pwd|cred", a) for a in argv[1:])):
        return "printenv раскрывает секреты окружения"
    if argv == ["env"] or argv[:2] in (["export", "-p"], ["declare", "-p"]) or argv == ["set"]:
        return "дамп переменных окружения может раскрыть секреты"
    for i, a in enumerate(argv):
        base = os.path.basename(a)
        if base in COPY_LIKE:
            srcs = [b for b in argv[i + 1:] if not b.startswith("-")][:-1]  # цель копирования (последний арг) не читается
            for b in srcs:
                if secret_path(b, sc):
                    return f"копирование секретного файла `{b}` запрещено агентам (dev-only)"
            continue
        if base in READERS or (base == "git" and i + 1 < len(argv) and any(x in GIT_READ_SUB for x in argv[i + 1:i + 3])):
            for b in argv[i + 1:]:
                cand = b.split(":", 1)[-1] if ":" in b and base == "git" else b
                if secret_path(cand, sc) or secret_path(b, sc):
                    return f"чтение/копирование секретного файла `{b}` запрещено агентам (dev-only)"
    return None


def check_prod(argv: list[str], raw: str, sc: dict) -> str | None:
    name = os.path.basename(argv[0])
    pats = [re.compile(x) for x in sc["prod_host_patterns"]]
    hosts = [h.lower() for h in sc["prod_hosts"]]
    if name in ("terraform", "tofu") and argv[1:2] == ["destroy"]:
        return f"{name} destroy запрещён агентам"
    if name in sc["remote_tools"]:
        scan = argv[1:]
        if name == "docker":
            scan = []
            for i, a in enumerate(argv):
                if a in ("-H", "--host", "--context", "-f", "--file") and i + 1 < len(argv):
                    scan.append(argv[i + 1])
                elif a.startswith(("--host=", "--context=", "--file=")):
                    scan.append(a.split("=", 1)[1])
        for a in scan:
            if any(h and h in a.lower() for h in hosts) or any(pt.search(a) for pt in pats):
                return f"`{name}` с prod-целью (`{a}`) — агенты работают только с dev"
    if re.search(r"(?i)(\bAPP_ENV=prod(uction)?\b|--env[= ]prod(uction)?\b)", raw) and re.search(r"artisan|php|composer", raw):
        return "команда с APP_ENV/--env=production — агенты работают только с dev"
    return None


def check_misc(raw: str, sc: dict) -> str | None:
    rules = [
        (r"(curl|wget)[^|;&]*\|\s*(sudo\s+)?(ba|z|da)?sh\b", "curl|wget | sh — выполнение непроверенного кода"),
        (r"\bmkfs(\.\w+)?\b|\bdd\b[^;|&]*\bof=/dev/", "операция над блочным устройством"),
        (r">\s*/dev/sd[a-z]", "запись в блочное устройство"),
        (r"chmod\s+-R\s+[0-7]*777\s+/(\s|$)", "chmod -R 777 /"),
        (r":\(\)\s*\{\s*:\|:&\s*\};:", "fork bomb"),
        (r"(file_get_contents|fopen|readFileSync|open)\s*\(\s*['\"][^'\"]*\.env['\"]", "чтение .env из кода"),
    ]
    for rx, why in rules:
        if re.search(rx, raw):
            return why
    for rx in sc.get("extra_deny_regex", []):
        if re.search(rx, raw):
            return f"запрещено правилом extra_deny_regex: {rx}"
    return None


def analyze_command(raw: str, cwd: str, sc: dict, depth: int = 0) -> str | None:
    why = check_misc(raw, sc)
    if why:
        return why
    for argv in tokenize(raw):
        argv = strip_wrappers(argv)
        if not argv:
            continue
        name = os.path.basename(argv[0])
        if name in ("bash", "sh", "zsh", "dash") and "-c" in argv and depth < 3:
            i = argv.index("-c")
            if i + 1 < len(argv):
                why = analyze_command(argv[i + 1], cwd, sc, depth + 1)
                if why:
                    return why
        if name == "eval" and depth < 3:
            why = analyze_command(" ".join(argv[1:]), cwd, sc, depth + 1)
            if why:
                return why
        if name == "xargs" and depth < 3:
            why = analyze_command(" ".join(argv[1:]), cwd, sc, depth + 1)
            if why:
                return why
        if name in ("shutdown", "reboot", "poweroff", "halt"):
            return "остановка/перезагрузка машины"
        if name in ("npm", "pnpm", "yarn") and "publish" in argv[1:3]:
            return "публикация пакетов запрещена агентам"
        checks = [
            check_rm(argv, cwd, sc) if name == "rm" else None,
            check_git(argv, cwd, sc) if name == "git" else None,
            check_gh(argv, sc) if name == "gh" else None,
            check_secrets(argv, sc),
            check_prod(argv, raw, sc),
        ]
        why = next((c for c in checks if c), None)
        if why:
            return why
    # редиректы `< .env`, `<<< $(cat .env)`
    for m in re.finditer(r"<\s*([^\s|;&<>]+)", raw):
        if secret_path(m.group(1), sc):
            return f"чтение секретного файла `{m.group(1)}` запрещено агентам"
    return None


def fallback_check(raw: str) -> str | None:
    for rx, why in [
        (r"\brm\s+-[a-zA-Z]*[rR]", "rm -r (guard упал, проверка по regex)"),
        (r"git\s+push[^\n]*(-f\b|--force|\+)", "force push (guard упал, проверка по regex)"),
        (r"(cat|less|head|tail|cp|scp)\s+[^\n]*\.env\b(?!\.(example|sample|dist|testing))", "чтение .env (guard упал, проверка по regex)"),
    ]:
        if re.search(rx, raw):
            return why
    return None


def h_before_shell(p: dict, cfg: dict) -> dict:
    raw = p.get("command", "") or ""
    cwd = p.get("cwd") or str(ROOT)
    try:
        why = analyze_command(raw, cwd, cfg["shell"])
    except Exception as exc:  # noqa: BLE001 — guard не должен ронять агента, но и не пропускает явное
        log("beforeShellExecution", "guard-error", repr(exc))
        why = fallback_check(raw)
    if why:
        log("beforeShellExecution", "deny", f"{why} :: {raw[:160]}")
        return {
            "permission": "deny",
            "user_message": f"SDLC guard: команда заблокирована — {why}.",
            "agent_message": f"Blocked by SDLC guard: {why}. Agents work in the dev environment only: stay inside the workspace, "
                             "never read secrets/.env, never touch prod hosts, never force-push or push to protected branches "
                             "(use a feature branch + PR). Choose a safe alternative; do not try to obfuscate the command.",
        }
    return {"permission": "allow"}


# --------------------------------------------------------------------------- stop
def mtime(path: Path) -> float:
    try:
        return path.stat().st_mtime
    except OSError:
        return 0.0


def h_stop(p: dict, cfg: dict) -> dict:
    s, _ = Session.main_for(p.get("conversation_id", ""))
    mode = cfg["stop"].get("mode", "followup")
    if not s or mode == "off" or not s.orchestrator or s.direct_turn or p.get("status") != "completed":
        return {}
    pipeline_edits = [f for f in s.edited if INC_PATH_RE.search(f) and "/pipeline/" not in f]
    if not s.dispatched and not pipeline_edits:
        return {}
    since = s.turn_start - 1.0
    incs = [e for e in s.increments if inc_dir(e).is_dir()]
    if not incs:
        incs = sorted({f"{m.group(1)}/{m.group(2)}" for f in (ROOT / "docs/modules").glob("*/increments/*/pipeline/state.yaml")
                       for m in [INC_PATH_RE.search(rel(str(f)))] if m and mtime(f) >= since})
    problems: list[str] = []
    if not incs:
        problems.append("в этом ходе запускались субагенты/правились артефакты инкремента, но инкремент не определён и ни один pipeline/state.yaml не обновлён")
    for e in incs:
        base = inc_dir(e) / "pipeline"
        if not (base / "state.yaml").is_file():
            continue
        miss = [n for n in ("state.yaml", "events.log") if mtime(base / n) < since]
        if miss:
            problems.append(f"инкремент `{e}`: не обновлено {', '.join(miss)}")
    if not problems:
        return {}
    msg = ("SDLC stop-check: " + "; ".join(problems) + ". Оркестратор обязан после волны обновить "
           "docs/modules/<module>/increments/<NNN-slug>/pipeline/state.yaml (current_stage, updated_at) и дописать events.log "
           "(`python3 .cursor/scripts/next-wave.py --increment <module>/<NNN-slug>` подскажет следующую роль и строки событий). Сделай это сейчас.")
    log("stop", mode, msg)
    if mode != "followup" or int(p.get("loop_count", 0)) >= int(cfg["stop"].get("max_followups", 2)):
        return {}
    return {"followup_message": msg}


HANDLERS = {
    "before-submit": h_before_submit, "subagent-start": h_subagent_start, "subagent-stop": h_subagent_stop,
    "pre-tool": h_pre_tool, "post-tool": h_post_tool, "after-edit": h_after_edit, "pre-compact": h_pre_compact,
    "before-shell": h_before_shell, "before-read": h_before_read, "stop": h_stop,
}
SAFE_DEFAULT = {
    "before-submit": {"continue": True}, "subagent-start": {"permission": "allow"}, "pre-tool": {"permission": "allow"},
    "before-shell": {"permission": "allow"}, "before-read": {"permission": "allow"},
}


def main(argv: list[str]) -> int:
    event = argv[1] if len(argv) > 1 else ""
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except ValueError:
        payload = {}
    cfg = load_config()
    out: dict = SAFE_DEFAULT.get(event, {})
    if cfg.get("enabled", True) and event in HANDLERS:
        try:
            out = HANDLERS[event](payload, cfg)
        except Exception as exc:  # noqa: BLE001
            log(event, "hook-error", repr(exc))
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
