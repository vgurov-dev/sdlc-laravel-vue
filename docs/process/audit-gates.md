# Аудит v2 — 3 LLM-гейта + детерминированный релиз

**LLM-аудит запускается 3 раза на инкремент** — агентами `spec-gate`, `code-gate`, `acceptance-gate`.
Чек-листы доменов — секции `## Checklist: <name>` в теле агента-гейта; гейт прогоняет их пачкой.
Конфиг: `docs/process/model-routing.yaml` → `gates`, `lanes`; `docs/process/config.yaml` → `stages`, `audit_gates`.

| Гейт | Когда | Чек-листы | Вход | Модель |
|---|---|---|---|---|
| **Spec** | до кода | intake, requirements, architecture, design, contracts | `brief.md` + `delta.yaml` + diff `contracts/` | tier `reasoning` |
| **Code** | после авторов кода | backend, frontend, infrastructure, qa | `git diff <base>...HEAD` + вывод T0 | tier `reasoning` |
| **Acceptance** | на стенде | acceptance, runtime, release (+ `visual-qa-reviewer`) | AC из `spec.yaml`, T0 стенда, скриншоты | tier `reasoning` |
| **Release** | перед мержем/деплоем на dev | — (скрипт) | `verdicts.yaml` | без LLM |

**Fast-лейн:** только Code-гейт. Spec-гейт пропускается,
только если `delta.yaml` пуст и `contracts/` не менялись (`spec_skipped_reason` в `verdicts.yaml`).

## Вход гейта — не проза

Гейт получает `git diff` и **вывод T0-скриптов** (validate-*, PHPStan, PHPUnit/coverage, check-migrations,
ui-static-lint, ui-probes), а не полные отчёты авторов. Что T0 уже доказал — гейт не перепроверяет;
он ищет то, что скрипты не ловят (логика, безопасность, соответствие REQ/AC).

## Вердикт — `verdicts.yaml`

`docs/modules/<module>/increments/<NNN-slug>/verdicts.yaml` (шаблон `docs/templates/module/increments/001/verdicts.yaml`,
схема `docs/process/schemas/verdicts.schema.json`). Каждая запись: `gate`, `verdict`, `sha`, `inputs`, `checklists`,
`findings[{id, severity P0–P3, req, where, what, fix}]`, `not_checked[]`. Записи накапливаются (история
rejected → approved), действует последняя по гейту.

Проверка: `python3 scripts/ci/validate-verdicts.py --from-diff origin/main` (CI, job gate-verdicts).
## Release — детерминированный гейт (CI)

`python3 scripts/ci/validate-verdicts.py --release-ready --file …/verdicts.yaml --sha <code-sha>` — все гейты лейна
`approved`, code/acceptance проверяли релизимый код. 0 LLM-токенов.

**В CI:** job `gate-verdicts` (`ci.yml`), шаг «Release ready» — только в PR в `main` / `dev` (stacked PR между
feature-ветками — не релиз). Для каждого `verdicts.yaml` из диффа запускается `--release-ready`; `--sha` = последний
коммит PR, менявший что-то вне `docs/modules/` (`git log -1 -- . ':(exclude)docs/modules'`). Поэтому вердикты
коммитятся **отдельным docs-only коммитом** после проверки: любой коммит кода после вердикта делает релиз красным
до повторного аудита. PR без `verdicts.yaml` в диффе — шаг пропускается с `::notice::`.

**Release notes:** там же шаг `generate-release-notes.py --from-diff` собирает Markdown из `delta.yaml` + `brief.md`
(+ итог гейтов из `verdicts.yaml`) затронутых инкрементов → Job summary и артефакт `release-notes`. 0 LLM-токенов.
Локально: `python3 scripts/ci/generate-release-notes.py --increment <module>/<NNN-slug>`.

Деплой — только dev/stand.

Структура модуля и инкремента: `docs/process/docflow.md`.
