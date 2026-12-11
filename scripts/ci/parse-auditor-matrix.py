#!/usr/bin/env python3
"""Build markdown for PR comment «Матрица аудиторов» from pipeline events.log.

Uses the last chronological ``stage_done | <role-auditor> |`` line per role
and extracts ``verdict=...`` when present.

Usage::

    python3 scripts/ci/parse-auditor-matrix.py <events.log>
    python3 scripts/ci/parse-auditor-matrix.py --missing-slug

The ``<events.log>`` path must live under ``$WORKSPACE_ROOT/docs`` (defaults
to the current working directory's ``docs`` subdirectory). Symlinks are
rejected to prevent a malicious PR from leaking arbitrary file contents
into the PR comment.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
import os

# Cap events.log size to read (1 MiB) — guards against accidentally huge logs
# consuming memory; also bounds parse effort.
MAX_EVENTS_LOG_BYTES = 1 << 20

# Domain column -> exact role name in events.log (stage_done second field)
ROWS: list[tuple[str, str]] = [
    ("intake", "intake-auditor"),
    ("requirements", "requirements-auditor"),
    ("architecture", "architecture-auditor"),
    ("design", "design-auditor"),
    ("contracts", "contracts-auditor"),
    ("backend", "backend-auditor"),
    ("frontend", "frontend-auditor"),
    ("qa", "qa-auditor"),
    ("runtime", "runtime-auditor"),
    ("acceptance", "acceptance-auditor"),
    ("release", "release-auditor"),
]

STAGE_DONE = re.compile(
    r"^\S+\s+\|\s*stage_done\s*\|\s*([^|]+?)\s*\|\s*(.*)$",
)
VERDICT = re.compile(r"verdict=(\S+)")
VALID_VERDICTS = frozenset({"approved", "rejected", "blocked"})
VERDICT_ALIASES = {
    "pass": "approved",
    "approve": "approved",
    "fail": "rejected",
    "reject": "rejected",
}


def normalize_verdict(raw: str) -> str:
    v = raw.strip().lower()
    return VERDICT_ALIASES.get(v, v)


def parse_events(text: str) -> dict[str, tuple[str, str]]:
    """Map role -> (verdict or '', evidence_tail). Last line wins."""
    last: dict[str, tuple[str, str]] = {}
    for raw in text.splitlines():
        line = raw.strip()
        m = STAGE_DONE.match(line)
        if not m:
            continue
        role = m.group(1).strip()
        tail = m.group(2).strip()
        vm = VERDICT.search(tail)
        verdict = normalize_verdict(vm.group(1)) if vm else ""
        last[role] = (verdict, tail)
    return last


def esc_cell(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ")


def display_path(path: Path) -> str:
    """Prefer repo-relative path starting at docs/ for stable PR comments."""
    parts = path.as_posix().split("/")
    if "docs" in parts:
        i = parts.index("docs")
        return "/".join(parts[i:])
    return path.as_posix()


def missing_slug_markdown() -> str:
    return """## Матрица аудиторов (triad)

_Не удалось определить имя фичи: ветка не в формате `feature/<slug>` и в диффе PR нет путей `docs/epic/<epic>/…`._

Сделайте одно из: переименуйте ветку в `feature/<имя-фичи>`, либо добавьте/измените файл под `docs/epic/<epic>/pipeline/events.log`.
"""


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: parse-auditor-matrix.py <events.log path>|--missing-slug", file=sys.stderr)
        return 2

    if sys.argv[1] == "--missing-slug":
        print(missing_slug_markdown())
        return 0

    raw_path = Path(sys.argv[1])

    # R13: Reject symlinks outright. A PR can carry a symlink whose target is
    # /etc/passwd or another sensitive file; reading its content into the
    # PR comment would leak it. is_symlink() resolves the lstat type.
    if raw_path.is_symlink():
        print(
            f"Refusing to follow symlink as events.log: '{raw_path}'",
            file=sys.stderr,
        )
        return 2

    # R13: Require the resolved path to stay within WORKSPACE_ROOT (defaults
    # to the current working directory). Defense-in-depth: a caller that
    # passes an absolute path outside the repo gets rejected.
    workspace_root = Path(os.environ.get("WORKSPACE_ROOT", os.getcwd())).resolve()
    resolved = raw_path.resolve()
    try:
        resolved.relative_to(workspace_root.joinpath("docs"))
    except ValueError:
        print(
            f"Refusing to read events.log outside {workspace_root}/docs: '{raw_path}'",
            file=sys.stderr,
        )
        return 2

    if not resolved.is_file():
        print(empty_matrix_missing_file(raw_path))
        return 0

    # R13: size cap.
    size = resolved.stat().st_size
    if size > MAX_EVENTS_LOG_BYTES:
        print(
            f"events.log too large ({size} bytes > {MAX_EVENTS_LOG_BYTES}); refusing to read.",
            file=sys.stderr,
        )
        return 2

    by_role = parse_events(resolved.read_text(encoding="utf-8", errors="replace"))
    rel = display_path(resolved)
    print(f"## Матрица аудиторов (triad)")
    print()
    print(f"_Автоматически из `{rel}` (последняя строка `stage_done` на роль)._")
    print()
    print("| Домен | Роль | Вердикт | Доказательство |")
    print("| --- | --- | --- | --- |")

    for domain, role in ROWS:
        verdict, tail = by_role.get(role, ("", ""))
        if verdict and verdict not in VALID_VERDICTS:
            v = f"**{verdict}** _(invalid — use approved/rejected/blocked)_"
        elif verdict:
            v = f"**{verdict}**"
        elif tail:
            v = "_нет verdict_"
        else:
            v = "**n/a**"
        ev = tail if tail else "—"
        if len(ev) > 200:
            ev = ev[:197] + "…"
        print(
            f"| {domain} | `{role}` | {esc_cell(v)} | {esc_cell(ev)} |",
        )

    return 0


def empty_matrix_missing_file(path: Path) -> str:
    rel = display_path(path) if path.parts else str(path)
    return f"""## Матрица аудиторов (triad)

_Файл `{rel}` не найден в репозитории на этом ref — матрицу заполнить нельзя._

Убедитесь, что ветка называется `feature/<имя-фичи>` и существует `docs/epic/<epic>/pipeline/events.log`.
"""


if __name__ == "__main__":
    raise SystemExit(main())
