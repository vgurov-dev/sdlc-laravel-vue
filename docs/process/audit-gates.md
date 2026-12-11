# Аудит v2 — 3 LLM-гейта + детерминированный релиз

Слои сохранены (12 доменов, триады), но **LLM-аудит запускается 3 раза на инкремент**, а не 12.
Чек-листы доменов = правила соответствующих `*-auditor` агентов; гейт прогоняет их пачкой.
Конфиг: `docs/process/model-routing.yaml` → `gates`, `lanes`; `docs/process/config.yaml` → `audit_gates`, `lane_modes`.

| Гейт | Когда | Чек-листы | Вход | Модель |
|---|---|---|---|---|
| **Spec** | до кода | intake, requirements, architecture, design, contracts | `brief.md` + `delta.yaml` + diff `contracts/` | tier `reasoning` |
| **Code** | после generator'ов | backend, frontend, infrastructure, qa | `git diff <base>...HEAD` + вывод T0 | tier `reasoning` |
| **Acceptance** | на стенде | acceptance, runtime, release (+ `visual-qa-reviewer`) | AC из `spec.yaml`, T0 стенда, скриншоты | tier `reasoning` |
| **Release** | перед мержем/деплоем на dev | — (скрипт) | `verdicts.yaml` | без LLM |

**Fast-лейн:** только Code-гейт; planner+generator одного домена — один проход. Spec-гейт пропускается,
только если `delta.yaml` пуст и `contracts/` не менялись (`spec_skipped_reason` в `verdicts.yaml`).

## Вход гейта — не проза

Гейт получает `git diff` и **вывод T0-скриптов** (validate-*, PHPStan, PHPUnit/coverage, check-migrations,
ui-static-lint, ui-probes), а не полные отчёты генераторов. Что T0 уже доказал — гейт не перепроверяет;
он ищет то, что скрипты не ловят (логика, безопасность, соответствие REQ/AC).

## Вердикт — `verdicts.yaml`

`docs/modules/<module>/increments/<NNN-slug>/verdicts.yaml` (шаблон `docs/templates/module/increments/001/verdicts.yaml`,
схема `docs/process/schemas/verdicts.schema.json`). Каждая запись: `gate`, `verdict`, `sha`, `inputs`, `checklists`,
`findings[{id, severity P0–P3, req, where, what, fix}]`, `not_checked[]`. Записи накапливаются (история
rejected → approved), действует последняя по гейту.

Проверка: `python3 scripts/ci/validate-verdicts.py --from-diff origin/main` (CI, job pipeline-auditors).
Релиз: `python3 scripts/ci/validate-verdicts.py --release-ready --file …/verdicts.yaml --sha "$(git rev-parse HEAD)"` —
все гейты лейна approved, code/acceptance — на релизимом коммите. Деплой — только dev/stand.

## Совместимость

Эпики в `docs/epic/<epic>/` со старыми `audit-notes.md` продолжают валидироваться `validate-audit-reports.py`.
Новые инкременты ведутся в docflow v2 (`docs/process/docflow-v2.md`).
