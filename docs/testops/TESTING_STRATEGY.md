# Testing strategy template

## Test layers

| Layer | Purpose | Project runner (kit skill) |
| --- | --- | --- |
| unit | Pure behavior and boundary calculations | PHPUnit `tests/Unit` — `qa-executor-phpunit` |
| integration | HTTP/API/jobs/persistence/Inertia contracts (`@layer:integration`) | PHPUnit `tests/Feature` — `qa-integration-testing-laravel`, `qa-contract-verification` |
| component (frontend) | Vue component/composable behavior | Vitest or equivalent — `vue-testing-and-smoke-gate` |
| end-to-end / smoke | Critical user journeys, minimal merge-confidence pack | Playwright — `qa-e2e-browser-tests`, `qa-regression-smoke-pack` |
| NFR | Latency/throughput/capacity targets | `qa-nfr-checks` against the architecture NFR profile |

## Required policy

1. Map every critical requirement and contract invariant to at least one check (traceability matrix).
2. Include happy, negative, boundary, authorization (guest/other-user/IDOR) and failure-recovery paths.
3. Keep deterministic checks blocking; quarantining a flaky test needs an owner, reason and expiry.
4. Manual checks are explicit artifacts with actor, revision, environment and result.
5. SQL-touching integration tests run on the **production DB engine** (not SQLite alone).
6. UI integration checks assert absence of the catch-all error state, not only HTTP 200.
7. The QA auditor independently reruns or validates the highest-risk evidence.

## Project specialization

Record concrete runners, commands, fixtures, environments and evidence locations in `project-profile.yaml` (`qa.*`) and the QA skills. This strategy does not prescribe a framework beyond the defaults above.
