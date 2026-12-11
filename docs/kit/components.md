# Компоненты кита

Правило безопасности для всех компонентов: **агенты и CI работают только с dev/стендами, никогда с продом.**

| Компонент | Что даёт | Где лежит |
| --- | --- | --- |
| Процесс и хуки | ростер из 13 агентов (авторы + 3 гейта), хуки оркестратора, `next-wave.py`, валидаторы вердиктов | `.cursor/`, `docs/kit/hooks-and-guards.md`, `scripts/ci/validate-*.py` |
| Требования, данные, UI-пробы | приёмка, data-spec, трассировка, UI static lint + Playwright-пробы, роутинг моделей, baseline токенов | `docs/process/{data-spec,model-routing}.md`, `.cursor/skills/ui-probes/` |
| Гейты качества per-PR | PHPStan 2 + Larastan 3 L8, Deptrac, OpenAPI drift + oasdiff, покрытие 75 %, Infection (PR diff + ночной полный), OpenGrep, Trivy, N+1, size-limit, PHPBench | `docs/kit/quality-gates.md`, `.github/workflows/reusable-{php-quality,infection,size-limit,phpbench}.yml`, `security.yml` |
| Инфраструктура и стенды | Ansible: hardening dev-сервера (`docs/infra/server-bootstrap.md`) + Compose, self-hosted runner `[self-hosted, stand]`, эфемерные стенды `stand-<id>`, k6, Lighthouse CI, Playwright и ZAP против `STAND_URL`, откат и учения | `infra/ansible/`, `infra/terraform/` (скелет), `docs/infra/` |
| Эфемерные VM в облаке (опционально) | Terraform (не OpenTofu) через зеркала РФ, VM на время PR, `destroy` в `if: always()` + TTL-cleanup | `docs/infra/terraform-rf-guide.md` |

## Что нужно от владельца проекта

- Стенды: dev-сервер (SSH-доступ для первого прогона Ansible, публичный ключ для `deploy`), регистрационный токен раннера, DNS/Traefik для `stand-<id>` (или порты), решение по защите от fork-PR (если репозиторий публичный).
- Облачные VM: облако (Yandex Cloud / VK Cloud / Cloud.ru), сервисный аккаунт с правами только на папку стендов.
