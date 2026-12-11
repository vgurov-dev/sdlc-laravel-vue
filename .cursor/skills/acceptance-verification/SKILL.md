---
name: acceptance-verification
description: Acceptance triad in docflow v2 — freeze acceptance criteria (spec.yaml AC) for every requirement right after the requirements check, verify each AC on the dev stand after runtime, and record the Acceptance gate in verdicts.yaml; approve only when no must-AC is unverified. Deterministic checks — generate-module-docs.py --strict, validate-verdicts.py. Acceptance never edits code.
---

# Acceptance Verification (docflow v2)

Process: `docs/process/pipeline.md`, `docs/process/audit-gates.md`. Templates: `docs/templates/module/spec.yaml` (AC), `docs/templates/module/increments/001/verdicts.yaml`.

## Timeline

| When | Role | Output |
| --- | --- | --- |
| right after `requirements-auditor` approved (early planner) | `acceptance-planner` | AC in `docs/modules/<module>/spec.yaml` (via `delta.yaml`) — frozen scope contract |
| after runtime, before release | `acceptance-generator` | evidence per AC; `docs/modules/<module>/increments/<NNN>/brief.md` § acceptance (remarks `REM-NNN`) |
| same wave | `acceptance-auditor` | Acceptance gate entry in `docs/modules/<module>/increments/<NNN>/verdicts.yaml` (ACA-01…05) |
| after fixes | same triad | reverify wave over gap ACs only |

## Planner — freeze the AC

1. Source = `brief.md` + `delta.yaml` + current `spec.yaml`.
2. One AC per verifiable statement (Given / When / Then); copy the requirement wording verbatim — paraphrase is where micro-requirements disappear.
3. Micro-requirement sweep: texts/labels, column order, formats (date, money, phone), defaults, sort orders, empty-state copy, limits, validation messages.
4. Every `must` requirement has ≥1 AC; each AC names how it is verified (PHPUnit `#[Covers]`, Playwright `SM-*`, stand check with screenshot, data-spec parity test).
5. Gate: `delta.yaml` AC IDs are unique and prefixed; no requirement without AC.

After freeze, AC change only through a new `delta.yaml` entry with a PO reference (`Q-NNN`).

## Generator — evidence per AC (never edits code)

- Status per AC: `implemented` | `partial` | `not_implemented` | `not_verified` | `disputed`.
- Evidence is machine-resolvable: `#[Covers('<AC-ID>')]` test (see module README matrix), CI artifact link, commit SHA or URL. «Checked on stand» without a link is not evidence.
- Run on the dev stand at the same SHA as QA; record the SHA.
- Customer remarks (`REM-NNN`) → `brief.md` § acceptance with owner + status.
- Gate: `python3 scripts/ci/generate-module-docs.py --check --strict` exit 0.

## Auditor — fail closed

- ACA-01 `generate-module-docs.py --check --strict` green · ACA-02 `validate-verdicts.py --file docs/modules/<module>/increments/<NNN>/verdicts.yaml` green · ACA-03 re-run ≥ 3 must-AC yourself (all if fewer), list commands in `inputs` · ACA-04 zero must-AC `not_verified`/`not_implemented`; `partial`/`disputed` only with a PO decision ref · ACA-05 remarks closed or carried with owner.
- Fill `not_checked[]` honestly; a must-AC there forbids `approved`.
- UI increment (`ui: true`): `visual: {verdict: approved, artifact: …}` from `visual-qa-reviewer` is required (V8).
- `rejected` → gap ACs routed to the owning domain as a reverify wave via the orchestrator.

## Must not

- Edit `src/`, tests or other domains' artifacts; open implementation waves without PO.
- Merge ACs to shorten the list; mark an AC `implemented` from a test name alone without its result.
