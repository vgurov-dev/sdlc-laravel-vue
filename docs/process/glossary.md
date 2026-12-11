# Glossary

| Term | Meaning |
| --- | --- |
| **Module** | `docs/modules/<module>/` — long-lived source of truth (spec, data-spec, contracts, design, decisions). |
| **Increment** | `increments/<NNN-slug>/` — temporary delta (brief, delta, verdicts) + pipeline state (`pipeline/state.yaml`, `events.log`); id `<module>/<NNN-slug>`; merged into the module on close. |
| **Stage** | One of the ids in `config.yaml` → `stages` (`spec` … `acceptance-gate`). **Domain** = checklist name inside a gate. Not a product bounded context. |
| **Author** | one-pass stage agent: plan section in `brief.md` + artifact / code (`spec-author`, `architect`, `design-author`, `infra-author`, `backend-dev`, `frontend-dev`, `qa-author`). |
| **Gate** | independent LLM check writing `verdicts.yaml`: `spec-gate`, `code-gate`, `acceptance-gate`. |
| **Lane** | `fast` / `standard` / `critical` / `bootstrap` — which stages and gates run. |
| **Wave** | Set of steps the orchestrator dispatches at once (`next-wave.py`). |
| **Gate** | Spec / Code / Acceptance LLM audit; Release = deterministic script. |
| **T0** | Deterministic checks (validators, PHPStan, PHPUnit, check-migrations, ui-probes) that run before any LLM gate. |
| **Verdict** | `approved` / `rejected` / `blocked`, recorded in `verdicts.yaml` and `events.log`. |
| **QA run evidence** | Environment, git SHA, commands and pass/fail counts of the primary run in the Cursor environment. |
| **PO eye** | Product owner visual check of user-visible UI on the PR branch before merge. |
| **Waiver** | PO-approved exception, logged in `events.log`; never implied. |
| **Dev / stand** | The only environments agents and CI may touch. Prod is out of scope. |
| **Test IDs** | `SM-*` Playwright smoke, `IT-*` PHPUnit integration (`src/tests/Feature/`, layer `integration`), `REG-*` regression, `GAP-<MODULE>-<nnn>` known gap. Tests link requirements via `#[Covers('<PREFIX>-REQ-NNN')]`. |
