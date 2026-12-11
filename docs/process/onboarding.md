# Onboarding a new Laravel + Vue project

> **Origin:** the upstream framework `onboarding/` (interview, playbook, platform bootstrap), reduced to the manual, Cursor-native flow of this kit. See also `process-kit-manifest.md` (layers, first 5 PRs) and `project-profile-schema.md`.

## Step 1 — Interview → `project-profile.yaml`

Ask the process owner (or fill a draft) and write the answers into `project-profile.yaml` (start from `project-profile.example.yaml`):

| Section | Questions |
| --- | --- |
| project | name; repository id; docs root (`docs/`); docs language policy (`en` / `ru` / `bilingual`) |
| stack | backend framework/language/DB/migration tool/conventions; frontend (Vue + Inertia? SPA?) framework, styling, test runner; auth provider; design tools in the reviewed workflow (Figma / none) |
| runtime & quality | how the runtime starts and which services must be up (compose services, health endpoint); test runners (PHPUnit, Playwright smoke); CI provider and **blocking check names**; dependency managers and audit commands; verified copy-pastable commands (up, artisan, test, lint, build) |
| release | non-production environments; remote model (`none` / `single-ip` / `per-env`); deployment targets (artifact, strategy, deploy/migrate/health/smoke commands, rollback); observability level (`none`, `logs-only`, `metrics`, `full-telemetry`) — an *architecture* decision, not an onboarding default; capacity dimensions architecture should evaluate |

**Run every non-production command and verify it works before writing it into the profile.** Never deploy to production during onboarding.

## Step 2 — Install the kit

Copy `.cursor .github docs scripts templates`, fill the profile, merge `AGENTS.md` (see the root README).

## Step 3 — Platform bootstrap epic (`lane: bootstrap`)

First epic = secure platform before feature work: stack skeleton, **blocking** CI, TestOps in CI, staging CD (when `remote.model != none`). Checklist:

- [ ] Compose stack up locally; health endpoint green.
- [ ] `ci.yml` required checks configured in branch protection (they are no-op until files exist — enable gates as the project grows).
- [ ] `docs/testops/` strategy and first smoke spec created from the templates.
- [ ] Secrets: none in git; environment-scoped secret store; `platform-security-baseline` evidence.
- [ ] Staging deployed, health + smoke verified (if staging is in scope).
- [ ] `infrastructure-auditor` approved; owner sign-off recorded.

Feature epics start only after this (see `qa-workflow`, lane `bootstrap` in `config.yaml`).

## Step 4 — Verify the installation

- [ ] `python3 scripts/ci/project-profile-lint.py` and `python3 scripts/ci/validate-process-kit.py --run-self-tests` green.
- [ ] Dry run: create a sandbox epic, walk intake → requirements, confirm `state.yaml` / `events.log` are written correctly.
- [ ] Owner sign-off logged.

## Re-onboarding / upgrading the kit

Repeat after a stack change, a major kit upgrade or a runtime migration. When upgrading the kit: diff `docs/process/config.yaml`, `rules.md` and the skills against your repo, keep your instance-specific content (Layer 3 + profile), and re-run the validators. Record the adopted kit version/commit.
