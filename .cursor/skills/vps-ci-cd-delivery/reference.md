# VPS CI/CD Reference

**Instance values:** `project-profile.yaml` → `remote.*`, `compose.file`, `compose.overrides.*`.

## GitHub Deploy Key (required for server deploy)

Deploy runs on the VPS via `git pull`. The server needs a read-only Deploy Key:

- Path on server: `<remote.app_path>/.ssh/id_ed25519.pub` (typical: `/home/deploy/.ssh/...`)
- GitHub: Repo → Settings → Deploy keys → read-only
- Title suggestion: `<project>-vps-deploy`

`TEST_*` / `STAGING_*` GitHub Actions secrets are **not used** — there is no SSH deploy workflow in GHA.

## Compose commands on server

From **`remote.app_path`** as **`remote.deploy_user`**:

```bash
# Test profile
docker compose -f <compose.file> -f <compose.overrides.test> ps -a

# Staging profile (production stack + staging overlay)
docker compose -f <compose.file> -f docker-compose.production.yml -f <compose.overrides.staging> ps -a
```

## Service URLs (IP-based)

### Test profile (`docker-compose.test.yml`)

Переключатель: `TEST_ADMIN_ACCESS=public|tunnel` в `.env.test` (только test).

| `TEST_ADMIN_ACCESS` | pgAdmin | Portainer |
|---------------------|---------|-----------|
| `public` | `http://<IP>:5050` | `http://<IP>:9000` |
| `tunnel` | SSH → `http://localhost:5050` | SSH → `http://localhost:9000` |

Laravel: `http://<IP>/` (always public).

### Staging profile (`docker-compose.staging.yml`)

| URL | Service | Notes |
|-----|---------|-------|
| `https://<IP>/` | Laravel (TLS) | Public |
| `http://localhost:5050` | pgAdmin | SSH tunnel only |
| `http://localhost:9000` | Portainer | SSH tunnel only |

See `docs/platform/manuals/StagingSecurityHardening.md`.

## Rollback (manual)

```bash
ssh -p <remote.ssh_port> <remote.deploy_user>@<IP>
cd <remote.app_path>
git log --oneline -5
git checkout <KNOWN_GOOD_SHA>
# Test profile:
bash ./scripts/deploy/deploy.sh test dev
# Staging profile:
bash ./scripts/deploy/deploy.sh staging v1.0.0
```

Record SHA and reason in deploy notes.

## Postgres backup (canonical)

Host disk, gzip, last 7: `backups/<env>/db-YYYYMMDD-HHMMSS.sql.gz` via
`backup_database()` in `scripts/deploy/lib/common.sh`. Same glob for deploy-before-migrate
and the scheduled job. No S3, no client-side encrypt. Do not add `~/bin/backup-db.sh`.

After merge to `dev` (one command, user crontab of `deploy`, daily `17 3 * * *`):

```bash
cd <remote.app_path> && git pull origin dev && bash scripts/deploy/backup-db.sh --install
```

Dump now: `bash scripts/deploy/backup-db.sh`  
Remove schedule: `bash scripts/deploy/backup-db.sh --uninstall`  
Log: `.deploy-logs/backup-db.log`. Env from `.deploy-active-profile` unless `test|staging|prod` is passed.

## Evidence block (post-deploy)

- Profile: test | staging
- Branch / SHA deployed
- Command: `scripts/deploy/deploy.sh` on server
- Health: `curl -fsS http://localhost/` or `https://localhost/` (staging)
- `docker compose ps` — all required services Up
- Log tail: `src/storage/logs/deploy-test.log` or `deploy-staging.log`

## Gaps / notes

1. `deploy-staging.sh` references removed — use `deploy.sh staging`.
2. Staging deploy has HTTP(S) health check in `deploy.sh` (same as test).
3. Single VPS: only one compose profile active at a time.
