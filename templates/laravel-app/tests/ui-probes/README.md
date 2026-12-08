# ui-probes (шаблон)

Детерминированные проверки UI на стенде: заголовки, обрезанный/вылезающий текст, горизонтальный скролл, перекрытия регионов, битые ссылки, фокус-кольца, высоты кнопок в ряду, перенос CTA с иконкой, «съеденные» таблицы, axe-core. Скилл: `.cursor/skills/ui-probes/SKILL.md`.

## Подключение в проект

```bash
cp -r templates/laravel-app/tests/ui-probes src/tests/ui-probes   # или tests/ui-probes
cd src/tests/ui-probes
npm i -D @playwright/test @axe-core/playwright && npx playwright install chromium
cp ui-probes.routes.example.json ui-probes.routes.json   # маршруты и состояния из frontend-plan § UX states
php artisan db:seed --class=StressFixturesSeeder        # empty / many / long-text фикстуры
APP_URL=http://localhost:8080 npx playwright test
# baseline скриншотов (необязательно): UI_PROBES_SCREENSHOTS=1 npx playwright test --update-snapshots
```

Отчёт: `test-results/ui-probes-report.json` (ключ `route@state@viewport` → список находок). Пустые списки = зелёный. Отчёт прикладывают frontend-auditor (UIP-03) и visual-qa-reviewer.

## Осознанные исключения

Только атрибутом в разметке, чтобы было видно в diff:

- `data-ui-truncate="причина"` — намеренная обрезка (полный текст обязан быть в `title`/`aria-label`);
- `data-ui-overlay="причина"` — намеренное перекрытие (бейдж, sticky).

Самопроверка шаблона на фикстурах: `bash scripts/ci/ui-probes-selftest.sh` (нужен Node 18+).
