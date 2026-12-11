# Visual verdict — `<epic>`

Template: `docs/templates/qa-planner/visual-verdict.md`

Write the live file to `docs/epic/<epic>/plans/qa-planner/visual-verdict.md` only. **Do not** put it under `docs/feature/<name>/`.

**Primary capture:** Cursor environment on the PR branch. Shared VPS screenshots are extra, not a substitute for missing Cursor-env evidence when the visual pack is required.

| Field | Value |
|-------|-------|
| Epic | |
| Reviewer | visual QA / agent |
| Date | |
| Playwright approval | `docs/platform/plans/qa-planner/playwright-visual-gate-approval.md` |
| frontend-auditor | approved (date) |

## Environment

| Check | Result |
|-------|--------|
| `docker compose ps` | |
| `npm run build` | |
| `tests/visual` | pass/fail |

## Per-page scores

| Route | State | Score | Screenshot | Drift vs spec/Figma |
|-------|-------|-------|------------|---------------------|
| `/` | default | consistent / minor_drift / reject | | |
| `/search` | initial | | | |
| `/search` | results | | | |
| `/profile` | authenticated | | | |

## UX-H + UX-CR (live, per P0 page)

Per `.cursor/skills/ux-heuristic-audit/SKILL.md`. Repeat both tables per route+state above. Collapsed `UX-H-01…10 pass` → fail. Any applicable `0` → overall **`reject` even if pixels match the spec**. Missing tables on **new** visual-qa runs on or after `artifact_gates.effective_at` → `reject`. Not a CI `hard_gates` artifact (prompt / test rollout).

**Page:** `<route + state>` · screenshot: `<path>`

### UX-H

| ID | Score `0` \| `1` \| `2` \| `n/a` | Evidence (screenshot crop / what you clicked) |
| --- | --- | --- |
| UX-H-01 | | |
| UX-H-02 | | |
| UX-H-03 | | |
| UX-H-04 | | |
| UX-H-05 | | |
| UX-H-06 | | |
| UX-H-07 | | |
| UX-H-08 | | |
| UX-H-09 | | |
| UX-H-10 | | |

| Applicable count | Sum | Threshold (70% of `2 × count`) | Result |
| --- | --- | --- | --- |
| | | | pass / fail |

### UX-CR (crooked chrome hunt)

Screenshot the action row **and** one sibling screen. Count primary fills; compare heights; click two controls that look the same. For admin lists, count stacked header lines vs cell lines (UX-CR-07) **and** first-glyph `glyphDx` vs the etalon list (pass ≤ 2px; the cell box-left is not enough). Confirm tables are **not chewed** (full width or `overflow-x`; 1 word / 1 header line, max 3 levels). The project's admin glyph/chew smoke row must be green before PO eye.

| ID | Score `0` \| `1` \| `2` \| `n/a` | Evidence |
| --- | --- | --- |
| UX-CR-01 | | |
| UX-CR-02 | | |
| UX-CR-03 | | |
| UX-CR-04 | | |
| UX-CR-05 | | |
| UX-CR-06 | | |
| UX-CR-07 | | |

| Applicable count | Sum | Threshold (70% of `2 × count`) | Result |
| --- | --- | --- | --- |
| | | | pass / fail |

## Overall

| Verdict | consistent / minor_drift / reject |
| NB items | |
| Waivers | |

Any applicable UX-H/CR `0`, or either pack below 70%, forces overall `reject`.

## Handoff

- `minor_drift` with NB → qa-auditor may waive visual P0 with matrix note
- `reject` → frontend-generator or design triad
