# Token baseline

> Файл генерируется: `python3 scripts/ci/token-baseline.py --write`. Не править вручную.  
> Оценщик: **approx (ASCII/4 + non-ASCII/2)**. Это оценка, а не биллинг; важна динамика между PR.  
> Fingerprint: `512d8f96a654`

## Итого

| Показатель | Токены |
| --- | ---: |
| **Always-on контекст (в каждом запросе)** | **6884** |
| — always-правила (`alwaysApply: true`) | 1312 |
| — каталог агентов (name+description, 37 шт.) | 1455 |
| — каталог навыков (name+description, 63 шт.) | 4117 |
| — description requestable-правил | 0 |
| — AGENTS.md | 0 |
| Тела агентов (по требованию, все вместе) | 16995 |
| Тела SKILL.md (по требованию, все вместе) | 77457 |
| Доп. файлы навыков (rules/, references) | 17275 |
| Glob/requestable-правила, тела | 3859 |

## Правила `.cursor/rules`

| Правило | Режим | Токены |
| --- | --- | ---: |
| `laravel-docker-compose.mdc` | always | 596 |
| `shell-scripts-durable.mdc` | always | 497 |
| `frontend-cache-clear.mdc` | always | 219 |
| `search-index-full-rebuild.mdc` | glob | 725 |
| `architecture-load-and-capacity.mdc` | glob | 700 |
| `deploy-local-first.mdc` | glob | 617 |
| `feature-plan-artifacts.mdc` | glob | 616 |
| `docs-commit-after-agreement.mdc` | glob | 578 |
| `design-concept-compliance.mdc` | glob | 364 |
| `tailwind-canonical-classes.mdc` | glob | 259 |

## Агенты `.cursor/agents`

| Агент | Тело | В каталоге |
| --- | ---: | ---: |
| `pipeline-orchestrator` | 2242 | 94 |
| `qa-auditor` | 1234 | 36 |
| `frontend-designer-coder` | 996 | 92 |
| `qa-planner` | 896 | 55 |
| `skill-factory` | 818 | 62 |
| `qa-generator` | 805 | 57 |
| `requirements-auditor` | 625 | 30 |
| `frontend-generator` | 623 | 35 |
| `frontend-auditor` | 568 | 28 |
| `design-auditor` | 567 | 28 |
| `visual-qa-reviewer` | 543 | 58 |
| `backend-auditor` | 469 | 29 |
| `requirements-generator` | 438 | 36 |
| `requirements-planner` | 430 | 35 |
| `backend-generator` | 427 | 34 |
| `design-generator` | 422 | 34 |
| `infrastructure-auditor` | 358 | 35 |
| `backend-planner` | 352 | 32 |
| `design-planner` | 347 | 33 |
| `infrastructure-generator` | 345 | 46 |
| `architecture-generator` | 344 | 45 |
| `architecture-auditor` | 307 | 30 |
| `architecture-planner` | 296 | 45 |
| `frontend-planner` | 279 | 33 |
| `infrastructure-planner` | 252 | 40 |
| `contracts-auditor` | 233 | 27 |
| `runtime-auditor` | 233 | 26 |
| `runtime-generator` | 193 | 34 |
| `release-auditor` | 189 | 25 |
| `intake-auditor` | 178 | 24 |
| `intake-generator` | 171 | 33 |
| `intake-planner` | 166 | 35 |
| `contracts-planner` | 151 | 32 |
| `release-planner` | 147 | 36 |
| `contracts-generator` | 127 | 36 |
| `release-generator` | 119 | 29 |
| `runtime-planner` | 105 | 36 |

## Навыки `.cursor/skills`

| Навык | SKILL.md | В каталоге | Доп. файлы |
| --- | ---: | ---: | ---: |
| `laravel-best-practices` | 2278 | 158 | 14547 |
| `requirements-architecture-management` | 5506 | 121 | 0 |
| `vps-ci-cd-delivery` | 2542 | 78 | 804 |
| `qa-testing-workflow` | 2836 | 128 | 0 |
| `application-security-gate` | 2680 | 67 | 0 |
| `mockup-element-sverka` | 2625 | 109 | 0 |
| `qa-executor-phpunit` | 2531 | 65 | 0 |
| `architecture-decision-engine` | 2165 | 48 | 116 |
| `docker-compose-runtime-preflight` | 2212 | 65 | 0 |
| `visual-qa-gate` | 2154 | 72 | 0 |
| `ux-heuristic-audit` | 2040 | 111 | 0 |
| `pre-commit-quality-gates` | 1887 | 133 | 0 |
| `design-consistency-audit` | 814 | 49 | 922 |
| `triad-agent-governance` | 1732 | 42 | 0 |
| `vps-deploy-integration-gate` | 1650 | 59 | 0 |
| `fortify-development` | 1562 | 243 | 0 |
| `qa-bootstrap-gate` | 1516 | 70 | 0 |
| `contracts-quality-gate` | 1230 | 45 | 188 |
| `laravel-backend-delivery` | 1392 | 104 | 0 |
| `infrastructure-compose-delivery` | 1352 | 75 | 0 |
| `design-concept-compliance` | 1339 | 68 | 0 |
| `skill-factory` | 1272 | 83 | 0 |
| `design-screen-recipe` | 1192 | 74 | 0 |
| `qa-e2e-browser-tests` | 1146 | 48 | 0 |
| `pipeline-architecture-governance` | 1130 | 55 | 0 |
| `ci-workflow-delivery` | 1126 | 72 | 0 |
| `tailwindcss-development` | 1116 | 176 | 0 |
| `architecture-threat-boundaries` | 1090 | 36 | 0 |
| `qa-integration-testing-laravel` | 1057 | 64 | 0 |
| `architecture-nfr-profile` | 1043 | 40 | 0 |
| `epic-recognition` | 1034 | 65 | 0 |
| `design-system-delivery` | 1022 | 61 | 0 |
| `platform-security-baseline` | 1001 | 39 | 0 |
| `backend-docker-integration-gate` | 995 | 50 | 0 |
| `planner-scope-guardrails` | 870 | 38 | 122 |
| `frontend-designer-entry` | 979 | 93 | 0 |
| `runtime-evidence-pack` | 858 | 44 | 119 |
| `design-live-consistency` | 974 | 61 | 0 |
| `requirements-discovery-pack` | 966 | 41 | 0 |
| `qa-regression-smoke-pack` | 940 | 43 | 0 |
| `implementation-contract-safety` | 938 | 41 | 0 |
| `vue-frontend-delivery` | 918 | 48 | 0 |
| `auditor-fail-closed` | 799 | 37 | 107 |
| `change-integration` | 883 | 35 | 0 |
| `qa-contract-verification` | 835 | 48 | 0 |
| `git-branch-handoff-preflight` | 831 | 49 | 0 |
| `frontend-docker-integration-gate` | 783 | 51 | 0 |
| `release-risk-closure` | 637 | 36 | 118 |
| `qa-nfr-checks` | 754 | 37 | 0 |
| `design-spec-quality-gate` | 730 | 54 | 0 |
| `intake-bootstrap` | 723 | 56 | 0 |
| `vue-testing-and-smoke-gate` | 628 | 46 | 0 |
| `backend-db-safety-gate` | 442 | 39 | 123 |
| `frontend-contract-regression` | 454 | 35 | 109 |
| `vue-performance-and-reactivity` | 543 | 54 | 0 |
| `vue-inertia-contract-safety` | 534 | 47 | 0 |
| `vue-component-architecture` | 523 | 42 | 0 |
| `observability-platform-gate` | 499 | 89 | 0 |
| `manual-e2e-stack-tester` | 384 | 60 | 0 |
| `vue-ui-decomposition` | 232 | 34 | 0 |
| `vue-ux-states-checklist` | 218 | 34 | 0 |
| `vue-list-performance` | 165 | 24 | 0 |
| `vue-a11y-patterns` | 150 | 28 | 0 |

