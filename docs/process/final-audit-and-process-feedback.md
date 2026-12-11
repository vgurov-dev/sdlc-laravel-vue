# Final audit, risks and process feedback (optional release-hardening module)

> **Origin:** the upstream framework (D-21/D-22, `pipeline.md` "Frozen candidate and final audit", "Process feedback"). **Status in this kit: optional and advisory** — none of this is enforced by `scripts/ci/*`. The existing `release` triad and `release-risk-closure` skill remain the baseline; use this module on `critical`-lane epics or when you want an auditable, immutable risk trail.

Artifacts and schemas (all under `docs/process/`): `templates/{risk,risk-disposition,process-observation,process-observation-disposition,final-audit-review,evidence-manifest,process-report,process-report-manifest}.*`, `schemas/*.schema.json`.

## 1. Frozen release candidate

After implementation, QA and runtime are approved, the orchestrator records a **frozen candidate**: an immutable revision (git SHA) + an `evidence-manifest.yaml` (path + sha256 of every audit-notes/evidence file). Any change to the candidate invalidates the final reviews (and any deployment evidence) — a new candidate is needed.

## 2. Final audit (collective, no new triad)

Every active domain auditor (through `runtime`) performs one **final delta/risk review** of exactly that candidate and writes `final-audit-review.yaml`:

- keeps its own `approved | rejected | blocked` verdict;
- reports drift since its earlier approval (`delta_since_domain_approval`, `cross_domain_contract_drift`, `unresolved_and_new_risks`, `candidate_evidence`);
- emits **risks** (`risk.yaml`) and **process observations** (`process-observation.yaml`).

In this kit use `instance_id: main` for single-instance domains.

## 3. Process report (mechanical aggregation)

The `pipeline-orchestrator` builds `PROCESS_REPORT.md` (+ `process-report-manifest.yaml`) by validating, sorting, counting and **copying** the reviews. It must not compute a substitute verdict or change severity, blocking status, wording, owner or disposition. Aggregation algorithm:

1. Snapshot active auditors when the candidate freezes.
2. Reject reviews with another candidate id/revision or duplicate auditor id.
3. Require exactly one review per snapshot participant.
4. Copy reviews, risks, observations unchanged, ordered by stable id.
5. Count source verdicts without deriving an overall verdict.
6. Record source review ids and immutable identities; hand the report to the release triad.

A blocking/rejected source review prevents release; `release-risk-closure` consumes the report and owns `REPORT.md` and the go/no-go decision.

## 4. Risks are immutable; dispositions are separate

A `risk` (auditor-authored) is never edited. Acceptance/rejection/deferral by an authorized risk owner is a **separate append-only** `risk-disposition.yaml` referencing the risk id. "Mitigated" requires verified evidence — a future action is not a mitigation. Business acceptance ≠ technical mitigation.

## 5. Process feedback loop

Observations describe **workflow quality**, not product defects (missing capability, skill gap, gate gap, handoff gap, automation gap…). They never change skills, rules, profile or gates directly. The process owner records a `process-observation-disposition.yaml` (`approved | rejected | deferred`). Only an approved disposition may lead to a change of `.cursor/` content — performed via the on-demand `skill-factory` agent with an explicit apply list (never silently), and reviewed in a normal PR.

## 6. Suggested adoption path

1. Start with the templates only: put `risk.yaml` objects into `audit-notes.md` of the release auditor.
2. Add `final-audit-review.yaml` for `critical` epics.
3. Later: a CI script that validates these YAML files against `schemas/*.schema.json` (jsonschema) and checks evidence-manifest hashes.
