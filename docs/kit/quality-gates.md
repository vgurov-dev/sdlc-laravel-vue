# Гейты качества (этап 2)

Все гейты — **зелёный no-op**, пока в `src/` нет соответствующего конфига (паттерн R5, `process-kit-manifest.md`).
Включение = скопировать шаблон из `templates/laravel-app/` в `src/` и поставить dev-зависимость.
Ни один гейт этапа 2 не ходит на серверы: всё выполняется на GitHub-hosted раннерах.

| Гейт | Где запускается | Шаблон / конфиг | Порог по умолчанию | Как включить в `src/` |
| --- | --- | --- | --- | --- |
| Larastan level 8 + baseline | `ci.yml` → `reusable-php-quality.yml` (шаг PHPStan, `--error-format=github`) | `templates/laravel-app/phpstan.neon`, `phpstan-baseline.neon` | level 8; input `phpstan_level` для миграции | `composer require --dev larastan/larastan`; legacy: `--generate-baseline` и только сокращать |
| Покрытие PHPUnit (Clover) | `reusable-php-quality.yml` (pcov → `build/coverage/clover.xml` → `scripts/ci/check-coverage.py`) | `phpunit.xml` (`<source>`) | `coverage_min: 75`; `coverage_diff_min` (покрытие изменённых строк) выкл. | ничего, работает при `run_tests: true`; `coverage_min: 0` — выключить |
| Мутационное тестирование | PR: `ci.yml` job `mutation` (`--git-diff-lines` против базы); ночью: `nightly-quality.yml` (полный) → `reusable-infection.yml` | `templates/laravel-app/infection.json5` | MSI ≥ 60, covered MSI ≥ 80 | `composer require --dev infection/infection` + `infection.json5` |
| SAST | `security.yml` job `opengrep` (без paths-ignore) | правила `opengrep/opengrep-rules@f1d2b56` (php, javascript, typescript, dockerfile, yaml, bash) | любая находка = красный; SARIF — артефакт | работает сразу |
| Зависимости и IaC | `security.yml` job `trivy` (`fs --scanners vuln,misconfig`) | `composer.lock`, `package-lock.json`, Dockerfile, Terraform | HIGH/CRITICAL, `--ignore-unfixed` | работает сразу; исключения — `.trivyignore` с комментарием и датой |
| N+1 / бюджет запросов | PHPUnit (входит в coverage-прогон) | `tests/Concerns/AssertsQueryCount.php`, пример `tests/Feature/Perf/ExampleQueryCountTest.php` | бюджет из контракта/NFR | `use AssertsQueryCount;` в Feature-тестах списков |
| Бюджет бандла | `ci.yml` job `bundle-size` → `reusable-size-limit.yml` | `templates/laravel-app/.size-limit.json`, скрипт `size` в `package.scripts.json` | app ≤ 180 kB, JS ≤ 450 kB, CSS ≤ 60 kB (gzip) | `npm i -D size-limit @size-limit/file` + `.size-limit.json` |
| Регресс производительности PHP | `ci.yml` job `phpbench` → `reusable-phpbench.yml` (база и PR в одном job) | `templates/laravel-app/phpbench.json`, `tests/Benchmark/ExampleBench.php` | замедление ≤ 15 % (`mode(time.avg)`) | `composer require --dev phpbench/phpbench` + `phpbench.json` |

## Цепочка поставок

- Все `uses:` закреплены 40-символьным SHA (`scripts/ci/check-actions-pinned.py`); новых сторонних actions этап 2 не добавляет.
- OpenGrep и Trivy ставятся бинарником с проверкой `sha256sum -c` (как gitleaks). `aquasecurity/trivy-action` / `setup-trivy` не используем (CVE-2026-33634, март 2026).
- Playwright в CI — официальный образ `mcr.microsoft.com/playwright:v1.66.0-noble@sha256:34fd3848…`, закреплённый по digest; версия `@playwright/test` совпадает с тегом образа.

## Порядок ужесточения

1. Новый проект: всё включено со значениями по умолчанию.
2. Legacy: Larastan через baseline, `coverage_min` = текущее значение − 1 и поднимать на каждом релизе, Infection сначала только в PR-режиме.
3. Пороги меняются только в `ci.yml` / `nightly-quality.yml` вызывающего репозитория — reusable-workflows не форкаются.
