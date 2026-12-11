# Token baseline

> Файл генерируется: `python3 scripts/ci/token-baseline.py --write`. Не править вручную.  
> Оценщик: **approx (ASCII/4 + non-ASCII/2)**. Это оценка, а не биллинг; важна динамика между PR.  
> Fingerprint: `35028b158700`

## Итого

| Показатель | Токены |
| --- | ---: |
| **Always-on контекст (в каждом запросе)** | **6648** |
| — always-правила (`alwaysApply: true`) | 1312 |
| — каталог агентов (name+description, 39 шт.) | 1566 |
| — каталог навыков (name+description, 57 шт.) | 3770 |
| — description requestable-правил | 0 |
| — AGENTS.md | 0 |
| Тела агентов (по требованию, все вместе) | 16928 |
| Тела SKILL.md (по требованию, все вместе) | 69280 |
| Доп. файлы навыков (rules/, references) | 17173 |
| Glob/requestable-правила, тела | 4086 |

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
| `design-concept-compliance.mdc` | glob | 436 |
| `tailwind-canonical-classes.mdc` | glob | 259 |
| `model-routing.mdc` | glob | 155 |

## Агенты `.cursor/agents`

| Агент | Тело | В каталоге |
| --- | ---: | ---: |
| `pipeline-orchestrator` | 2379 | 94 |
| `qa-auditor` | 1311 | 36 |
| `qa-planner` | 899 | 55 |
| `skill-factory` | 822 | 62 |
| `qa-generator` | 810 | 57 |
| `requirements-auditor` | 629 | 30 |
| `frontend-generator` | 591 | 35 |
| `frontend-auditor` | 537 | 44 |
| `backend-auditor` | 528 | 29 |
| `backend-generator` | 465 | 34 |
| `requirements-generator` | 441 | 36 |
| `requirements-planner` | 433 | 35 |
| `architecture-generator` | 423 | 45 |
| `design-auditor` | 394 | 42 |
| `infrastructure-auditor` | 361 | 35 |
| `design-generator` | 358 | 34 |
| `backend-planner` | 351 | 32 |
| `infrastructure-generator` | 349 | 46 |
| `visual-qa-reviewer` | 337 | 59 |
| `architecture-auditor` | 311 | 30 |
| `acceptance-auditor` | 302 | 51 |
| `architecture-planner` | 300 | 45 |
| `contracts-auditor` | 299 | 27 |
| `acceptance-planner` | 279 | 62 |
| `acceptance-generator` | 276 | 59 |
| `frontend-planner` | 276 | 33 |
| `design-planner` | 263 | 33 |
| `infrastructure-planner` | 256 | 40 |
| `runtime-auditor` | 237 | 26 |
| `runtime-generator` | 198 | 34 |
| `contracts-planner` | 194 | 32 |
| `release-auditor` | 192 | 25 |
| `contracts-generator` | 189 | 36 |
| `intake-auditor` | 182 | 24 |
| `intake-generator` | 174 | 33 |
| `intake-planner` | 170 | 35 |
| `release-generator` | 153 | 29 |
| `release-planner` | 151 | 36 |
| `runtime-planner` | 108 | 36 |

## Навыки `.cursor/skills`

| Навык | SKILL.md | В каталоге | Доп. файлы |
| --- | ---: | ---: | ---: |
| `laravel-best-practices` | 2278 | 158 | 14547 |
| `requirements-architecture-management` | 5506 | 121 | 0 |
| `vps-ci-cd-delivery` | 2542 | 78 | 804 |
| `qa-testing-workflow` | 2836 | 128 | 0 |
| `application-security-gate` | 2680 | 67 | 0 |
| `qa-executor-phpunit` | 2531 | 65 | 0 |
| `architecture-decision-engine` | 2207 | 48 | 116 |
| `docker-compose-runtime-preflight` | 2212 | 65 | 0 |
| `pre-commit-quality-gates` | 1887 | 133 | 0 |
| `triad-agent-governance` | 1733 | 42 | 0 |
| `vps-deploy-integration-gate` | 1650 | 59 | 0 |
| `fortify-development` | 1562 | 243 | 0 |
| `qa-bootstrap-gate` | 1516 | 70 | 0 |
| `design-audit` | 534 | 60 | 929 |
| `contracts-quality-gate` | 1230 | 45 | 188 |
| `laravel-backend-delivery` | 1392 | 104 | 0 |
| `infrastructure-compose-delivery` | 1352 | 75 | 0 |
| `skill-factory` | 1272 | 83 | 0 |
| `qa-e2e-browser-tests` | 1146 | 48 | 0 |
| `ci-workflow-delivery` | 1126 | 72 | 0 |
| `architecture-threat-boundaries` | 1121 | 36 | 0 |
| `pipeline-architecture-governance` | 1111 | 55 | 0 |
| `architecture-nfr-profile` | 1072 | 40 | 0 |
| `qa-integration-testing-laravel` | 1057 | 64 | 0 |
| `data-spec-contract` | 1034 | 100 | 0 |
| `epic-recognition` | 1034 | 65 | 0 |
| `platform-security-baseline` | 1001 | 39 | 0 |
| `backend-docker-integration-gate` | 995 | 50 | 0 |
| `tailwindcss-development` | 994 | 54 | 0 |
| `planner-scope-guardrails` | 870 | 38 | 122 |
| `runtime-evidence-pack` | 858 | 44 | 119 |
| `ux-heuristic-audit` | 972 | 83 | 0 |
| `requirements-discovery-pack` | 966 | 41 | 0 |
| `design-spec` | 955 | 76 | 0 |
| `qa-regression-smoke-pack` | 940 | 43 | 0 |
| `vue-frontend-delivery` | 930 | 48 | 0 |
| `implementation-contract-safety` | 928 | 41 | 0 |
| `auditor-fail-closed` | 799 | 37 | 107 |
| `change-integration` | 883 | 35 | 0 |
| `visual-qa-gate` | 879 | 77 | 0 |
| `acceptance-verification` | 857 | 97 | 0 |
| `qa-contract-verification` | 835 | 48 | 0 |
| `git-branch-handoff-preflight` | 831 | 49 | 0 |
| `frontend-docker-integration-gate` | 783 | 51 | 0 |
| `release-risk-closure` | 637 | 36 | 118 |
| `qa-nfr-checks` | 754 | 37 | 0 |
| `ui-probes` | 738 | 98 | 0 |
| `intake-bootstrap` | 723 | 56 | 0 |
| `vue-performance-and-reactivity` | 647 | 54 | 0 |
| `vue-component-architecture` | 632 | 42 | 0 |
| `vue-testing-and-smoke-gate` | 628 | 46 | 0 |
| `backend-db-safety-gate` | 442 | 39 | 123 |
| `vue-inertia-contract-safety` | 534 | 47 | 0 |
| `ui-states` | 526 | 63 | 0 |
| `observability-platform-gate` | 499 | 89 | 0 |
| `manual-e2e-stack-tester` | 384 | 60 | 0 |
| `vue-a11y-patterns` | 239 | 28 | 0 |

