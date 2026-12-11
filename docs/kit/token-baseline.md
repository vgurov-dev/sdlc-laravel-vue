# Token baseline

> Файл генерируется: `python3 scripts/ci/token-baseline.py --write`. Не править вручную.  
> Оценщик: **approx (ASCII/4 + non-ASCII/2)**. Это оценка, а не биллинг; важна динамика между PR.  
> Fingerprint: `e5308b7080c3`

## Итого

| Показатель | Токены |
| --- | ---: |
| **Always-on контекст (в каждом запросе)** | **7181** |
| — always-правила (`alwaysApply: true`) | 815 |
| — каталог агентов (name+description, 39 шт.) | 1591 |
| — каталог навыков (name+description, 55 шт.) | 3503 |
| — description requestable-правил | 0 |
| — AGENTS.example.md (шаблон AGENTS.md кита) | 1272 |
| Тела агентов (по требованию, все вместе) | 16405 |
| Тела SKILL.md (по требованию, все вместе) | 67155 |
| Доп. файлы навыков (rules/, references) | 17173 |
| Glob/requestable-правила, тела | 4381 |

## Правила `.cursor/rules`

| Правило | Режим | Токены |
| --- | --- | ---: |
| `laravel-docker-compose.mdc` | always | 596 |
| `frontend-cache-clear.mdc` | always | 219 |
| `search-index-full-rebuild.mdc` | glob | 725 |
| `architecture-load-and-capacity.mdc` | glob | 710 |
| `deploy-local-first.mdc` | glob | 617 |
| `docs-commit-after-agreement.mdc` | glob | 578 |
| `shell-scripts-durable.mdc` | glob | 499 |
| `design-concept-compliance.mdc` | glob | 438 |
| `feature-plan-artifacts.mdc` | glob | 385 |
| `tailwind-canonical-classes.mdc` | glob | 259 |
| `model-routing.mdc` | glob | 170 |

## Агенты `.cursor/agents`

| Агент | Тело | В каталоге |
| --- | ---: | ---: |
| `pipeline-orchestrator` | 2490 | 101 |
| `qa-auditor` | 1151 | 39 |
| `skill-factory` | 821 | 62 |
| `qa-planner` | 792 | 54 |
| `qa-generator` | 744 | 59 |
| `frontend-generator` | 589 | 35 |
| `frontend-auditor` | 532 | 44 |
| `backend-auditor` | 525 | 29 |
| `requirements-auditor` | 510 | 30 |
| `backend-generator` | 465 | 34 |
| `architecture-generator` | 420 | 45 |
| `design-auditor` | 388 | 42 |
| `requirements-generator` | 381 | 45 |
| `requirements-planner` | 369 | 35 |
| `design-generator` | 359 | 34 |
| `infrastructure-auditor` | 355 | 35 |
| `backend-planner` | 353 | 32 |
| `infrastructure-generator` | 347 | 46 |
| `visual-qa-reviewer` | 339 | 59 |
| `architecture-auditor` | 307 | 30 |
| `acceptance-auditor` | 302 | 51 |
| `architecture-planner` | 300 | 45 |
| `contracts-auditor` | 296 | 27 |
| `frontend-planner` | 276 | 33 |
| `acceptance-planner` | 253 | 62 |
| `design-planner` | 253 | 33 |
| `acceptance-generator` | 252 | 59 |
| `infrastructure-planner` | 245 | 40 |
| `runtime-auditor` | 240 | 26 |
| `release-auditor` | 223 | 30 |
| `runtime-generator` | 198 | 34 |
| `contracts-generator` | 192 | 36 |
| `contracts-planner` | 191 | 32 |
| `intake-auditor` | 185 | 24 |
| `intake-generator` | 176 | 33 |
| `intake-planner` | 171 | 35 |
| `release-generator` | 160 | 29 |
| `release-planner` | 145 | 36 |
| `runtime-planner` | 110 | 36 |

## Навыки `.cursor/skills`

| Навык | SKILL.md | В каталоге | Доп. файлы |
| --- | ---: | ---: | ---: |
| `laravel-best-practices` | 2278 | 158 | 14548 |
| `qa-automated-tests` | 4355 | 72 | 0 |
| `qa-workflow` | 4151 | 43 | 0 |
| `vps-ci-cd-delivery` | 2542 | 78 | 804 |
| `application-security-gate` | 2677 | 67 | 0 |
| `architecture-decision-engine` | 2201 | 48 | 116 |
| `docker-compose-runtime-preflight` | 2212 | 65 | 0 |
| `qa-e2e-smoke` | 2086 | 46 | 0 |
| `pre-commit-quality-gates` | 1890 | 133 | 0 |
| `triad-agent-governance` | 1728 | 42 | 0 |
| `vps-deploy-integration-gate` | 1650 | 59 | 0 |
| `fortify-development` | 1562 | 243 | 0 |
| `design-audit` | 532 | 60 | 928 |
| `contracts-quality-gate` | 1225 | 45 | 188 |
| `filament-livewire-patterns` | 1411 | 38 | 0 |
| `laravel-backend-delivery` | 1396 | 106 | 0 |
| `infrastructure-compose-delivery` | 1352 | 75 | 0 |
| `skill-factory` | 1269 | 83 | 0 |
| `pipeline-architecture-governance` | 1147 | 55 | 0 |
| `ci-workflow-delivery` | 1126 | 72 | 0 |
| `architecture-threat-boundaries` | 1117 | 36 | 0 |
| `requirements-architecture-management` | 1092 | 64 | 0 |
| `redis-queues-and-cache` | 1085 | 42 | 0 |
| `architecture-nfr-profile` | 1066 | 40 | 0 |
| `data-spec-contract` | 1043 | 100 | 0 |
| `epic-recognition` | 1014 | 65 | 0 |
| `platform-security-baseline` | 998 | 39 | 0 |
| `planner-scope-guardrails` | 875 | 38 | 122 |
| `backend-docker-integration-gate` | 995 | 50 | 0 |
| `runtime-evidence-pack` | 876 | 44 | 119 |
| `tailwindcss-development` | 994 | 54 | 0 |
| `requirements-discovery-pack` | 992 | 41 | 0 |
| `ux-heuristic-audit` | 953 | 83 | 0 |
| `design-spec` | 952 | 81 | 0 |
| `implementation-contract-safety` | 930 | 41 | 0 |
| `vue-frontend-delivery` | 921 | 47 | 0 |
| `auditor-fail-closed` | 803 | 37 | 107 |
| `visual-qa-gate` | 895 | 81 | 0 |
| `change-integration` | 883 | 35 | 0 |
| `acceptance-verification` | 856 | 102 | 0 |
| `git-branch-handoff-preflight` | 831 | 49 | 0 |
| `frontend-docker-integration-gate` | 783 | 51 | 0 |
| `qa-nfr-checks` | 756 | 37 | 0 |
| `release-risk-closure` | 623 | 36 | 118 |
| `ui-probes` | 740 | 98 | 0 |
| `intake-bootstrap` | 733 | 56 | 0 |
| `vue-performance-and-reactivity` | 647 | 54 | 0 |
| `vue-component-architecture` | 638 | 42 | 0 |
| `vue-testing-and-smoke-gate` | 628 | 46 | 0 |
| `backend-db-safety-gate` | 460 | 39 | 123 |
| `vue-inertia-contract-safety` | 534 | 47 | 0 |
| `ui-states` | 530 | 63 | 0 |
| `observability-platform-gate` | 499 | 89 | 0 |
| `manual-e2e-stack-tester` | 384 | 60 | 0 |
| `vue-a11y-patterns` | 239 | 28 | 0 |

