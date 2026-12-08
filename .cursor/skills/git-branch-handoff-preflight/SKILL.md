---
name: git-branch-handoff-preflight
description: Git checks before backend/frontend generator handoff and auditor approval — commits on the feature branch and push to origin so downstream work uses remote state.
---

# Git branch handoff preflight

## When to use this skill

Activate for **`backend-generator`**, **`frontend-generator`** immediately **before** handoff to the domain auditor (or the next triad role), and for **`backend-auditor`**, **`frontend-auditor`** **before** issuing **`approved`**.

Goal: implementation is **committed** on the correct branch and **pushed** to **`origin`**, so the next agent (or another developer) does not rely on uncommitted local-only changes.

## Applicability formula

- **Must:** feature work exists as **at least one commit** on the active branch; remote **`origin/<branch>`** contains those commits (push completed).
- **Must not:** declare handoff **done** or **approved** with large uncommitted changes unless explicitly documented as intentional WIP with `blocking_reason` / `events.log` and user acceptance.
- **If conflict:** **fail closed** — `blocked` until commit + push or explicit waiver.

## Mandatory checks (repository root)

Run in the git worktree (repository root):

1. **Branch**

   ```bash
   git branch --show-current
   ```

   Confirm you are on the **intended feature branch** (not `main` / `master` unless the process explicitly allows).

2. **Uncommitted changes**

   ```bash
   git status -sb
   ```

   - Prefer **clean** working tree (`nothing to commit, working tree clean`) before handoff/approval.
   - If there are **uncommitted** changes, **reject** handoff/approval or set **`blocked`** unless the user explicitly accepts WIP and it is recorded in pipeline notes / `events.log`.

3. **Commits exist**

   ```bash
   git log -1 --oneline
   ```

   There must be commits capturing the backend/frontend work (not only docs-only if code changed — auditors spot-check that touched paths appear in recent history).

4. **Push to `origin`**

   ```bash
   git fetch origin
   git status -sb
   ```

   - If upstream is set: branch must **not** show `[ahead N]` with **N > 0** unpushed commits — run `git push origin <branch>` (or `git push -u origin <branch>` if no upstream yet), then re-check.
   - If **no upstream**: `git push -u origin "$(git branch --show-current)"` and verify `git status -sb` shows tracking and **not** ahead of origin.

5. **Optional sanity** (when remote must match local tip):

   ```bash
   git rev-parse HEAD
   git rev-parse "origin/$(git branch --show-current)" 2>/dev/null || true
   ```

   After a successful push, local `HEAD` should match `origin/<branch>` for that ref.

## Evidence

Generators: note commit hash(es) and confirm push in handoff notes or `events.log`.

Auditors: before **`approved`**, confirm **push** completed (paste `git status -sb` after fetch showing **up to date** with `origin/...`, or equivalent).

## Acceptable / Unacceptable

- **Acceptable:** `blocked` with “uncommitted changes” or “ahead of origin by N” and exact `git` remediation.
- **Unacceptable:** handoff/approval when **`git status`** shows modified implementation files not committed.
- **Unacceptable:** approval when **`git status -sb`** shows **`ahead`** of `origin` with unpushed commits (no waiver).
