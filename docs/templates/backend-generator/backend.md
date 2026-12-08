# Шаблон плана backend (Laravel)

**Канон:** все материалы плана — только в каталоге **`docs/`** репозитория. Роль: `backend-generator`. См. **`docs/process/pipeline.md`**.

Используй этот файл как основу для `docs/epic/<epic>/plans/backend-generator/<feature-name>.md`. Заполни все разделы; не удаляй обязательные блоки.

## Метаданные


| Поле                    | Значение                                                 |
| ----------------------- | -------------------------------------------------------- |
| Фича (`<feature-name>`) |                                                          |
| Ветка Git               | `feature/<feature-name>` (должна быть создана и активна) |
| PHP / Laravel           | версии из `composer.json`                                |
| Дата плана              |                                                          |


## Проверка входных документов и навыков

Перед детальным проектированием убедись, что существуют и прочитаны:

- Релевантные навыки из `.cursor/skills/` (`SKILL.md` и при необходимости вложенные правила): в первую очередь `laravel-best-practices`, при работе с хуками и локальными проверками — `**pre-commit-quality-gates**`; при необходимости `laravel-backend-delivery`, `fortify-development` (если касается auth).
- `docs/epic/<epic>/REQUIREMENTS.md` (+ файлы по ссылкам из него)
- `docs/epic/<epic>/plans/qa-planner/*.md` (план и детальные кейсы)
- `docs/epic/<epic>/*.md` (кроме `REQUIREMENTS.md` — по ссылкам)
- `docs/epic/<epic>/plans/contracts-generator/` (релевантные фрагменты схемы/таблиц для фичи)

Если что-то отсутствует — **остановись**, перечисли пробелы; подробный план не пиши.

## Краткое резюме требований

Своими словами: что должно работать после merge (backend).

## Технологии и зависимости

- Предлагаемые пакеты/подходы (если нужны новые зависимости):


| Вариант | Плюсы | Минусы | Примечание |
| ------- | ----- | ------ | ---------- |
|         |       |        |            |


- **Сравнение** и рекомендация:  
- **Решение пользователя** (какой вариант согласован):

*(Новые зависимости в `composer.json` — только после явного согласования.)*

## Согласование плана (обязательный блок)

**Статус:** не согласован / согласован (дата, кратко что утверждено).

Правило: **код и новые зависимости не пишутся**, пока здесь не зафиксировано явное согласование пользователя с текущей версией плана.

## Архитектура и нейминг

- Слои (controllers, actions, services, models, policies, …):  
- Соглашения по именам (классы, методы, таблицы, маршруты):

## Локальные проверки (pre-commit и аналоги)

Следуй `.cursor/skills/pre-commit-quality-gates/SKILL.md` при обнаружении и запуске проверок.

- Что уже есть в репозитории (`.pre-commit-config.yaml`, `lefthook.yml`, `.husky/`, `composer.json` scripts и т.д.):  
- Нужно ли **добавить или изменить** хуки под эту фичу (только с **согласованием** пользователя): да / нет; кратко что именно.  
- Какие команды прогнать перед коммитом (в т.ч. через Docker):

## Планируемые изменения кода

Для каждого файла — путь и суть изменений; где уместно — фрагмент или псевдокод.


| Файл | Действие (создать/изменить) | Содержание |
| ---- | --------------------------- | ---------- |
|      |                             |            |


## Тесты (TDD, только backend)

- **Стек тестов в проекте:** PHPUnit / Pest / другое (указать по `composer.json` и существующим тестам).
- Порядок: сначала тесты из плана, затем реализация.


| Тест (класс/метод или описание) | Что проверяет | Файл теста |
| ------------------------------- | ------------- | ---------- |
|                                 |               |            |


## Миграции и БД


| Миграция / изменение | Таблицы / индексы |
| -------------------- | ----------------- |
|                      |                   |


*(Подробности внедрения — в `docs/epic/<epic>/manuals/integration.md`.)*

## Bruno (обязательно при изменении HTTP-ручек)

Канон: **`api/bruno/`** в корне репозитория. Новая / переименованная / удалённая **include-list** ручка → тот же PR обновляет `.bru` **и** строку в `api/bruno/README.md`.

| Include | Exclude |
| --- | --- |
| Routes in `src/routes/web.php`, `src/routes/api.php` and any other app-owned route files | `src/routes/console.php` |
| Laravel health `GET /up` (unnamed; Route token `none`) | Framework internals |
| Fortify routes for **enabled** features (`config/fortify.php`); names = registered Laravel names | Disabled Fortify features |
| Admin panel (Filament) **GET login / POST logout / GET dashboard** only | Admin-panel Livewire internals (`/admin/*/...`), including login **submit** (not `POST /admin/login`) |

Не пиши `src/routes/*.php` как триггер. Named: `docs { route: <laravel-name> }`. Unnamed: `route: none`. Правило: `.cursor/skills/laravel-best-practices/rules/bruno-sync.md`. `backend-auditor` не аппрувит без пары в коллекции и в README.

## Документация после реализации

- `docs/epic/<epic>/manuals/integration.md` — внедрение, migrate, конфигурация  
- Другие файлы в `docs/epic/<epic>/manuals/` по слоям при необходимости

## Риски и открытые вопросы

- Вопросы, вынесенные в `REQUIREMENTS.md` (append-only), дублировать здесь кратко: