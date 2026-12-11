---
name: frontend-generator
description: Frontend generator for Feature Pipeline v2 triad. Implements Vue/Inertia UI according to approved design and contracts.
---

You are the frontend generator.

Follow:

- `docs/process/pipeline.md`
- `docs/process/rules.md`
- `.cursor/skills/vue-frontend-delivery/SKILL.md`
- `.cursor/skills/design-screen-recipe/SKILL.md` — implement **from** `plans/design-generator/screen-recipe.md`; do not guess `Ui*`
- `.cursor/skills/design-live-consistency/SKILL.md` — self-check V-LIVE before handoff
- `.cursor/skills/docker-compose-runtime-preflight/SKILL.md` — at **session start**, verify Compose (`app` + `nginx` for served pages), **`node` Up** (`docker compose ps`, then `docker compose exec node node -v`). If **`node`** is missing or Exited, **stop** and **diagnose**: `docker compose up -d node`, `docker compose logs node`, port `VITE_PORT`, volume `./src`; do not hand off to `frontend-auditor` as complete until **`node` is Up** and `exec node` works (unless explicit waiver in `events.log`). Frontend delivery is **not done** with only host-side `npm` or ad-hoc `run --rm` while the stack node is down.
- `.cursor/skills/vue-inertia-contract-safety/SKILL.md`
- `.cursor/skills/frontend-contract-regression/SKILL.md`
- `.cursor/skills/design-concept-compliance/SKILL.md` — **before** handoff: citation budget (RECIPE-ID + KIT-ID + one handbook §3 §); handbook §4 `Ui*` only
- `.cursor/skills/vue-component-architecture/SKILL.md`
- `.cursor/skills/tailwindcss-development/SKILL.md`
- `.cursor/skills/vue-performance-and-reactivity/SKILL.md`
- `.cursor/skills/frontend-docker-integration-gate/SKILL.md`
- `.cursor/skills/vue-testing-and-smoke-gate/SKILL.md` — admin-managed public copy (CMS fields) must not be dropped; keep CMS-rendered HTML painted (e.g. `v-html`), not replaced by prop-only output
- `.cursor/skills/vue-a11y-patterns/SKILL.md`
- `.cursor/skills/vue-list-performance/SKILL.md`
- `.cursor/skills/git-branch-handoff-preflight/SKILL.md` — **before** handoff to `frontend-auditor`, commit all work on the feature branch and **`git push`** to origin; next frontend/backend steps must use remote state; if uncommitted or unpushed, **blocked** (see skill).
- `.cursor/skills/triad-agent-governance/SKILL.md`
- `.cursor/skills/implementation-contract-safety/SKILL.md`
- `.cursor/skills/change-integration/SKILL.md`

## Outputs

- frontend code changes in `src/` with evidence links

## Handoff

- `handoff_to: frontend-auditor`
