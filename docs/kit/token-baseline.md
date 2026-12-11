# Token baseline

> Файл генерируется: `python3 scripts/ci/token-baseline.py --write`. Не править вручную.  
> Оценщик: **approx (ASCII/4 + non-ASCII/2)**. Это оценка, а не биллинг; важна динамика между PR.  
> Fingerprint: `270cdca05b42`

## Итого

| Показатель | Токены |
| --- | ---: |
| **Always-on контекст (в каждом запросе)** | **6029** |
| — always-правила (`alwaysApply: true`) | 815 |
| — каталог агентов (name+description, 13 шт.) | 595 |
| — каталог навыков (name+description, 52 шт.) | 3341 |
| — description requestable-правил | 0 |
| — AGENTS.example.md (шаблон AGENTS.md кита) | 1278 |
| Тела агентов (по требованию, все вместе) | 12610 |
| Тела SKILL.md (по требованию, все вместе) | 63212 |
| Доп. файлы навыков (rules/, references) | 16872 |
| Glob/requestable-правила, тела | 4364 |

## Правила `.cursor/rules`

| Правило | Режим | Токены |
| --- | --- | ---: |
| `laravel-docker-compose.mdc` | always | 596 |
| `frontend-cache-clear.mdc` | always | 219 |
| `search-index-full-rebuild.mdc` | glob | 725 |
| `architecture-load-and-capacity.mdc` | glob | 697 |
| `deploy-local-first.mdc` | glob | 615 |
| `docs-commit-after-agreement.mdc` | glob | 578 |
| `shell-scripts-durable.mdc` | glob | 498 |
| `design-concept-compliance.mdc` | glob | 438 |
| `feature-plan-artifacts.mdc` | glob | 385 |
| `tailwind-canonical-classes.mdc` | glob | 259 |
| `model-routing.mdc` | glob | 169 |

## Агенты `.cursor/agents`

| Агент | Тело | В каталоге |
| --- | ---: | ---: |
| `code-gate` | 2101 | 42 |
| `pipeline-orchestrator` | 1957 | 100 |
| `qa-author` | 1648 | 42 |
| `spec-gate` | 1267 | 36 |
| `skill-factory` | 804 | 62 |
| `architect` | 803 | 34 |
| `backend-dev` | 725 | 37 |
| `frontend-dev` | 700 | 34 |
| `acceptance-gate` | 660 | 39 |
| `spec-author` | 597 | 43 |
| `design-author` | 519 | 33 |
| `infra-author` | 495 | 36 |
| `visual-qa-reviewer` | 334 | 57 |

## Навыки `.cursor/skills`

| Навык | SKILL.md | В каталоге | Доп. файлы |
| --- | ---: | ---: | ---: |
| `laravel-best-practices` | 2278 | 158 | 14376 |
| `qa-automated-tests` | 4349 | 72 | 0 |
| `qa-workflow` | 4140 | 43 | 0 |
| `vps-ci-cd-delivery` | 2532 | 78 | 801 |
| `application-security-gate` | 2666 | 66 | 0 |
| `architecture-decision-engine` | 2174 | 47 | 116 |
| `docker-compose-runtime-preflight` | 2193 | 65 | 0 |
| `qa-e2e-smoke` | 2086 | 46 | 0 |
| `pre-commit-quality-gates` | 1890 | 133 | 0 |
| `vps-deploy-integration-gate` | 1642 | 59 | 0 |
| `fortify-development` | 1557 | 243 | 0 |
| `design-audit` | 523 | 59 | 926 |
| `filament-livewire-patterns` | 1410 | 38 | 0 |
| `contracts-quality-gate` | 1210 | 43 | 188 |
| `laravel-backend-delivery` | 1394 | 106 | 0 |
| `infrastructure-compose-delivery` | 1347 | 75 | 0 |
| `skill-factory` | 1266 | 83 | 0 |
| `pipeline-architecture-governance` | 1144 | 55 | 0 |
| `ci-workflow-delivery` | 1119 | 72 | 0 |
| `architecture-threat-boundaries` | 1110 | 36 | 0 |
| `requirements-architecture-management` | 1088 | 64 | 0 |
| `redis-queues-and-cache` | 1085 | 42 | 0 |
| `architecture-nfr-profile` | 1058 | 40 | 0 |
| `data-spec-contract` | 1037 | 100 | 0 |
| `backend-docker-integration-gate` | 994 | 50 | 0 |
| `platform-security-baseline` | 990 | 39 | 0 |
| `tailwindcss-development` | 988 | 54 | 0 |
| `runtime-evidence-pack` | 868 | 42 | 119 |
| `requirements-discovery-pack` | 981 | 41 | 0 |
| `ux-heuristic-audit` | 948 | 81 | 0 |
| `design-spec` | 940 | 81 | 0 |
| `implementation-contract-safety` | 922 | 41 | 0 |
| `vue-frontend-delivery` | 908 | 47 | 0 |
| `auditor-fail-closed` | 795 | 37 | 106 |
| `visual-qa-gate` | 890 | 80 | 0 |
| `change-integration` | 874 | 35 | 0 |
| `acceptance-verification` | 844 | 102 | 0 |
| `git-branch-handoff-preflight` | 816 | 47 | 0 |
| `frontend-docker-integration-gate` | 783 | 51 | 0 |
| `qa-nfr-checks` | 756 | 37 | 0 |
| `release-risk-closure` | 622 | 35 | 117 |
| `ui-probes` | 735 | 97 | 0 |
| `intake-bootstrap` | 720 | 56 | 0 |
| `vue-performance-and-reactivity` | 647 | 54 | 0 |
| `vue-component-architecture` | 638 | 42 | 0 |
| `vue-testing-and-smoke-gate` | 628 | 46 | 0 |
| `backend-db-safety-gate` | 456 | 39 | 123 |
| `vue-inertia-contract-safety` | 534 | 47 | 0 |
| `ui-states` | 522 | 60 | 0 |
| `observability-platform-gate` | 498 | 89 | 0 |
| `manual-e2e-stack-tester` | 380 | 60 | 0 |
| `vue-a11y-patterns` | 237 | 28 | 0 |

