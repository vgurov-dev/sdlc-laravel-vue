---
name: qa-nfr-checks
description: Add lightweight, explicit non-functional validation for performance, security, and reliability without inventing unsupported tooling.
---

# QA Non-Functional Checks (NFR)

## When to use this skill

Use when a feature has non-functional requirements or risk of regressions in performance, security, or reliability.

## Applicability formula

- **When to apply:** feature affects latency-sensitive flows, auth/data handling, concurrency, or operational stability.
- **Must:** define measurable NFR checks, run feasible project-approved validations, and report evidence.
- **Must not:** add new scanning/load tools or infra requirements without explicit approval.
- **Done when:** NFR checks are executed (or blocked with reason), and risks are documented with severity.
- **If conflict:** approved requirements and security constraints override convenience.

## NFR checklist

- Performance: baseline vs changed flow (response time, query count, heavy endpoint behavior).
- Security: access control, sensitive data exposure, unsafe defaults, upload/input abuse paths — see `application-security-gate` for authz matrix and OWASP checks.
- Reliability: retries/timeouts/failure handling in external integrations; queue/job failure paths.
- Operability: meaningful logs/errors for critical failure scenarios.

## Acceptable / Unacceptable examples

- **Performance**
  - Acceptable: compare key endpoint latency/query profile before vs after change.
  - Unacceptable: "seems fast locally" with no observable metric.
- **Security**
  - Acceptable: assert forbidden access for wrong role and validate sensitive fields are not leaked.
  - Unacceptable: check only happy-path authorized user.
- **Reliability**
  - Acceptable: test timeout/error path for external dependency using fakes/mocks.
  - Unacceptable: no negative path for integrations with known failure modes.

## Borderline cases to flag explicitly

- Missing measurable thresholds in docs: propose temporary thresholds and ask for approval.
- NFR checks require non-approved tooling: mark blocked and provide options with tradeoffs.
- Local environment noise affects perf evidence: provide relative trend and caveat, not absolute claim.

## Evidence quality (from the upstream framework core policy)

- Each check traces to an NFR, an architecture risk (`architecture-nfr-profile`) or an approved threat (`architecture-threat-boundaries`); the check matrix lists objective, metric, threshold, workload/threat condition, method and owner.
- Use measurable thresholds or explicitly approved provisional targets; report environmental noise and limitations; do not extrapolate beyond the tested operating range without stating uncertainty.
- Never report subjective impressions as measurements; never hide failed or inconclusive checks; never turn design assumptions into product guarantees.
- `blocked` when workload shape, environment or owner-approved thresholds are missing; `rejected` when checks are unmeasurable/untraceable.
