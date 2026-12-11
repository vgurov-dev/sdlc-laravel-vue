# Token baseline

> Файл генерируется: `python3 scripts/ci/token-baseline.py --write`. Не править вручную.  
> Оценщик: **approx (ASCII/4 + non-ASCII/2)**. Это оценка, а не биллинг; важна динамика между PR.  
> Fingerprint: `0fe2befd552b`

## Итого

| Показатель | Токены |
| --- | ---: |
| **Always-on контекст (в каждом запросе)** | **7199** |
| — always-правила (`alwaysApply: true`) | 815 |
| — каталог агентов (name+description, 39 шт.) | 1566 |
| — каталог навыков (name+description, 55 шт.) | 3546 |
| — description requestable-правил | 0 |
| — AGENTS.example.md (шаблон AGENTS.md кита) | 1272 |
| Тела агентов (по требованию, все вместе) | 16901 |
| Тела SKILL.md (по требованию, все вместе) | 71462 |
| Доп. файлы навыков (rules/, references) | 17173 |
| Glob/requestable-правила, тела | 4600 |

## Правила `.cursor/rules`

| Правило | Режим | Токены |
| --- | --- | ---: |
| `laravel-docker-compose.mdc` | always | 596 |
| `frontend-cache-clear.mdc` | always | 219 |
| `search-index-full-rebuild.mdc` | glob | 725 |
| `architecture-load-and-capacity.mdc` | glob | 700 |
| `deploy-local-first.mdc` | glob | 617 |
| `feature-plan-artifacts.mdc` | glob | 616 |
| `docs-commit-after-agreement.mdc` | glob | 578 |
| `shell-scripts-durable.mdc` | glob | 499 |
| `design-concept-compliance.mdc` | glob | 436 |
| `tailwind-canonical-classes.mdc` | glob | 259 |
| `model-routing.mdc` | glob | 170 |

## Агенты `.cursor/agents`

| Агент | Тело | В каталоге |
| --- | ---: | ---: |
| `pipeline-orchestrator` | 2465 | 94 |
| `qa-auditor` | 1298 | 36 |
| `qa-planner` | 892 | 55 |
| `skill-factory` | 823 | 62 |
| `qa-generator` | 773 | 57 |
| `requirements-auditor` | 625 | 30 |
| `frontend-generator` | 591 | 35 |
| `frontend-auditor` | 533 | 44 |
| `backend-auditor` | 524 | 29 |
| `backend-generator` | 465 | 34 |
| `requirements-generator` | 443 | 36 |
| `requirements-planner` | 433 | 35 |
| `architecture-generator` | 423 | 45 |
| `design-auditor` | 391 | 42 |
| `infrastructure-auditor` | 358 | 35 |
| `design-generator` | 355 | 34 |
| `backend-planner` | 351 | 32 |
| `infrastructure-generator` | 347 | 46 |
| `visual-qa-reviewer` | 339 | 59 |
| `architecture-auditor` | 308 | 30 |
| `architecture-planner` | 300 | 45 |
| `acceptance-auditor` | 299 | 51 |
| `contracts-auditor` | 296 | 27 |
| `frontend-planner` | 276 | 33 |
| `acceptance-generator` | 274 | 59 |
| `acceptance-planner` | 273 | 62 |
| `design-planner` | 253 | 33 |
| `infrastructure-planner` | 250 | 40 |
| `runtime-auditor` | 234 | 26 |
| `runtime-generator` | 198 | 34 |
| `contracts-planner` | 194 | 32 |
| `contracts-generator` | 192 | 36 |
| `release-auditor` | 190 | 25 |
| `intake-auditor` | 180 | 24 |
| `intake-generator` | 176 | 33 |
| `intake-planner` | 171 | 35 |
| `release-generator` | 153 | 29 |
| `release-planner` | 145 | 36 |
| `runtime-planner` | 110 | 36 |

## Навыки `.cursor/skills`

| Навык | SKILL.md | В каталоге | Доп. файлы |
| --- | ---: | ---: | ---: |
| `laravel-best-practices` | 2278 | 158 | 14547 |
| `requirements-architecture-management` | 5484 | 121 | 0 |
| `qa-automated-tests` | 4389 | 72 | 0 |
| `qa-workflow` | 4205 | 44 | 0 |
| `vps-ci-cd-delivery` | 2542 | 78 | 804 |
| `application-security-gate` | 2674 | 67 | 0 |
| `architecture-decision-engine` | 2207 | 48 | 116 |
| `docker-compose-runtime-preflight` | 2212 | 65 | 0 |
| `qa-e2e-smoke` | 2085 | 46 | 0 |
| `pre-commit-quality-gates` | 1885 | 133 | 0 |
| `triad-agent-governance` | 1735 | 42 | 0 |
| `vps-deploy-integration-gate` | 1650 | 59 | 0 |
| `fortify-development` | 1562 | 243 | 0 |
| `design-audit` | 534 | 60 | 929 |
| `contracts-quality-gate` | 1230 | 45 | 188 |
| `filament-livewire-patterns` | 1411 | 38 | 0 |
| `laravel-backend-delivery` | 1391 | 104 | 0 |
| `infrastructure-compose-delivery` | 1352 | 75 | 0 |
| `skill-factory` | 1273 | 83 | 0 |
| `ci-workflow-delivery` | 1126 | 72 | 0 |
| `architecture-threat-boundaries` | 1121 | 36 | 0 |
| `pipeline-architecture-governance` | 1111 | 55 | 0 |
| `redis-queues-and-cache` | 1085 | 42 | 0 |
| `architecture-nfr-profile` | 1069 | 40 | 0 |
| `data-spec-contract` | 1035 | 100 | 0 |
| `epic-recognition` | 1003 | 65 | 0 |
| `platform-security-baseline` | 1001 | 39 | 0 |
| `backend-docker-integration-gate` | 995 | 50 | 0 |
| `tailwindcss-development` | 994 | 54 | 0 |
| `planner-scope-guardrails` | 870 | 38 | 122 |
| `runtime-evidence-pack` | 858 | 44 | 119 |
| `requirements-discovery-pack` | 973 | 41 | 0 |
| `ux-heuristic-audit` | 972 | 83 | 0 |
| `design-spec` | 951 | 76 | 0 |
| `implementation-contract-safety` | 928 | 41 | 0 |
| `vue-frontend-delivery` | 924 | 48 | 0 |
| `auditor-fail-closed` | 795 | 37 | 107 |
| `visual-qa-gate` | 884 | 77 | 0 |
| `change-integration` | 883 | 35 | 0 |
| `acceptance-verification` | 832 | 97 | 0 |
| `git-branch-handoff-preflight` | 831 | 49 | 0 |
| `frontend-docker-integration-gate` | 783 | 51 | 0 |
| `qa-nfr-checks` | 756 | 37 | 0 |
| `ui-probes` | 738 | 98 | 0 |
| `intake-bootstrap` | 722 | 56 | 0 |
| `release-risk-closure` | 593 | 36 | 118 |
| `vue-performance-and-reactivity` | 647 | 54 | 0 |
| `vue-component-architecture` | 632 | 42 | 0 |
| `vue-testing-and-smoke-gate` | 628 | 46 | 0 |
| `backend-db-safety-gate` | 442 | 39 | 123 |
| `vue-inertia-contract-safety` | 534 | 47 | 0 |
| `ui-states` | 526 | 63 | 0 |
| `observability-platform-gate` | 499 | 89 | 0 |
| `manual-e2e-stack-tester` | 383 | 60 | 0 |
| `vue-a11y-patterns` | 239 | 28 | 0 |

