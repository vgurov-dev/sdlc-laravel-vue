# TestOps

> **Origin:** AIDevWorkflow `core/testops/` (D-12/D-13), adapted to Laravel + Vue. These are **templates** — copy and tune per project.

TestOps is part of the core process and applies to every project.

```
docs/testops/
├── README.md                # this file
├── TESTING_STRATEGY.md      # layers + policy, tuned at onboarding
├── MERGE_AND_ISOLATION.md   # branch/merge policy, CI gates
├── SMOKE_SPEC_TEMPLATE.md   # copy to smoke-specs/<area>.md
└── smoke-specs/<area>.md    # one per product area shipping to users
```

## Rules

1. `qa-planner` owns smoke specs; each user-facing product area has one.
2. The smoke pack runs against every merge candidate; red smoke blocks merge. (Playwright smoke is run in the Cursor/agent environment per `docs/process/pipeline.md`; CI runs the static/unit/integration gates.)
3. Smoke specs are runner-agnostic scenario descriptions; the runner comes from `qa-e2e-browser-tests` / `qa-executor-phpunit`.
4. Rows marked `manual` need a human or browser-agent check — automation alone cannot pass them.
5. Smoke IDs: `SM-*` (legacy `SMK-*` tolerated); PHPUnit integration IDs `IT-*`; see `docs/process/traceability.md`.
