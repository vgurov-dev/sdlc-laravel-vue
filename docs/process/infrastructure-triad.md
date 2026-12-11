# Infrastructure triad (`infrastructure`)

**Status:** Activated in `docs/process/config.yaml` (domain order 6). The original rollout history (waves, pilot epic) is not part of this kit.

---

## Зачем

| Сейчас | Проблема |
| --- | --- |
| **runtime** | Проверяет здоровье стека для **фичи** |
| **backend** | Иногда правит compose/CI «заодно» |
| **docs/platform/** | Платформа без triad gate и `events.log` |

**Infrastructure triad** — изменение платформы: Compose, nginx, CI/CD, deploy, observability (scope).

---

## Предлагаемая триада

| Role | Job |
| --- | --- |
| `infrastructure-planner` | Scope: local vs remote, profiles, риски, prerequisites |
| `infrastructure-generator` | Правки в repo root infra + evidence |
| `infrastructure-auditor` | Fail-closed: compose config, CI, optional VPS gate |

### Позиция в pipeline

```mermaid
flowchart LR
  contracts --> infrastructure
  infrastructure --> backend
  infrastructure --> frontend
  backend --> qa
  frontend --> qa
  qa --> runtime
  runtime --> release
```

### Domain order (`config.yaml` — целые числа)

| Order | Domain |
| ---: | --- |
| 1 | intake |
| 2 | requirements |
| 3 | architecture |
| 4 | design |
| 5 | contracts |
| **6** | **infrastructure** |
| 7 | backend (parallel_with: frontend) |
| 7 | frontend |
| 8 | qa |
| 9 | runtime |
| 10 | release |

- **Lane:** `scope` на всех lanes (как `backend` / `frontend`)
- Orchestrator включает triad, если эпик трогает paths из § Ownership ниже

### Gates

| Before | Requires | Notes |
| --- | --- | --- |
| `runtime-generator` | `infrastructure-auditor` → `approved` | **Only if** infra in epic scope — **orchestrator rule** on pilot (not conditional `hard_gate` in `config.yaml`; validator does not support `when:`) |
| `contracts` (any) | `architecture-auditor` → `approved` | unchanged |

### Epic types

| Type | `infrastructure` | Артефакты |
| --- | --- | --- |
| **Feature epic** | `scope` — orchestrator | `docs/epic/<epic>/plans/infrastructure-*/` |
| **Platform epic** | `required` | то же + `docs/platform/specs/` sync |
| **Pure app epic** | `skipped` | записать в `events.log` |
| **CI-only epic** | `required` | backend/frontend `skipped` в `events.log` |

Platform epic: короткий `REQUIREMENTS.md` (цель, AC, non-goals) — не отдельный процесс.

---

## Согласованные решения (baseline kit)

| ID | Решение |
| --- | --- |
| D1 | Order infrastructure = **6**; backend/frontend → 7, qa → 8, runtime → 9, release → 10 |
| D2 | Hard gate infra→runtime: на pilot — **правило orchestrator** в `pipeline.md` / `rules.md`, не conditional в `config.yaml` |
| D3 | CI-only epic: `infrastructure: required`, backend/frontend `skipped` |
| D4 | Hotfix infra без epic: waiver в `events.log` + human note; не для регулярной работы |
| D5 | Merge порядок: **Wave 1 (#37 foundation) → Wave 2 (#28 security CI) → Wave 3 (activation) → Wave 4 (pilot epic)** |
| D6 | Отдельные nginx/docker/grafana skills **не создаём** в Phase A–B |

---

## Ownership (paths)

| Path | Примеры |
| --- | --- |
| `docker-compose*.yml` | новый сервис, profiles |
| `docker/nginx/`, `docker/promtail/`, `docker/grafana/` | nginx, TLS, promtail |
| `docker/php/Dockerfile` | image changes |
| `.github/workflows/` | CI (quality gates only) |
| `scripts/server/`, `scripts/deploy/`, `scripts/ci/` | bootstrap, deploy, CI validators |
| `docs/platform/specs/`, `docs/platform/manuals/` | когда меняется поведение платформы |

**Не infra** (остаются в backend/frontend): `src/app/**`, Vue, migrations без compose impact.

---

## Skills matrix

### Все роли triad

| Skill | Planner | Generator | Auditor |
| --- | --- | --- | --- |
| `triad-agent-governance` | ✓ | ✓ | ✓ |
| `planner-scope-guardrails` | ✓ | — | — |
| `auditor-fail-closed` | — | — | ✓ |

### Существующие — подключить (Wave 3 activation)

| Skill | Generator | Auditor | Зона |
| --- | --- | --- | --- |
| `docker-compose-runtime-preflight` | ✓ | ✓ | локальный стек после изменений |
| `vps-ci-cd-delivery` | ✓ (remote) | — | deploy/bootstrap |
| `vps-deploy-integration-gate` | ✓ | ✓ | post-deploy evidence |
| `application-security-gate` | ✓ | ✓ | SEC-02 CI misconfig, SEC-05 supply chain (Wave 2) |
| `git-branch-handoff-preflight` | — | ✓ | push перед auditor |

### Новые (Wave 1 — в repo)

| Skill | Приоритет | Файл |
| --- | --- | --- |
| `infrastructure-compose-delivery` | **P0** | `.cursor/skills/infrastructure-compose-delivery/SKILL.md` |
| `ci-workflow-delivery` | **P0** | `.cursor/skills/ci-workflow-delivery/SKILL.md` |
| `platform-env-secrets-gate` | P1 | ещё не создан — § в compose skill + vps reference |
| `observability-platform-gate` | P2 | `.cursor/skills/observability-platform-gate/SKILL.md` (stub) |

---

## Auditor evidence (INF-*)

Добавить в `audit-notes.md` для `infrastructure-auditor` (Wave 3):

| ID | Check | Pass |
| --- | --- | --- |
| INF-01 | `docker compose config` | no errors (all affected profiles) |
| INF-02 | `docker compose ps` | required services Up (profile-aware: default / test / staging) |
| INF-03 | CI workflows | touched jobs green on PR |
| INF-04 | No secrets in diff | no keys/passwords committed |
| INF-05 | Spec sync | `docs/platform/specs/` matches code if behavior changed |
| INF-06 | Remote deploy | `vps-deploy-integration-gate` if scope |
| INF-07 | Observability | Loki ready + sample query if scope |

---

## Риски

| Risk | Severity | Mitigation |
| --- | --- | --- |
| **Overlap runtime ↔ infra** | High | Чёткий ownership: runtime не меняет compose; infra не sign-off фичу |
| **CI validator drift** | High | `validate-pipeline-auditors.py` + domain `infrastructure` — Wave 3 |
| **False scope** | Medium | Path list в orchestrator; `skipped` + `events.log` для pure app |
| **VPS single-IP** | High | `vps-ci-cd-delivery` mandatory; staging replaces test |
| **PHPStan/audit на dev** | Medium | CI `reusable-php-quality.yml`; history archive `platform-ci-gates` |
| **Agent count (+3)** | Low | naming `infrastructure-*` |
| **Platform без эпика** | Medium | Hotfix infra → platform epic или waiver (D4) |
| **Мониторинг только на staging** | Medium | Auditor checks profile-specific service list |
| **nginx TLS reload** | Medium | Document in compose skill; staging hardening manual |

---

## Rollout (for a new project)

Activation is already in `config.yaml`, `pipeline.md`, `rules.md`, `context-map.md`, `glossary.md`, `audit-notes.md` (INF-* section) and `validate-pipeline-auditors.py`. In a new project the infrastructure triad is first exercised by the bootstrap epic (lane `bootstrap`: infrastructure **required**; see `process-kit-manifest.md`).

### Later phases (optional)

- `platform-env-secrets-gate` skill
- Observability stub → full (`observability-platform-gate`)
- Conditional hard_gate in the validator (`state.yaml`: `infrastructure: required`)

---

## Расширение навыков: nginx, docker, observability

**Рекомендация (D6):** не плодить отдельные навыки на каждый стек в Phase A–B.

| Технология | Отдельный skill? | Покрытие |
| --- | --- | --- |
| Docker / Compose | Нет | `infrastructure-compose-delivery` + `docker-compose-runtime-preflight` |
| nginx | Нет (секция в compose skill) | до multi-tenant/WAF эпиков |
| Мониторинг/логи (Uptime Kuma, Grafana/Loki, …) | Один — `observability-platform-gate` (P2) | staging profile |
| Portainer / UFW / TLS | Нет | `vps-ci-cd-delivery` |
| GitHub Actions | Да — `ci-workflow-delivery` (P0) | отдельный lifecycle от compose |

---

## Related files

| Artifact | Path |
| --- | --- |
| Live config | `docs/process/config.yaml` |
| Agents | `.cursor/agents/infrastructure-{planner,generator,auditor}.md` |
| Skills | `.cursor/skills/infrastructure-compose-delivery/`, `ci-workflow-delivery/`, `observability-platform-gate/` |
| Plan template | `docs/templates/infrastructure-planner/plan-infrastructure.md` |
