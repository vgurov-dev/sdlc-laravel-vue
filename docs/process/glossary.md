# Glossary

| Term | Meaning |
| --- | --- |
| **Module** | `docs/modules/<module>/` — long-lived source of truth (spec, data-spec, contracts, design, decisions). |
| **Increment** | `increments/<NNN-slug>/` — temporary delta (brief, delta, verdicts); merged into the module on close. |
| **Epic** | Pipeline run id; its control state lives in `docs/epic/<epic>/pipeline/`. |
| **Stage / domain** | One of 12 ids in `config.yaml` (`intake` … `release`); prefix of `<domain>-<role>` agents. Not a product bounded context. |
| **Triad** | planner → generator → auditor for one stage. |
| **Lane** | `fast` / `standard` / `critical` / `bootstrap` — which stages and gates run. |
| **Wave** | Set of steps the orchestrator dispatches at once (`next-wave.py`). |
| **Gate** | Spec / Code / Acceptance LLM audit; Release = deterministic script. |
| **Hard gate** | `config.yaml` prerequisite: a stage cannot open before a named auditor is `approved`. |
| **T0** | Deterministic checks (validators, PHPStan, PHPUnit, check-migrations, ui-probes) that run before any LLM gate. |
| **Verdict** | `approved` / `rejected` / `blocked`, recorded in `verdicts.yaml` and `events.log`. |
| **QA run evidence** | Environment, git SHA, commands and pass/fail counts of the primary run in the Cursor environment. |
| **PO eye** | Product owner visual check of user-visible UI on the PR branch before merge. |
| **Waiver** | PO-approved exception, logged in `events.log`; never implied. |
| **Dev / stand** | The only environments agents and CI may touch. Prod is out of scope. |
| **Test IDs** | `SM-*` Playwright smoke, `IT-*` PHPUnit integration (`src/tests/Feature/`, layer `integration`; `feature` = deprecated alias), `REG-*` regression, `GAP-<MODULE>-<nnn>` known gap. Tests link requirements via `#[Covers('<PREFIX>-REQ-NNN')]`. |
