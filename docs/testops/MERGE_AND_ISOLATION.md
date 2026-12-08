# Merge and isolation policy template

## Merge gate

A candidate may merge only when:

- required automated checks are green (`php-quality`, `frontend-quality`, `pipeline-auditors`, `process-kit`, …);
- generated/process artifacts pass validation;
- the QA auditor verdict is `approved` with **QA run evidence** (environment, `git rev-parse HEAD`, commands, counts);
- the blocking smoke pack is green;
- the full automated suite was run and every failure classified;
- user-visible UI has owner (PO) visual sign-off;
- unresolved blocking security or contract findings are absent.

## Isolation

1. Each change uses an isolated branch/worktree.
2. Evidence identifies the exact revision under review.
3. Auditors review a durable pushed revision, not uncommitted local state.
4. Concurrent changes must not overwrite another role's artifacts.
5. Docs, implementation and smoke-spec changes go in separate PRs.
6. A changed frozen candidate invalidates earlier final reviews and deployment evidence (optional final-audit module).

Concrete branch/commit commands: `git-branch-handoff-preflight`; rules: `.cursor/rules/deploy-local-first.mdc`.
