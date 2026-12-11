# Hooks и guard'ы (этап 0; актуально на этап 2)

Что это: набор «ограничителей, не зависящих от дисциплины агента». Работает **и в локальном Cursor, и в cloud agents** — потому что использует только command-хуки из `.cursor/hooks.json` (в облаке запускаются только они).

Файлы:

| Файл | Назначение |
| --- | --- |
| `.cursor/hooks.json` | подключение хуков (`version: 1`, команды относительно корня проекта) |
| `.cursor/hooks/sdlc_hooks.py` | вся логика, только stdlib, `python3` |
| `.cursor/hooks/config.json` | настройки: режимы, защищённые ветки, секреты, prod-хосты, тексты якорей |
| `.cursor/hooks/state/` | состояние беседы и `hooks.log` (в `.gitignore`) |
| `.cursor/scripts/next-wave.py` | детерминированный расчёт следующей волны |
| `scripts/ci/validate-verdicts.py` | машинные вердикты гейтов `verdicts.yaml` (V1–V8, `--release-ready`) |
| `.cursor/sandbox.json` | sandbox терминала (локальный Cursor / CLI) |

> `.cursor/*.json` и `.cursor/**/*.json` защищены Cursor от записи из песочницы агента — агент не может «подкрутить» `hooks.json` и `config.json` под себя. Менять их должен человек.

## 1. Что работает в cloud agents

Источник: <https://cursor.com/docs/hooks> (раздел Cloud Agent support).

| Событие | В cloud agents | Что делаем |
| --- | --- | --- |
| `beforeSubmitPrompt` | да | запоминаем ход, определяем «режим оркестратора» |
| `subagentStart` / `subagentStop` | да | учёт активных субагентов; проверка `verdicts.yaml` гейта при завершении |
| `preToolUse` / `postToolUse` | да | guard записи оркестратора; **вставка якоря роли** |
| `afterFileEdit` | да | учёт изменённых файлов хода |
| `preCompact` | да | помечаем, что якорь нужно ввести заново |
| `beforeShellExecution` | да | блокировка опасных команд |
| `beforeReadFile` | да | блокировка чтения секретных файлов |
| `stop` | да | проверка, что `state.yaml` и `events.log` обновлены |
| `sessionStart`, `sessionEnd`, MCP-хуки, prompt-хуки | **нет** | не используются |

Оговорки из документации Cursor: облачный агент иногда стартует в read-only окружении — хуки в тех первых ходах не выполняются; пользовательские `~/.cursor/hooks.json` в облаке недоступны (поэтому всё лежит в репозитории).

### Отклонения от «наивной» схемы (важно)

Контракт Cursor **не позволяет** `beforeSubmitPrompt`, `subagentStart` и `preCompact` вставлять текст в контекст (их выход — `continue/permission/user_message`). Поэтому якорь роли доставляется иначе:

* **`postToolUse.additional_context`** — единственный документированный способ вставить текст в разговор. Якорь вводится: на первом вызове инструмента каждого хода; после `preCompact` (пометка → следующий вызов); затем каждые `remind_every_tool_calls` (25) вызовов. Для субагентов — отдельный короткий якорь (fail-closed правила аудитора).
* **`stop` / `subagentStop` → `followup_message`** — это «мягкая блокировка»: агенту автоматически уходит новое сообщение с требованием доделать. Ограничено `loop_limit: 2` в `hooks.json` и `max_followups` в `config.json`, чтобы не зациклиться.
* Определение «это оркестратор»: промпт хода совпал с `orchestrator.prompt_regex` (слова «orchestrator/оркестратор/pipeline/increment/инкремент/волна…») либо приложен `pipeline-orchestrator.md`. Режим «липкий» на всю беседу. Выключить на один ход: добавить в промпт `[sdlc:direct]`.
* Различение оркестратора и субагента: хуки инструментов не сообщают, чей это вызов. Эвристика: пока между `subagentStart` и `subagentStop` есть активные субагенты (или `conversation_id` не совпадает с основным) — вызов считается субагентским. **Это допущение не проверено на реальном cloud agent** — поэтому `write_guard` по умолчанию `warn`, а не `deny`. Проверьте `.cursor/hooks/state/hooks.log` после первого реального прогона и переключите на `deny` в `config.json`.
* Запись через shell (`sed -i`, `tee`, `>`) guard записи оркестратора не видит — только файловые инструменты.

## 2. Что делает каждый хук

**Якорь оркестратора** (в `config.json → anchors`): ты — control plane, не пишешь код/тесты/планы, делегируешь волны, берёшь следующую волну из `next-wave.py`, после каждой волны обновляешь `state.yaml` + `events.log`, гейты (spec-gate, code-gate, acceptance-gate) не проходишь автоматически.

**Guard записи** (`preToolUse`, матчер по инструментам записи): если оркестратор пишет вне `allowed_write_globs` (`docs/modules/*/increments/*/pipeline/*`) в `guarded_globs` (код, тесты, `docs/modules/*`, workflows…) — `warn`: текст-замечание придёт в следующем `postToolUse`; `deny`: запись отклоняется с `agent_message`.

**`stop`**: если в ходе запускались субагенты или правились артефакты инкремента, для затронутого инкремента должны быть свежие `pipeline/state.yaml` **и** `pipeline/events.log` (mtime ≥ начало хода). Иначе агенту автоматически отправляется follow-up с точным списком недостающего и подсказкой `next-wave.py`. Режимы `stop.mode`: `followup` (по умолчанию), `warn` (только лог), `off`.

**`subagentStop` для гейтов**: после завершения гейта (`spec-gate` / `code-gate` / `acceptance-gate`) проверяется, что записан `docs/modules/<module>/increments/<NNN>/verdicts.yaml`, и запись гейта проходит `validate-verdicts.py --file`. Иначе — follow-up «доработай или верни blocked». Режимы `subagent.audit_check`: `followup` / `warn` / `off`.

**`beforeShellExecution`** (`failClosed: true`) блокирует:

* `rm -r` вне workspace/`/tmp`, корня workspace, `.git`, с неразрешимой переменной в пути;
* `git push` в защищённые ветки (`protected_branches`), любой force/mirror/delete/`--all` туда; push без аргументов, если текущая ветка защищена;
* чтение/копирование секретов: `.env*` (кроме `.env.example|sample|dist|testing`), `*.pem`, `*.key`, `id_*`, `.npmrc`, `credentials`, `~/.ssh`, `~/.aws`, `secrets/`…; дамп окружения (`printenv`, `env`, `export -p`), `/proc/*/environ`; `git show REV:.env`; обёртки `bash -c`, `eval`, `xargs`, `sudo`, `docker compose exec … cat .env`;
* prod: `ssh/scp/rsync/kubectl/psql/ansible/docker -H/curl…` с целью, совпавшей с `prod_host_patterns` или `prod_hosts`; `APP_ENV=production`/`--env=production` в artisan; `terraform destroy`;
* `gh pr merge`, `gh repo delete`, `gh secret set`, `gh api -X DELETE`; `curl | sh`; `mkfs`, `dd of=/dev/…`, `shutdown`; `npm publish`.

Ограничения: это разбор строки команды, а не песочница. Он не видит, что делает скрипт внутри (`bash script.sh`), и не отслеживает `cd` внутри одной строки. Серьёзная защита — сочетание: sandbox/egress-allowlist, отсутствие prod-секретов в окружении агента, ветка+PR. **Заполните `prod_hosts`** в `config.json` реальными prod-адресами проекта.

**`beforeReadFile`**: отказ на чтение секретных файлов (те же шаблоны). Отключается `read.block_secret_files: false`.

Отказоустойчивость: падение хука не роняет агента (кроме `failClosed` у shell: если сам `python3` недоступен, команды блокируются — в Ubuntu-образах cloud agents он есть). Внутренняя ошибка разбора shell → резервная проверка по regex. Полностью выключить: `"enabled": false` в `config.json`.

## 3. `next-wave.py`

`bash
python3 .cursor/scripts/next-wave.py --increment <module>/<NNN>          # человекочитаемо
python3 .cursor/scripts/next-wave.py --increment <module>/<NNN> --json   # для скриптов
python3 .cursor/scripts/next-wave.py --self-test
`

Читает `config.yaml` (`stages` и порядок, lane-матрица, `optional_roles`, `done_requires`), `state.yaml` (lane, `scope_overrides`, `current_stage`) и `events.log`. Выдаёт: роли следующей волны (параллельно для `parallel_with`), действие (`run` / `continue` / `remediate` после `rejected` / `re-audit`), заблокированные стадии, **решения по scope** (`scope`/`optional` в матрице lane не угадываются — нужно явно `scope_overrides.<stage>: required|skipped`), возврат работы авторам после `rejected` гейта, дрейф `current_stage`, обязательный `visual-qa-reviewer` перед `acceptance-gate`, условия завершения (все стадии лейна + `verdicts.yaml` по `done_requires`) и готовые строки `stage_enter` для `events.log`. Код возврата: `0` — есть волна/инкремент готов, `3` — волны нет (blocked/нужно решение/гейт), `2` — ошибка.

## 4. `validate-verdicts.py`

Правила V1–V8 описаны в docstring скрипта: схема записи гейта, допустимые вердикты, findings с `where/what/fix`, inputs только из T0/diff/brief/delta, visual для UI-инкремента. `--release-ready` — все гейты лейна approved на релизимом SHA.

## 5. Секреты: gitleaks

* CI: `.github/workflows/security.yml` (без `paths-ignore`, PR — диапазон коммитов PR, push/cron — вся история) → `reusable-gitleaks.yml` (бинарник gitleaks `8.30.1` с проверкой SHA-256, без стороннего action и лицензии).
* Конфиг: `.gitleaks.toml` (`useDefault`, allowlist только для `*.example`, фикстур, lock-файлов и явных плейсхолдеров `<...>`, `changeme`, `xxxxxx`).
* Локально: хук в `.pre-commit-config.example.yaml` (`pre-commit install`) или разово `gitleaks git --config .gitleaks.toml --redact .`.

## 6. Pin GitHub Actions

Все `uses:` в `.github/workflows` закреплены на полный SHA с комментарием версии; `scripts/ci/check-actions-pinned.py` (CI, job `process-kit`) падает на любом незакреплённом (`@v4`, `@main`, `docker://image:tag`). Обновления — Dependabot (`.github/dependabot.yml`, экосистема `github-actions`, группировка в один PR в неделю).

## 7. Sandbox и сеть

* `.cursor/sandbox.json` — **реальный** документированный файл Cursor (<https://cursor.com/docs/reference/sandbox.md>): `type: workspace_readwrite`, `readBoundary: workspace` (чтение вне workspace — только по запросу; `~/.ssh`, `~/.aws` не читаются), `networkPolicy.default: deny` + allowlist реестров (npm, packagist, PyPI, GitHub, Docker, Playwright). Prod-домены добавляйте в `networkPolicy.deny`. Файл действует для терминала локального Cursor/CLI.
* **В cloud agents `sandbox.json` исходящую сеть не настраивает**: egress задаётся в дашборде Cloud Agents (Security → *Allow all / Default + allowlist / Allowlist only*, per user/environment/team). Рекомендация: **Default + allowlist** на окружении проекта и тот же список доменов, что в `sandbox.json`. В репозитории это настроить нельзя; `environment.json` сеть тоже не описывает.
* Эквивалент внутри репозитория для cloud agents — хук `beforeShellExecution` (раздел 2) + «dev-only» окружение: не кладите prod-секреты в Secrets окружения агента.

## 8. Токены

`python3 scripts/ci/token-baseline.py --write` обновляет `docs/kit/token-baseline.md` (always-on контекст: always-правила + каталог агентов + каталог навыков + `AGENTS.md`; таблицы по каждому правилу/агенту/навыку). `--check` в CI печатает `::warning::` при превышении `docs/process/token-budget.json` или устаревшем baseline (не блокирует; `--strict` — блокирует). Оценщик — эвристика `ASCII/4 + не-ASCII/2` или `tiktoken`, если доступен офлайн. Любой PR, меняющий правила/агентов/навыки, должен перегенерировать baseline.

## 9. Как проверить в реальном cloud agent (однократно)

1. Запустить cloud agent на ветке с этими файлами, промпт «запусти pipeline-orchestrator для инкремента orders/001-x».
2. После хода открыть `.cursor/hooks/state/hooks.log` (в облаке — в VM; попросить агента выполнить `cat` этого файла).
3. Убедиться: якорь пришёл (агент упоминает next-wave), `stop`-follow-up приходит при неподнятом `state.yaml`, `cat .env` блокируется.
4. При подтверждении различения ролей — `orchestrator.write_guard: "deny"`.
