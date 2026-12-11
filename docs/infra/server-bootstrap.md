# Подготовка dev-сервера (Ansible)

Только dev-сервер и стенды, никогда прод: все плейбуки проверяют `env_kind=dev`.
Плейбук: `infra/ansible/playbooks/bootstrap-dev.yml` — роль `server-hardening` (тег `hardening`), затем `docker-compose` (тег `docker`).

## Что настраивает `server-hardening`

| Блок | Что делается |
| --- | --- |
| Пользователь | `deploy_user` (по умолчанию `deploy`), sudoers drop-in `/etc/sudoers.d/<user>` (проверка `visudo -cf`), ключи из `deploy_ssh_authorized_keys` |
| SSH | `/etc/ssh/sshd_config.d/00-hardening.conf` (проверка `sshd -t`): `Port {{ ssh_port }}`, `PermitRootLogin no`, вход только по ключу, `MaxAuthTries`, `AllowUsers`. Файл грузится первым — первое значение ключа в sshd выигрывает, поэтому drop-in'ы cloud-init не включат пароли обратно. При активном `ssh.socket` (Ubuntu 24.04) порт задаётся в `/etc/systemd/system/ssh.socket.d/override.conf` |
| UFW | `ssh_port/tcp` открывается **до** включения фаервола, `80/443`, порты стендов `stand_port_base..+999` (при `stand_routing: port`), `ufw_extra_rules`; входящие — deny, исходящие — allow |
| fail2ban | jail `sshd` на `ssh_port`, `backend = systemd` |
| ОС | `unattended-upgrades` (security-обновления), часовой пояс `server_timezone`, swap-файл `server_swap_mb` (0 — без swap) |

**Защита от потери доступа:**
- роль падает до изменения SSH, если `deploy_ssh_authorized_keys` пуст **и** `~deploy/.ssh/authorized_keys` отсутствует или пуст;
- `deploy_user` обязан быть в `ssh_allow_users`;
- новый порт открывается в UFW до перезапуска sshd; текущий порт подключения (22) остаётся открытым, пока Ansible не подключится на `ssh_port`, — на следующем прогоне правило для 22 удаляется;
- конфиг sshd проверяется `sshd -t` до применения; перезапуск sshd не рвёт текущую сессию.

## Первый запуск

1. `cd infra/ansible && ansible-galaxy collection install -r requirements.yml`.
2. `cp group_vars/dev.yml.example group_vars/dev.yml` — заполнить `deploy_ssh_authorized_keys` (ваш публичный ключ), `ssh_port`, `server_timezone`, `server_swap_mb`.
3. `cp inventory/dev.ini.example inventory/dev.ini` — для первого прогона: `ansible_user=root ansible_port=22` (или начальный пользователь провайдера с sudo).
4. `ansible-playbook playbooks/bootstrap-dev.yml` — hardening + Docker.
5. Проверить вход в **новой** сессии, не закрывая старую: `ssh -p <ssh_port> deploy@<host> sudo -n true`.
6. В `inventory/dev.ini`: `ansible_user=deploy ansible_port=<ssh_port>`.
7. `ansible-playbook playbooks/bootstrap-dev.yml --tags hardening` — идемпотентный повтор на новом порту, закрывает 22 в UFW.
8. Раннер: `RUNNER_REGISTRATION_TOKEN=<токен> ansible-playbook playbooks/setup-runner.yml` (`docs/infra/self-hosted-runner.md`).

Повторные прогоны безопасны: роль идемпотентна. Отключить hardening (например, сервер уже настроен провайдером): `server_hardening_enabled: false`.
