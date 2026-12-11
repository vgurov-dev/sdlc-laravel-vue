---
name: vps-deploy-integration-gate
description: Mandatory post-deploy verification gate for the project VPS (test or staging profile on a single IP). Use after setup-server.sh or scripts/deploy/deploy.sh on the server; before marking VPS deploy work done.
---

# VPS Deploy Integration Gate

**Profile:** read `project-profile.yaml` — `remote.*`, `compose.file`, `compose.overrides.*`, `compose.app_service`, `qa.health_endpoint`. If `remote.model: none` → skill **n/a**.

**Prerequisite:** `.cursor/skills/vps-ci-cd-delivery/SKILL.md` — know which profile (test vs staging) should be active.

**Not a substitute for:** `scripts/deploy/preflight-local-deploy.sh` (prove deploy-script changes on the current machine **before** VPS), `docker-compose-runtime-preflight` (local dev), or `backend-docker-integration-gate` (local Laravel changes).

## When to use this skill

Run after **every** remote deploy or bootstrap that should serve traffic:

- First `setup-server.sh` + `scripts/deploy/deploy.sh test`
- Manual `scripts/deploy/deploy.sh` on server (test or staging)
- Infra changes to nginx compose, env, or TLS on VPS

## Applicability formula

- **When to apply:** deploy script exited 0 on the server.
- **Must:** collect reproducible evidence from the **server** (SSH) or workflow logs.
- **Must not:** mark VPS work **done** on green GitHub job alone if HTTP(S) health on server fails.
- **Done when:** health check passes, required containers Up, and evidence block filled.
- **If conflict:** **fail closed** — `failed` or `blocked`, not `done`.

## Mandatory checks

Run on server as **`remote.deploy_user`** from **`remote.app_path`** unless noted.

### 1. Identify active profile

| Profile | Compose files | Expected health |
|---------|---------------|-----------------|
| test | `compose.file` + `compose.overrides.test` | `remote.health_url.test` |
| staging | `compose.file` + `compose.overrides.staging` | `remote.health_url.staging` |

Set shell var for checks (substitute paths from profile):

```bash
# test:
COMPOSE=( -f <compose.file> -f <compose.overrides.test> )
# staging:
COMPOSE=( -f <compose.file> -f <compose.overrides.staging> )
```

### 2. Container state

```bash
docker compose "${COMPOSE[@]}" ps -a
```

**Pass:** `compose.app_service`, `compose.http_service`, `compose.db_service`, `queue-worker` are **Up**. `inertia-ssr` Up if SSR enabled in env. `portainer` Up if in profile.

**Fail:** any required service `Exited`, `Restarting`, or missing.

### 3. Application health

```bash
curl -sfI "http://localhost<qa.health_endpoint>" | head -n 1
curl -sfI "http://<PUBLIC_IP><qa.health_endpoint>" | head -n 1
```

**Staging profile:** use `remote.health_url.staging` scheme/host; add `-k` only for self-signed IP cert.

```bash
curl -sfkI "https://localhost<qa.health_endpoint>" | head -n 1
curl -sfkI "https://<PUBLIC_IP><qa.health_endpoint>" | head -n 1
```

Expect `HTTP/1.1 200` or valid redirect chain ending in 200 for `/`.

If deploy script log exists:

```bash
tail -50 src/storage/logs/deploy-test.log   # test only
```

### 4. Laravel sanity (via compose exec)

```bash
docker compose "${COMPOSE[@]}" exec <compose.app_service> php artisan migrate:status --no-interaction
docker compose "${COMPOSE[@]}" exec <compose.app_service> php artisan about --only=environment,cache,drivers
```

**Pass:** migrations applied, no obvious misconfig (`APP_ENV`, `APP_DEBUG` match intended profile).

### 5. Queue worker alive

```bash
docker compose "${COMPOSE[@]}" logs --tail=30 queue-worker
```

**Pass:** worker running without crash loop.

### 6. Security smoke (single VPS)

- [ ] Portainer admin created **or** ports 9000/9443 restricted in UFW
- [ ] SSH works on port **`remote.ssh_port`** as **`remote.deploy_user`**; root SSH denied
- [ ] No unexpected world-open admin ports (review `sudo ufw status`)

### 6b. Search paired probe (optional, recommended after search-client deploys; skip when the project has no search)

When the deploy includes search-client / admin-search / public-search changes:

- [ ] Public search query (name ≥3 chars) returns success or empty (not engine-error)
- [ ] The same (or a staff) query in the admin search screen does **not** show `SEARCH_UNAVAILABLE` while `<search-service>` is healthy
- [ ] Prefer failing closed / warning in diagnose output if Admin UNAVAILABLE and public OK (split-brain)

Not a substitute for PHPUnit live Feature in Cursor env.

### 6c. Reindex / queue → search engine (when the deploy touches index sync / reindex jobs)

- [ ] `queue-worker` Up (mandatory §5) **and** can resolve the Compose host `<search-service>`
- [ ] Optional one-shot from app: dispatch a sync rebuild for a tiny dataset **or** run the reindex command and confirm the journal terminal status ≠ Failed with empty logs
- [ ] If the journal UI shows a logs view, at least one phase/event row exists after a forced reindex attempt (success **or** failure with root cause — not blank)
- [ ] On failure: collect `docker compose logs --tail=100 queue-worker app <search-service>` into diagnose evidence

Enqueue-only green in Cursor PHPUnit is **not** VPS proof.

### 7. CI/CD linkage (if deploy was via Actions)

- [ ] Workflow run URL recorded
- [ ] Profile `ci.blocking_jobs` green on PR before deploy (see `ci.primary_workflow`)
- [ ] Telegram notify received if configured

## Acceptable / unacceptable

| Acceptable | Unacceptable |
|------------|--------------|
| Health 200 on localhost and public IP | Workflow green but site 502/timeout |
| Evidence pasted with commands + output | "Deployed successfully" without curl/ps |
| Staging `-k` only for self-signed IP cert | Ignoring TLS errors on production-like staging without documenting |
| One failed queue log line investigated | Crash-looping `queue-worker` ignored |

## Verdict

| Verdict | Condition |
|---------|-----------|
| **pass** | All mandatory checks pass; evidence recorded |
| **failed** | Deploy ran but health/containers/Laravel checks fail |
| **blocked** | Cannot SSH, secrets missing, or wrong profile unknown |

## Evidence output

Use template from [`../vps-ci-cd-delivery/reference.md`](../vps-ci-cd-delivery/reference.md#deploy-evidence-template).

Minimum fields: profile, SHA, `docker compose ps` snippet, curl status line, timestamp.

## Escalation commands

```bash
docker compose "${COMPOSE[@]}" logs --tail=200 nginx app
docker compose "${COMPOSE[@]}" exec app php artisan optimize:clear --no-interaction
# Re-run deploy after fix:
bash ./scripts/deploy/deploy.sh test dev
# or
bash ./scripts/deploy/deploy.sh staging main
```
