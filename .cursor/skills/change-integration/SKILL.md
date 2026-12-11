---
name: change-integration
description: Governs isolated change lines, durable recording, shared availability, and merge prerequisites for implementation work.
---

# Change Integration

## Triggers

Apply when starting implementation, preparing auditor handoff, opening a merge candidate, or integrating concurrent work across backend and frontend work.

## Roles

- **Implementation generator:** works on an isolated change line and publishes durable revisions.
- **Implementation auditor:** verifies branch isolation, revision identity, and merge readiness.
- **Pipeline orchestrator:** resolves repository-policy conflicts and records waivers.
- **Project maintainer:** owns repository policy in the project profile.

## Inputs

- Repository policy from the project profile (`repository.branch_prefix`, protected branches, default remote).
- Authorized change scope for the domain.
- Project git-handoff and CI delivery guidance (`git-branch-handoff-preflight`, `ci-workflow-delivery`).
- Current pipeline state, events, and concurrent work assignments.

## Core policy vs project skills

Core policy owns isolation, attributable revisions, shared availability, and merge prerequisites. Project skills (`laravel-backend-delivery`, `vue-frontend-delivery`, `ci-workflow-delivery`, …) define the version-control system, branch naming, publication commands, and CI integration details.

## Outputs

- Isolated change line identity recorded in handoff evidence.
- Revision identifier available at the configured shared target.
- Merge-readiness checklist for the implementation auditor.
- Disclosure of out-of-scope local or concurrent changes.

## Must

- Use an isolated branch/worktree or equivalent mechanism per merge policy.
- Keep backend and frontend changes attributable to their domain and epic (branch/PR naming; no mixed-epic PRs).
- Publish the exact revision under review before auditor approval.
- Satisfy pre-merge quality gates applicable to changed domains.
- Record merge blockers instead of bypassing repository protections.

## Must Not

- Commit directly to protected branches unless policy explicitly permits it.
- Mix unrelated epic or domain work in one handoff revision.
- Treat unpublished local state as reviewable evidence.
- Merge with failing required checks or missing auditor approval.
- Resolve concurrent artifact conflicts silently.

## Acceptance

- Reviewed revision matches shared target identity.
- Change scope matches the approved plan.
- Required local and continuous checks applicable to the diff are satisfied or explicitly waived.
- Concurrent work remains isolated and traceable.
- Downstream QA and runtime roles can reproduce the reviewed revision from shared state.

## Failure Protocol

Use `blocked` when repository policy, publication target, or required checks are unavailable. Use `rejected` for wrong branch, unpublished work, mixed scope, or failing merge prerequisites. Document the exact mismatch category and required remediation without inventing repository commands.

## Laravel + Vue mapping

- Repository policy lives in `project-profile.yaml` and branch protection (integration branch, required checks from `ci.yml`).
- Concrete handoff commands: `git-branch-handoff-preflight`; local pre-merge gates: `pre-commit-quality-gates` (Pint, PHPStan, ESLint) and the CI jobs `php-quality` / `frontend-quality`.
- Rules: `.cursor/rules/deploy-local-first.mdc`, `docs-commit-after-agreement.mdc`. Documentation, implementation and smoke-spec changes go in separate PRs.
