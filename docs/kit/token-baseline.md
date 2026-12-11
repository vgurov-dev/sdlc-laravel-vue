# Token baseline

> Файл генерируется: `python3 scripts/ci/token-baseline.py --write`. Не править вручную.  
> Оценщик: **approx (ASCII/4 + non-ASCII/2)**. Это оценка, а не биллинг; важна динамика между PR.  
> Fingerprint: `d27e57ad7ccf`

## Итого

| Показатель | Токены |
| --- | ---: |
| **Always-on контекст (в каждом запросе)** | **6033** |
| — always-правила (`alwaysApply: true`) | 815 |
| — каталог агентов (name+description, 13 шт.) | 594 |
| — каталог навыков (name+description, 52 шт.) | 3347 |
| — description requestable-правил | 0 |
| — AGENTS.example.md (шаблон AGENTS.md кита) | 1277 |
| Тела агентов (по требованию, все вместе) | 12604 |
| Тела SKILL.md (по требованию, все вместе) | 62954 |
| Доп. файлы навыков (rules/, references) | 16872 |
| Glob/requestable-правила, тела | 4363 |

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
| `feature-plan-artifacts.mdc` | glob | 384 |
| `tailwind-canonical-classes.mdc` | glob | 259 |
| `model-routing.mdc` | glob | 169 |

## Агенты `.cursor/agents`

| Агент | Тело | В каталоге |
| --- | ---: | ---: |
| `code-gate` | 2100 | 42 |
| `pipeline-orchestrator` | 1955 | 99 |
| `qa-author` | 1649 | 42 |
| `spec-gate` | 1267 | 36 |
| `architect` | 803 | 34 |
| `skill-factory` | 802 | 62 |
| `backend-dev` | 725 | 37 |
| `frontend-dev` | 700 | 34 |
| `acceptance-gate` | 659 | 39 |
| `spec-author` | 597 | 43 |
| `design-author` | 519 | 33 |
| `infra-author` | 495 | 36 |
| `visual-qa-reviewer` | 333 | 57 |

## Навыки `.cursor/skills`

| Навык | SKILL.md | В каталоге | Доп. файлы |
| --- | ---: | ---: | ---: |
| `laravel-best-practices` | 2278 | 158 | 14376 |
| `qa-automated-tests` | 4296 | 72 | 0 |
| `qa-workflow` | 4098 | 43 | 0 |
| `vps-ci-cd-delivery` | 2532 | 78 | 801 |
| `application-security-gate` | 2663 | 66 | 0 |
| `architecture-decision-engine` | 2174 | 47 | 116 |
| `docker-compose-runtime-preflight` | 2193 | 65 | 0 |
| `qa-e2e-smoke` | 2041 | 46 | 0 |
| `pre-commit-quality-gates` | 1890 | 133 | 0 |
| `vps-deploy-integration-gate` | 1642 | 59 | 0 |
| `fortify-development` | 1557 | 243 | 0 |
| `design-audit` | 507 | 60 | 926 |
| `filament-livewire-patterns` | 1410 | 38 | 0 |
| `contracts-quality-gate` | 1210 | 43 | 188 |
| `laravel-backend-delivery` | 1394 | 106 | 0 |
| `infrastructure-compose-delivery` | 1345 | 75 | 0 |
| `skill-factory` | 1266 | 83 | 0 |
| `pipeline-architecture-governance` | 1144 | 55 | 0 |
| `ci-workflow-delivery` | 1119 | 72 | 0 |
| `architecture-threat-boundaries` | 1110 | 36 | 0 |
| `requirements-architecture-management` | 1087 | 64 | 0 |
| `redis-queues-and-cache` | 1085 | 42 | 0 |
| `architecture-nfr-profile` | 1058 | 40 | 0 |
| `data-spec-contract` | 1037 | 100 | 0 |
| `backend-docker-integration-gate` | 994 | 50 | 0 |
| `platform-security-baseline` | 990 | 39 | 0 |
| `tailwindcss-development` | 988 | 54 | 0 |
| `runtime-evidence-pack` | 868 | 42 | 119 |
| `requirements-discovery-pack` | 981 | 41 | 0 |
| `ux-heuristic-audit` | 946 | 81 | 0 |
| `gate-fail-closed` | 822 | 45 | 106 |
| `design-spec` | 924 | 81 | 0 |
| `implementation-contract-safety` | 922 | 41 | 0 |
| `vue-frontend-delivery` | 908 | 47 | 0 |
| `visual-qa-gate` | 883 | 80 | 0 |
| `change-integration` | 874 | 35 | 0 |
| `acceptance-verification` | 845 | 101 | 0 |
| `git-branch-handoff-preflight` | 815 | 47 | 0 |
| `frontend-docker-integration-gate` | 783 | 51 | 0 |
| `qa-nfr-checks` | 746 | 37 | 0 |
| `ui-probes` | 735 | 97 | 0 |
| `release-risk-closure` | 612 | 35 | 117 |
| `intake-bootstrap` | 679 | 54 | 0 |
| `vue-performance-and-reactivity` | 638 | 54 | 0 |
| `vue-component-architecture` | 629 | 42 | 0 |
| `vue-testing-and-smoke-gate` | 628 | 46 | 0 |
| `backend-db-safety-gate` | 456 | 39 | 123 |
| `vue-inertia-contract-safety` | 534 | 47 | 0 |
| `ui-states` | 503 | 60 | 0 |
| `observability-platform-gate` | 498 | 89 | 0 |
| `manual-e2e-stack-tester` | 380 | 60 | 0 |
| `vue-a11y-patterns` | 237 | 28 | 0 |

