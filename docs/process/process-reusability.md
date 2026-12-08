# Process reusability (greenfield bootstrap)

**Motivation:** симуляция «нулевой проект + монолит + стенды» показала, что процесс не self-bootstrapping без lane `bootstrap`, профиля и process kit. Этот документ — обоснование решений R1–R6, реализованных в kit.

**Related:** [`process-kit-manifest.md`](./process-kit-manifest.md), [`project-profile-schema.md`](./project-profile-schema.md), [`config.yaml`](./config.yaml) (`lanes.bootstrap`, `order_overrides`), `project-profile.yaml` (repo root; шаблон — `project-profile.example.yaml`).

---

## Проблемы → решения

| # | Проблема | Решение |
| --- | --- | --- |
| P1 | Preflight-скиллы требуют compose до стадии infrastructure | Lane `bootstrap`: infrastructure required, order 4 |
| P2 | Нет process kit / чеклиста «пустой repo → зелёный CI» | [`process-kit-manifest.md`](./process-kit-manifest.md) |
| P3 | `contracts: required` для platform-эпиков | bootstrap: `contracts: scope` |
| P4 | Нет «design skipped + runtime required» | bootstrap matrix |
| P5 | Хардкод инстанс-констант (имена контейнеров, порты, пути) в скиллах | `project-profile.yaml` + поэтапная миграция скиллов |
| P6 | CI красный на пустом репо | R5 guards + порядок включения gates (манифест) |
| P7 | QA fail-closed до TestOps | `qa-bootstrap-gate` (BQA-*) |

---

## R1 — Lane `bootstrap`

Четвёртый lane в `config.yaml`. Матрица, `order_overrides`, lane-scoped `hard_gates` — см. live [`config.yaml`](./config.yaml).

| Domain | bootstrap | Комментарий |
| --- | --- | --- |
| design | **skipped** | never dispatched |
| contracts | **scope** | только публичный API |
| infrastructure | **required** | основной домен |
| runtime | **required** | hard_gate после infrastructure-auditor |

**Инвариант slug:** `lane: bootstrap` → epic slug prefix `platform-bootstrap` (или `lane_escalated` в `events.log`). Проверяет `validate-pipeline-auditors.py`.

---

## R2 — Порядок greenfield

`order_overrides.bootstrap` в `config.yaml`: architecture (3) → infrastructure (4) → contracts/backend/frontend wave (5) → qa (6) → runtime (7) → acceptance (8, optional) → release (9).

Обычные lanes (fast/standard/critical) **не меняются**.

---

## R3 — `project-profile.yaml`

Корень репо, рядом с `docker-compose.yml`. Схема: [`project-profile-schema.md`](./project-profile-schema.md). CI: job `project-profile-lint`.

---

## R4 — Process kit

[`process-kit-manifest.md`](./process-kit-manifest.md) — Layer 1/2/3, чеклист первых 5 PR, R5 CI patterns.

---

## R5 — CI bootstrap (для нового репо)

Guards на `composer.json` / `package.json`, порядок включения blocking jobs — см. манифест. Паттерн реализован в reusable workflows kit (шаг `Detect ...` → no-op, пока нет `composer.json` / `package.json`).

---

## R6 — Program view (лайт)

Рекомендуемый порядок в `docs/epic/INDEX.md`:

1. `platform-bootstrap` (lane bootstrap)
2. `platform-stands` (VPS, standard lane) — если не в bootstrap
3. `<service>-skeleton` / продуктовые эпики (standard/critical)

---

## Decisions

| # | Решение |
| --- | --- |
| Q1 | Lane `bootstrap`, не epic type |
| Q2 | `infrastructure-auditor → approved` before runtime — **hard_gate** (bootstrap only) |
| Q3 | `./project-profile.yaml` at repo root |
| Q4 | Skill `qa-bootstrap-gate` (BQA-01…06) |
| Q5 | CI job `project-profile-lint` |

Non-goals: не менять порядок fast/standard/critical; не CLI-scaffold; не program-orchestrator.
