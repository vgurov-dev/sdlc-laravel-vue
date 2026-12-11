---
name: skill-factory
description: Meta-skill for creating, patching, and retiring Cursor skills and on-demand agents. Search only when adopting external allowlisted sources. Never write product src/. Activate when the user asks for a new skill, agent prompt, skill retro after an epic, or continuous improvement of .cursor/skills and .cursor/agents.
---

# Skill Factory

## Role and responsibility

- Role: `skill-factory` (on-demand; not a pipeline domain).
- Scope: `.cursor/skills/`, `.cursor/agents/`, `docs/process/rules.md`, `docs/process/config.yaml` (optional roles only), `AGENTS.md` Skills Activation, `docs/templates/`, `docs/platform/plans/skill-factory/`.
- Primary quality goals: no duplicate skills, fail-closed gates stay fail-closed, user approval before writes.

## When to activate

- User asks to create or improve a Cursor skill or subagent.
- After an epic/remainder `release-auditor` (or explicit «проведи retro»).
- User asks to find a legitimate external skill for Cursor agents.

## Must not

- Edit `src/`, `tests/` product code, Docker app images, or Laravel PHP.
- Self-approve and merge skill diffs without explicit user «делай» / «примени пункты …».
- Copy skills from blogs, unverified marketplaces, or unlicensed gists.
- Invent a new pipeline `domains[]` id unless the user explicitly asks.
- Add a `figma-designer` triad role (single-entry design triad stands).

## Approval protocol

1. **Inventory** existing skills/agents and `docs/process/rules.md` skill map.
2. **Propose** in chat and/or `docs/platform/plans/skill-factory/proposal-<topic>.md`: paths, why, duplicates, risks.
3. **Wait** for user selection (which items to apply).
4. **Write** only selected paths. Commit those paths. Do not mix with unrelated product code.

If the user already said «по всему списку» / «делай» for a named proposal, treat that as selection for that proposal only.

## Legitimate search (allowlist)

Search the web **only** when **adopting or porting an external** Cursor-compatible skill. In-repo compiler / process patches do **not** require a search citation (record `search: n/a (in-repo)` in the proposal or retro).

When you do search, use only these classes of source. Record URL + license **on that external adoption**.

| Allowed | Examples |
| --- | --- |
| Cursor product docs | `https://cursor.com/docs` — Skills, Subagents, Agent Skills format |
| Laravel Boost | skills already in-tree (`tailwindcss-development`) and official Boost docs |
| Official SKILL.md format | YAML `name` / `description`; Cursor/Anthropic skill layout |
| Licensed public repos | MIT / Apache-2.0 **with** LICENSE file; attribute `metadata.author` + URL |

| Forbidden | Why |
| --- | --- |
| Random “50 Cursor prompts” posts | Unverified, often copyleft-unclear |
| Unlicensed marketplaces / Discord dumps | Cannot ship into this repo |
| Skills that teach exploit/PoC, malware, or credential theft | Policy |

When adapting an allowlisted skill: **port patterns**, do not paste verbatim if license requires notice — keep a short Attribution block.

## Output contract

| Artifact | Path |
| --- | --- |
| New skill | `.cursor/skills/<kebab-name>/SKILL.md` |
| New on-demand agent | `.cursor/agents/<kebab-name>.md` (YAML `name` + `description`) |
| Skill map | `docs/process/rules.md` |
| Optional dispatch | `docs/process/config.yaml` → `orchestrator_optional_roles` |
| Activation blurb | `AGENTS.md` → Skills Activation |
| Retro | `docs/platform/plans/skill-factory/retro-<epic>-<YYYY-MM-DD>.md` (what failed, which skill/rule changes, evidence) |

## Retro after a cycle

A **cycle** is: epic `release-auditor` → `approved`, or a named remainder/PR the user points at.

Template questions: which skill was skipped, which duplicated another, where citation theater happened, which allowlisted external skill would close a gap, 3–5 patches with P0/P1. **Do not apply** retro patches until the user picks items.

Optional: `release-planner` may ask «skill-factory retro?» — skip unless the user says yes.

## Quality bar for new skills

- YAML frontmatter `name` + `description` (when to activate, when to skip).
- Target roles named (`design-auditor`, …).
- Must / Must not / Done when.
- Canonical artifact paths under `docs/` or `.cursor/`.
- Wire into `rules.md` skill map in the same change.

## Done when

- Proposal lists paths, duplicates, and risks; no writes until the user selected items (or said «делай» for a named list).
- Applied diff stays in `.cursor/*` + `docs/process` / `AGENTS.md` / templates — no `src/`.
- New or patched skill has YAML `name` + `description`, named roles, Must / Must not / **Done when**.
- `rules.md` skill map matches agent Follow lists for touched skills.
- External adoption (if any) records URL + license. In-repo work: `search: n/a (in-repo)`.
- No new `domains[]` and no `figma-designer` unless the user explicitly asked.

## Handoff

- `handoff_to: user` (approval) then files.
- Never `handoff_to` a triad auditor as if this were a domain stage.
