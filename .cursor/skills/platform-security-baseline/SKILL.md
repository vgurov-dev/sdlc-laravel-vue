---
name: platform-security-baseline
description: Defines secure platform bootstrap expectations for servers, environments, secrets, access, and non-production staging isolation.
---

# Platform Security Baseline

## Triggers

Apply during platform bootstrap, infrastructure planning or generation, staging stand setup, CI/CD hardening, and infrastructure audit.

## Roles

- **Infrastructure planner:** defines secure platform scope, environment separation, and evidence expectations.
- **Infrastructure generator:** implements reproducible platform configuration and staging delivery evidence.
- **Infrastructure auditor:** rejects manual-only setup, secret leakage, and environment commingling.
- **Security owner:** approves baseline exceptions and residual platform risk.

## Inputs

- Approved architecture decisions and threat boundaries.
- Project profile runtime, environments, CI, repository, and platform sections.
- Project infrastructure and CI skills (`infrastructure-compose-delivery`, `ci-workflow-delivery`).
- Applicable security requirements and compliance constraints.

## Core policy vs project skills

Core policy owns secure access, secret handling, environment isolation, and reproducibility requirements. Project skills (`laravel-backend-delivery`, `vue-frontend-delivery`, `ci-workflow-delivery`, …) define concrete providers, provisioning commands, firewall tooling, and deployment mechanisms.

## Outputs

- Platform baseline section in `docs/epic/<epic>/plans/infrastructure-generator/platform.md`.
- Staging access, secrets, TLS, logging, and isolation evidence.
- CI blocking-check verification evidence.
- Non-production deploy, health, and smoke evidence when staging is in scope.
- Auditor verdict with platform residual risks.

## Must

- Prohibit secrets in source control and require environment-scoped secret interfaces.
- Enforce least-privilege access for deploy and runtime operators.
- Separate staging from production credentials, data, domains, and secret stores.
- Require reproducible provisioning; undocumented manual server state is a blocker.
- Protect administrative access paths and record authentication intent.
- Verify health and smoke on staging after non-production delivery.

## Must Not

- Reuse production credentials or databases on staging without explicit approved exception.
- Approve bootstrap while CI merge gates remain informational only.
- Hide server hardening gaps behind application-level controls alone.
- Deploy to staging without recorded version identity and rollback awareness.
- Treat local-only TestOps setup as proof of CI or staging readiness.

## Acceptance

- Platform setup is reproducible from approved artifacts.
- Staging is reachable, health-checked, and smoke-verified when declared.
- Required CI checks are blocking and evidenced.
- Secrets, access, and environment separation satisfy the approved baseline.
- Residual platform risks have owners before feature implementation proceeds.

## Failure Protocol

Use `blocked` when provider access, secret backend, or staging target is undefined. Use `rejected` for non-reproducible setup, commingled environments, or missing CI/staging evidence. Escalate baseline exceptions to the security owner; infrastructure must not self-approve a waiver.

## Laravel + Vue mapping

- Platform = docker compose stacks, CI runners, staging/production hosts, secret stores. Skills that execute it: `infrastructure-compose-delivery`, `ci-workflow-delivery`, `docker-compose-runtime-preflight`, `vps-ci-cd-delivery` / `vps-deploy-integration-gate` (only when `remote.model != none`).
- Typical checks: `.env*` never committed and not baked into images; separate `APP_KEY`/DB/Redis credentials per environment; `APP_DEBUG=false` outside local; TLS and security headers on the edge; no published DB/Redis ports; CI `permissions:` minimal; branch protection with required checks.
- Application-level security is `application-security-gate`; this skill covers the platform around it.
