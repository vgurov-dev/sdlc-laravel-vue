# Дорожная карта kit'а sdlc-laravel-vue

Правило безопасности для всех этапов: **агенты и CI работают только с dev/стендами, никогда с продом.**

| Этап | Статус | Что даёт | Где лежит |
| --- | --- | --- | --- |
| 0 — Процесс и хуки | готово (PR #1) | триада planner → generator → auditor, 11 стадий (в v2 заменена ростером из 13 агентов), хуки оркестратора, валидаторы отчётов аудиторов (A1–A10) | `.cursor/`, `docs/kit/hooks-and-guards.md`, `scripts/ci/validate-*.py` |
| 1 — Требования, данные, UI-пробы | готово (PR #2, #3) | приёмка, data-spec, трассировка, UI static lint + Playwright-пробы, роутинг моделей, baseline токенов | `docs/process/{acceptance,data-spec,traceability,model-routing}.md`, `.cursor/skills/ui-probes/` |
| 2 — Гейты качества per-PR | PR #5 | Larastan L8, покрытие 75 %, Infection (PR diff + ночной полный), OpenGrep, Trivy, N+1, size-limit, PHPBench; хвосты аудита техкарты | `docs/kit/quality-gates.md`, `.github/workflows/reusable-{php-quality,infection,size-limit,phpbench}.yml`, `security.yml` |
| 3 — Инфраструктура и стенды | PR #6 (поверх #5) | Ansible + Compose на dev-сервере, self-hosted runner `[self-hosted, stand]`, эфемерные стенды `stand-<id>`, k6, Lighthouse CI, Playwright и ZAP против `STAND_URL`, откат и учения | `infra/ansible/`, `infra/terraform/` (скелет), `docs/infra/` |
| 4 — Эфемерные VM в облаке (позже) | план | Terraform (не OpenTofu) через зеркала РФ, VM на время PR, `destroy` в `if: always()` + TTL-cleanup | `docs/infra/terraform-rf-guide.md` |

## Зависимости от владельца

- Этап 3: dev-сервер (SSH-доступ для Ansible), регистрационный токен раннера, DNS/Traefik для `stand-<id>` (или порты), решение по защите от fork-PR (репозиторий публичный).
- Этап 4: облако (Yandex Cloud / VK Cloud / Cloud.ru), сервисный аккаунт с правами только на папку стендов.
