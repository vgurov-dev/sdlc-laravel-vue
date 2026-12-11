# Self-hosted runner `[self-hosted, stand]`

Раннер живёт **на dev-сервере** и деплоит эфемерные стенды на сам себя (inventory = localhost) — SSH-ключи в GitHub не хранятся. Прод-серверов в инвентаре нет и быть не должно: агенты и CI работают только с dev/стендами.

## Установка

1. Подготовить сервер: `cp infra/ansible/inventory/dev.ini.example infra/ansible/inventory/dev.ini`, `cp infra/ansible/group_vars/dev.yml.example infra/ansible/group_vars/dev.yml`, заполнить (`env_kind: dev`, `runner_sha256` со страницы релиза actions/runner).
2. `cd infra/ansible && ansible-playbook playbooks/bootstrap-dev.yml` — hardening сервера (пользователь `deploy`, SSH по ключу на `ssh_port`, UFW, fail2ban) + Docker + Compose plugin; порядок первого запуска — `docs/infra/server-bootstrap.md`.
3. Токен регистрации (живёт 1 час): `gh api -X POST repos/vgurov-dev/sdlc-laravel-vue/actions/runners/registration-token --jq .token`.
4. `RUNNER_REGISTRATION_TOKEN=<токен> ansible-playbook playbooks/setup-runner.yml` — пользователь `ghrunner` (в группе docker, без sudo), systemd-сервис `actions-runner`, метки `self-hosted,linux,stand`. Токен берётся из env или `vault_runner_registration_token` (ansible-vault), в git не попадает, в логах скрыт (`no_log`).
5. Включить стенды: переменная репозитория `ENABLE_STANDS=true`.
6. На раннере нужны: `ansible-core`, `rsync`, `python3`, Docker (ставит роль).

## Изоляция (репозиторий публичный)

- `stand-checks.yml` запускает self-hosted jobs только для PR из веток этого репозитория (`head.repo.full_name == github.repository`), ручного запуска и расписания. PR из форков на раннер не попадают.
- В настройках репозитория: Actions → General → «Require approval for all outside collaborators»; Environments → `stand` с required reviewers при необходимости.
- Раннер — отдельный пользователь без sudo; каждый стенд — свой compose-проект (`stand-<id>`), своя сеть и тома; ZAP сканирует только `stand-*`/порты стендов (guard в `reusable-zap.yml`).
- Docker-группа ≈ root на хосте: на dev-сервере не должно быть ничего, кроме dev-окружения и стендов.

## Что где выполняется

| На GitHub-hosted (`ubuntu-latest`) | На `[self-hosted, stand]` |
| --- | --- |
| actionlint, валидаторы процесса, shellcheck | `reusable-stand-lifecycle.yml` (deploy / destroy / rollback) |
| PHP quality: Pint, Larastan L8, PHPUnit + coverage, composer audit | `reusable-k6.yml` (smoke / load против `STAND_URL`) |
| frontend quality, size-limit, PHPBench, Infection | `reusable-playwright-stand.yml` (e2e + UI-пробы против стенда) |
| `security.yml`: gitleaks, OpenGrep, Trivy | `reusable-lighthouse.yml` (LCP/CLS/TBT/бюджеты) |
| `infra-ci.yml`: yamllint, ansible-lint, syntax-check, Molecule | `reusable-zap.yml` (DAST, только стенд) |
| ui-probes self-test, visual (в Playwright-образе) | `stand-ttl-cleanup.yml` (ночная уборка) |

Правило: всё, что не требует запущенного приложения, остаётся на GitHub-hosted (чисто, параллельно, без доступа к серверу).

## Стоимость

- Self-hosted раннеры для GitHub бесплатны: минуты не списываются. Объявленная плата $0.002/мин за self-hosted в приватных репозиториях отложена на неопределённый срок; для публичного репозитория Actions бесплатны в любом случае.
- Платим только за сам dev-сервер (уже есть). Эфемерные VM в облаке (опционально), см. `terraform-rf-guide.md`.

## Обслуживание

- Обновление раннера: поднять `runner_version` + `runner_sha256` в `group_vars/dev.yml` и перезапустить `setup-runner.yml` (раннер также самообновляется).
- Снять раннер: Settings → Actions → Runners → Remove, затем `systemctl disable --now actions-runner`.
