# <Domain> audit — `<epic>`

**Role:** `<domain>-auditor`  
**Date:** `<ISO-8601 date>`  
**Lane:** `fast|standard|critical`  
**Verdict:** `approved` | `rejected` | `blocked`

## Evidence reviewed

| ID | Artifact | Result |
| --- | --- | --- |
| EVD-01 | `docs/epic/<epic>/...` | pass / fail |

## Checks

- [ ] Domain quality gate (see `docs/process/rules.md` for this auditor)
- [ ] Runtime evidence present when scope requires Docker/npm/browser
- [ ] Handoff `evidence_links` resolve to existing files
- [ ] Security gate (`application-security-gate`) — for backend/qa auditors: SEC-* table below
- [ ] QA run evidence (qa-auditor): Cursor environment primary run — table QAE-* below; missing pack → `blocked`

## QA run evidence (`qa-auditor`)

Primary execution: **Cursor environment** on the PR branch (`docs/process/pipeline.md` § QA execution). Shared VPS / staging compose is extra, never a substitute. Informal «прогнали на стенде» is **not** evidence.

| ID | Field | Value |
| --- | --- | --- |
| QAE-01 | Environment name (Cursor env / Cloud Agent) | |
| QAE-02 | Git SHA (`git rev-parse HEAD` on the PR branch) | |
| QAE-03 | Commands run (PHPUnit `src/tests`, approved Playwright smoke) | |
| QAE-04 | Result (pass/fail counts or log excerpt) | |
| QAE-05 | Same pack on PR (comment or body section) | yes / no |
| QAE-06 | SQL-touching **integration** tests (`src/tests/Feature/`): pgsql run or proof (`pipeline.md` § SQL Feature tests) | yes / n/a |
| QAE-07 | Livewire/UI: `assertDontSee` catch-all error copy, not only HTTP 200 | yes / n/a |
| QAE-08 | Playwright `SM-*` in `qa_plan` executed in Cursor env (Filament admin included when listed) | yes / n/a / waived-by-PO |

Missing QAE-01…05 → verdict **`blocked`**. Missing QAE-06…08 when in scope → **`blocked`** / **`rejected`**. Do not require Playwright E2E in GitHub Actions (CI-optional ≠ DoD-optional).

## Design concept (platform + epic)

Start: `docs/platform/design-system/READ_INDEX.md`.

Citation budget (new UI):

- RECIPE-ID + KIT-ID
- One concept § from handbook §3
- Epic spec region / `screen-recipe.md`

- Concept: `docs/platform/design-system/concept/design-concept.md` (§ …)
- Handbook: `docs/platform/design-system/concept/design-concept-handbook.md` (DC-AUD-01…06)
- Recipes: `docs/platform/design-system/recipes/`
- Epic spec: `docs/epic/<epic>/plans/design-generator/design-spec-no-figma.md`
- Epic recipe (canonical): `docs/epic/<epic>/plans/design-generator/screen-recipe.md`
- Coder draft (not canonical): `docs/epic/<epic>/plans/frontend-designer-coder/screen-recipe.md`

Do **not** reference concept copies inside epic folders (`docs/epic/<epic>/plans/design-generator/design-concept*` — archived stubs).
 (frontend-auditor / backend-auditor when Filament UI)

Per `docs/platform/design-system/concept/design-concept-handbook.md` §7.

| ID | Check | Result |
| --- | --- | --- |
| DC-AUD-01 | Citation budget: RECIPE-ID + KIT-ID + one concept § + DC-* | pass / fail / n/a |
| DC-AUD-02 | Brand tokens (brand-700, slate; no violet/amber as primary on new UI) | pass / fail / n/a |
| DC-AUD-03 | empty / loading / error states per epic design spec + recipe | pass / fail / n/a |
| DC-AUD-04 | Admin panel (Filament) `primary` = `<brand-hex>` if the admin panel provider was touched | pass / fail / n/a |
| DC-AUD-05 | Admin-panel surfaces match the concept's admin section (nav, badges, placeholder) | pass / fail / n/a |
| DC-AUD-06 | No UI regions outside contract + concept + recipe | pass / fail / n/a |

## V-LIVE (frontend-auditor)

Per `.cursor/skills/design-live-consistency/SKILL.md`. Score **each** ID. Collapsed `V-LIVE-01…05 pass` → fail this section.

| ID | Check | Result |
| --- | --- | --- |
| V-LIVE-01 | New CTA = `UiButton` / `KIT-BTN-*` | pass / fail / n/a |
| V-LIVE-02 | New fields = `UiInput`/`UiSelect`/`UiLabel` (no new `inputClass`) | pass / fail / n/a |
| V-LIVE-03 | empty/loading/error = kit primitives | pass / fail / n/a |
| V-LIVE-04 | New classes brand/slate; no violet-as-brand / zinc on new surfaces | pass / fail / n/a |
| V-LIVE-05 | New regions map to recipe KIT-ID | pass / fail / n/a |
| L-LIVE-01 | Layout matches recipe (max-width, aside) | pass / fail / n/a |

## Design consistency (design-auditor, 35-pt)

Per-row scores vs **recipe** (not a single “V-01…V-10 pass” line). See `.cursor/skills/design-consistency-audit/rules/checklist.md`.

## UX-H + UX-CR (design-auditor, P0 UI)

Per `.cursor/skills/ux-heuristic-audit/SKILL.md`. Repeat both tables **per P0 surface**. Collapsed `UX-H-01…10 pass` / `UX-CR-01…07 pass` → fail this section. Historical `approved` notes without these tables stay valid; **new** design-auditor UI runs on or after `artifact_gates.effective_at`: missing table, any applicable `0`, or sum below 70% of `2 × applicable count` → `rejected`.

**Surface:** `<route + state>`

### UX-H (task usability)

| ID | Score `0` \| `1` \| `2` \| `n/a` | Evidence (region / recipe row) |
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

### UX-CR (crooked chrome)

Hunt: two brand-fill primaries, mixed action-row heights, same chrome ≠ same outcome, sibling filters that apply differently, staggered alignment, CTA slot jump vs sibling screen, stacked table header lines not parallel with cell lines.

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

NB (`1` scores — one-line fix each):

## Security evidence (backend-auditor / qa-auditor)

| ID | Check | Result |
| --- | --- | --- |
| SEC-01 | Authz matrix vs mutating routes | pass / fail / n/a |
| SEC-02 | Policy/gate in code | pass / fail / n/a |
| SEC-03 | Negative authz PHPUnit (guest + wrong user) | pass / fail / n/a |
| SEC-04 | Input validation (Form Requests) | pass / fail / n/a |
| SEC-05 | `composer audit` (if deps changed) | pass / fail / n/a |
| SEC-06 | Upload/import limits (if scope) | pass / fail / n/a |

## HTTP collection coverage (backend-auditor; Bruno `api/bruno/` in the reference setup — drop if unused)

| ID | Check | Result |
| --- | --- | --- |
| BRUNO-01 | New/changed include-list handles have a `.bru` (named: `docs.route` = Laravel name; unnamed: `none`) + method + path | pass / fail / n/a |
| BRUNO-02 | Same handles are listed in `api/bruno/README.md` (method, path, route token, auth) | pass / fail / n/a |

## Infrastructure evidence (`infrastructure-auditor`)

| ID | Check | Result |
| --- | --- | --- |
| INF-01 | `docker compose config` (affected profiles) | pass / fail / n/a |
| INF-02 | `docker compose ps` — services Up (profile-aware) | pass / fail / n/a |
| INF-03 | CI workflows — touched jobs green on PR | pass / fail / n/a |
| INF-04 | No secrets in diff | pass / fail / n/a |
| INF-05 | `docs/platform/specs/` sync if behavior changed | pass / fail / n/a |
| INF-06 | `vps-deploy-integration-gate` (if remote scope) | pass / fail / n/a |
| INF-07 | Observability stack (if Loki/Grafana scope) | pass / fail / n/a |

## Findings

| ID | Severity | Finding | Disposition |
| --- | --- | --- | --- |
| — | blocking / non-blocking | — | — |

## Remediation

Required when verdict is `rejected` or `blocked`:

- [ ] …

## Handoff

```yaml
handoff:
  from: "<domain>-auditor"
  to: "pipeline-orchestrator"
  verdict: approved
  input_complete: true
  output_complete: true
  evidence_links:
    - docs/epic/<epic>/plans/<domain>-auditor/audit-notes.md
  checked_by: "<domain>-auditor"
  checked_at: "<ISO-8601>"
  notes: ""
```

`events.log`:

```text
<ISO-8601> | stage_done | <domain>-auditor | verdict=approved
```
