# Шаблон: закрытие фичи — PR в `dev`

Используй как **последний шаг** перед открытием PR: скопируй в `docs/epic/<epic>/plans/release-planner/pr-dev-closure.md` **или** вставь секции в `REPORT.md` (раздел «PR в dev»).

**Базовая ветка для сравнения:** `dev` (если у вас другое имя — замени во всех командах).

---

## 0) Метаданные

| Поле | Значение |
| --- | --- |
| Фича | `<feature-name>` |
| Ветка PR |  |
| Целевая ветка | `dev` |
| Дата | ISO-8601 |
| Автор отчёта |  |

---

## 1) Матрица аудиторов (triad): что проверено

Заполни **pass / fail / n/a** и **где доказательство** (файл, строка в `events.log`, ссылка на артефакт).

| Домен | Роль | Вердикт | Доказательство (артефакт / событие) |
| --- | --- | --- | --- |
| intake | `intake-auditor` |  |  |
| requirements | `requirements-auditor` |  |  |
| architecture | `architecture-auditor` |  |  |
| design | `design-auditor` |  |  |
| contracts | `contracts-auditor` |  |  |
| backend | `backend-auditor` |  |  |
| frontend | `frontend-auditor` |  |  |
| qa | `qa-auditor` |  |  |
| runtime | `runtime-auditor` |  |  |
| release | `release-auditor` |  |  |

**Примечания:**

- Если домен в lane **пропущен** (например architecture в `fast`), пометь **n/a** и кратко почему (lane / scope).
- Для спорных мест приложи **цитату** из `docs/epic/<epic>/pipeline/events.log` или отдельного evidence-файла runtime/QA.

---

## 2) Какой код тестировался

### 2.1 Автотесты (явный перечень)

| Файл теста | Методы / группы | Что покрывает (кратко) | Результат последнего прогона |
| --- | --- | --- | --- |
| `tests/Feature/...` |  |  | pass / fail |
| `tests/Unit/...` |  |  |  |

Команда (из корня репозитория, Docker, **в окружении Cursor на ветке PR**):  
`docker compose exec app php artisan test --compact --filter=...`  
или по файлу:  
`docker compose exec app php artisan test --compact tests/Feature/ExampleTest.php`

### 2.1a Evidence первичного прогона (обязательно)

Первичный прогон — **окружение Cursor** (Cloud Agents / Cursor env) на ветке PR. PHPUnit (`src/tests`) и утверждённый Playwright smoke — по `docs/epic/<epic>/plans/qa-planner/`. **Не** заменять общим VPS / compose на staging.

| Поле | Значение |
| --- | --- |
| Имя среды | |
| Git SHA | `git rev-parse HEAD` |
| Команды | |
| Результат (pass/fail или excerpt) | |
| Тот же пак в комментарии или теле PR | да / нет |

Без этой таблицы `qa-auditor` → `blocked` / `rejected`. «Прогнали на стенде» — не evidence. GitHub Actions **не** требует E2E/Playwright.

### 2.2 Ручные / smoke (если были)

Ссылка на план: `docs/epic/<epic>/plans/qa-planner/...`  
Кратко: какие сценарии выполнены, какие отложены с явным риском.

---

## 3) Security / supply chain по затронутому коду

В этом репозитории **нет** отдельного обязательного security-линтера на каждый PR в `composer.json` / `package.json`; ниже — **минимальный обязательный** набор + **фокус на изменённых** PHP/Vue файлах.

### 3.1 Зависимости (весь проект, быстро)

| Проверка | Команда (Docker из корня) | Результат |
| --- | --- | --- |
| Composer advisories | `docker compose run --rm composer audit` | OK / findings |
| npm advisories (фронт) | `docker compose exec node npm audit` (в каталоге `src/`) | OK / findings |

### 3.2 Изменённые файлы — список для ручного security-фокуса

Сгенерируй список относительно `dev`:

```bash
git fetch origin dev
git diff origin/dev...HEAD --name-only
```

Только PHP и Vue:

```bash
git diff origin/dev...HEAD --name-only | grep -E '\.(php|vue)$' || true
```

| Путь | Тип | Заметки по security-ревью (ввод пользователя, SQL, authz, XSS, загрузки файлов, секреты) |
| --- | --- | --- |
|  | php / vue |  |

**Рекомендация:** для каждого изменённого `*.php` убедиться в валидации входа, политиках доступа, отсутствии `eval` / произвольных путей / сырого SQL без биндингов; для `*.vue` — экранирование вывода, небезопасный `v-html`, утечки токенов в клиент.

Если позже в проект добавят PHPStan/Psalm или ESLint с security-плагином — зафиксируй сюда **имя инструмента и команду только по изменённым файлам**.

---

## 4) Уже существовавшие компоненты — что тронули

Цель: отдельно подсветить **регрессионный риск** (не новые файлы, а правки в общих частях приложения).

### 4.1 Кандидаты: файлы, которые **существовали** в `origin/dev` и **изменены** в ветке

```bash
git fetch origin dev
git diff origin/dev...HEAD --name-only | while read -r f; do
  git cat-file -e "origin/dev:$f" 2>/dev/null && echo "$f"
done
```

| Путь | Компонент / назначение | Риск регрессии (кратко) |
| --- | --- | --- |
|  |  |  |

### 4.2 Тесты, связанные с этими компонентами

Укажи тесты, которые **импортируют маршруты / используют те же страницы / затрагивают те же контроллеры**, даже если файл теста не менялся:

| Тестовый файл | Связь с изменённым компонентом |
| --- | --- |

---

## 5) Методы тестов: новые vs изменённые ранее созданные

### 5.1 Новые методы тестов (появились в ветке)

```bash
git diff origin/dev...HEAD -- src/tests/
```

Из вывода выпиши **новые** `function test_*` / `@test` в новых или существующих классах.

| Файл | Метод | Назначение |
| --- | --- | --- |

### 5.2 Ранее существовавшие методы, которые **изменены** в диффе

Покажи строки, где менялось тело метода (удобно для ревью «старый тест сдвинули»):

```bash
git diff origin/dev...HEAD -U0 -- src/tests/ | sed -n '/^@@.*function /p; /^[+-].*function test_/p'
```

Или полный дифф по файлу:

```bash
git diff origin/dev...HEAD -- src/tests/Feature/YourTest.php
```

| Файл | Метод | Что поменялось (одна строка) | Зачем |
| --- | --- | --- | --- |
|  |  |  |  |

---

## 6) GitHub Actions (обязательный CI при PR)

**Да, это стандартный механизм:** при открытии или обновлении PR в **GitHub** на целевые ветки **`dev`** и **`main`** запускается workflow **`.github/workflows/ci.yml`** (jobs: PHPUnit в `src/`, затем `npm run build`).

**E2E/Playwright в GitHub Actions не требуется** и не является заменой первичного прогона в окружении Cursor (§ 2.1a).

| Шаг | Действие |
| --- | --- |
| 1 | Открыть PR **feature-branch → `dev`** (или обновить ветку push’ем). |
| 2 | В PR на вкладке **Checks** / **Actions** убедиться, что job **CI** завершился **успешно**. |
| 3 | Не мержить при красном CI без исправления или явного согласования с владельцем ветки. |

Если в репозитории включены **branch protection rules** для `dev`, можно потребовать «required status checks» для `CI` — тогда merge без зелёных проверок будет заблокирован в UI.

**Полезные ссылки:** `https://github.com/<org>/<repo>/actions` — история запусков.

### 6.1 Комментарии к PR (автоматически)

При открытии и обновлении PR в **`dev`** / **`main`** workflow **`.github/workflows/pr-report-comments.yml`** публикует **отдельный комментарий на каждый блок** отчёта (метаданные, **матрица аудиторов из `pipeline/events.log`**, PHP/Vue, тесты, security, регрессия по base, diff `src/tests/`). Комментарии **обновляются** при новых push (по скрытому маркеру в теле — дубликаты не плодятся).

- **Матрица аудиторов:** берётся **последняя** строка `stage_done | <роль-auditor> | …` на каждую роль из `docs/epic/<epic>/pipeline/events.log`. Имя фичи: ветка **`feature/<slug>`** или первый путь `docs/epic/<epic>/…` в диффе PR. Если лог отсутствует — в комментарии будет пояснение.
- Для PR **из форка** workflow **не постит** комментарии (ограничение `GITHUB_TOKEN`).
- Скрипты: `scripts/ci/pr-report-comment-bodies.sh`, `scripts/ci/parse-auditor-matrix.py`.

---

## 7) Черновик PR

- **Заголовок:**  
- **Описание (bullets):**  
- **Чеклист перед merge в интеграционную ветку:** GitHub Actions **CI** зелёный, ревью, матрица §1 заполнена, **§2.1a QA run evidence из Cursor env**, §3.1 без критичных findings или с планом.
- **Search index schema (if the project has a search engine):** after any index attribute add/drop/rename, **recreate the index then run the reindex command** (see `.cursor/rules/search-index-full-rebuild.mdc`). A plain reindex REPLACE-s rows; it does **not** alter columns. Missing recreate → unknown column → `SEARCH_UNAVAILABLE` on public search.

---

## 8) Skill-factory retro (optional)

Ask the user: run `skill-factory` retro for this cycle? If **yes**, artifact `docs/platform/plans/skill-factory/retro-<epic>-<date>.md`. If **no**, skip. Do not patch `.cursor/` without an apply list.

---

## Связанные документы

- `.github/workflows/ci.yml` — PHPUnit и Vite при PR / push
- `.github/workflows/pr-report-comments.yml` — комментарии-отчёт по секциям
- `scripts/ci/pr-report-comment-bodies.sh` — тела секций для комментариев
- `docs/epic/<epic>/REPORT.md`
- `docs/epic/<epic>/pipeline/events.log`
- `docs/process/templates/report.md`
- `.cursor/skills/git-branch-handoff-preflight/SKILL.md`
