---
name: vps-ci-cd-delivery
description: Delivers VPS bootstrap and Docker Compose test/staging profiles. Use when working on VPS setup, setup-server.sh, scripts/deploy/deploy.sh, Portainer, UFW, or server-side deploy. Instance SSH/port/paths from project-profile.yaml (remote.*). Deploy is manual on the VPS (not GitHub Actions).
---

# VPS CI/CD Delivery

## Profile (read first)

Read **`project-profile.yaml`** at repo root before any VPS work. If missing → **blocked**.

| Key | Use |
| --- | --- |
| `remote.model` | `none` → this skill **n/a** (local-only project) |
| `remote.ssh_port`, `remote.deploy_user`, `remote.app_path` | SSH and server paths in commands below |
| `compose.overrides.test`, `compose.overrides.staging` | Compose override filenames per profile |
| `remote.health_url.test`, `remote.health_url.staging` | Expected health URL templates (`<ip>` → public IP) |
| `ci.primary_workflow` | Quality gates on push (no GHA deploy) |

Instance values (SSH port, deploy user, app path) come **only** from `project-profile.yaml` → `remote.*`; do not hardcode them in commands.

## When to use this skill

Activate for any task touching **remote VPS** delivery — not local `docker compose up` (see `docker-compose-runtime-preflight` for that).

Triggers: VPS, server-side deploy, `setup-server.sh`, `scripts/deploy/deploy.sh`, Portainer, Fail2ban, UFW, backup on server, GitHub Deploy Key for `git pull`.

## Source of truth (read first)

| Doc | Scope |
|-----|--------|
| [`docs/platform/specs/ci-cd-test-spec.md`](../../../docs/platform/specs/ci-cd-test-spec.md) | Test bootstrap + deploy architecture |
| [`docs/platform/manuals/ci-cd-test-notes.md`](../../../docs/platform/manuals/ci-cd-test-notes.md) | Operational risks and checklists |
| [`reference.md`](reference.md) | Single-VPS model, operator SSH, commands |

If repo code and spec diverge, **fix spec or code in the same task** — do not leave silent drift.

## Single VPS model (test = staging)

The default model (`remote.model: single-ip`) uses **one public IP** for both logical environments. Only **one Compose profile** runs at a time (same ports 80/443/9000/etc.).

| Trigger | Ref | Script | Compose files | App access |
|---------|-----|--------|---------------|------------|
| Test deploy | `dev` (default) | `scripts/deploy/deploy.sh test` | `compose.file` + `compose.overrides.test` | `remote.health_url.test` |
| Staging deploy | **semver tag** (`v1.0.0`) | `scripts/deploy/deploy.sh staging <tag>` | `compose.file` + `compose.overrides.production` + `compose.overrides.staging` | `remote.health_url.staging` |

**Must:** treat a staging deploy as **replacing** the test stack on the same host (and vice versa). Document which profile is active after each deploy.

**Must not:** assume test and staging run concurrently on one VPS without port/profile redesign.

## Applicability formula

- **When to apply:** bootstrap, redeploy, workflow/secret changes, server hardening, debugging failed remote deploy, or **editing** `scripts/deploy/**` / `setup-server.sh`.
- **Must:** after editing deploy scripts, run **Workflow 0** (`preflight-local-deploy.sh`) on the current machine. For VPS work: follow spec checklists, use **`remote.deploy_user`** + SSH port **`remote.ssh_port`** after bootstrap, verify GitHub Deploy Key before claiming VPS deploy works.
- **Must not:** skip local preflight and use the VPS as the first test of a new deploy script. Do not enable sparse-checkout on the agent/dev clone. Operator `deploy.sh` still runs **on the server** as `deploy` unless explicitly bootstrapping as root.
- **Done when (script change):** Workflow 0 is green on this environment. **Done when (VPS deploy):** active profile serves HTTP(S) health (see `vps-deploy-integration-gate`).
- **If conflict:** **fail closed** — do not mark deploy-script work done without local preflight; do not mark VPS deploy done without remote verification evidence.

## Workflow 0 — Local first (current environment)

**Before** any VPS `deploy.sh` / `setup-server.sh` change is claimed done, and **before** telling an operator to pull on the server:

```bash
bash scripts/deploy/preflight-local-deploy.sh
```

Runs on the **current** machine (laptop or Cursor Cloud Agent): unit tests, sparse-checkout rehearsal on a throwaway `git worktree` (does **not** sparse this clone), `docker compose … config` when Docker is up.

**Must not:** enable sparse-checkout on the agent/dev worktree (`docs/` stays). **Must not:** run full `deploy.sh` on the Cloud Agent as the proof (migrate/build). **Must not:** use the VPS as the first test of a new deploy script.

Rule: `.cursor/rules/deploy-local-first.mdc`. VPS health after merge: `vps-deploy-integration-gate`.

## Workflow A — One-time bootstrap (existing VPS)

Prerequisites on operator machine: Ed25519 key; root or initial sudo access on Ubuntu 24.04. Cloud firewall: **`remote.ssh_port`**, `80`, `443` (and `22` only during bootstrap). Test profile may also need `5050`/`9000`/`9443` if `TEST_ADMIN_ACCESS=public`. Staging/production: **do not** open admin ports — SSH tunnel only.

1. Copy and run bootstrap **on server as root**:
   ```bash
   scp -r scripts/server/ root@<IP>:/root/setup-server/
   ssh root@<IP> 'sudo bash /root/setup-server/setup-server.sh'
   ```
2. During script: add GitHub **Deploy Key** from printed `deploy` pubkey (read-only).
3. Add operator pubkey for `deploy` when prompted.
4. After hardening: **new terminal** test before closing session:
   ```bash
   ssh -p <remote.ssh_port> <remote.deploy_user>@<IP>
   ```
5. On server as **`remote.deploy_user`**: first deploy:
   ```bash
   cd <remote.app_path>
   bash ./scripts/deploy/deploy.sh test dev
   ```
6. In GitHub: add Deploy Key (read-only) for `git pull` on the server.
7. **Immediately** initialize Portainer admin at `http://<IP>:9000` or restrict UFW to operator IP first.

**Critical doc fact:** after bootstrap, `AllowUsers deploy` blocks **root SSH entirely** — emergency access is provider console only.

## Workflow B — Routine test deploy (`dev`)

**On server** (after `git push` to `dev`, CI runs in `.github/workflows/ci.yml` only — no auto-deploy):

```bash
ssh -p <remote.ssh_port> <remote.deploy_user>@<IP>
cd <remote.app_path>
bash ./scripts/deploy/deploy.sh test dev
```

Env files: `.env.test` / `src/.env.test` (or `.env.test.example` on first run). Log: `src/storage/logs/deploy-test.log`.

## Workflow C — Staging deploy (semver tag) on same VPS

1. Run preflight (no deploy):
   ```bash
   bash scripts/deploy/preflight-staging.sh
   ```
2. Prepare staging env once:
   ```bash
   cp .env.staging.example .env.staging    # edit secrets
   cp src/.env.staging.example src/.env.staging
   ```
3. Deploy (same tag as future prod):
   ```bash
   bash ./scripts/deploy/deploy.sh staging v1.0.0
   ```

**CI:** push/PR to `dev` runs `.github/workflows/ci.yml` (quality gates only, no deploy).

## Workflow E — Production deploy (separate VPS, semver tag)

Prod runs on a **dedicated VPS** (not the test/staging host).

```bash
sudo SETUP_PROFILE=production bash /root/setup-server/setup-server.sh   # once, as root
bash scripts/deploy/preflight-production.sh
bash scripts/deploy/deploy.sh prod v1.0.0
```

Add a project-specific cutover runbook under `docs/platform/manuals/` if production needs data migration after staging smoke.

## Workflow D — Security minimum (same IP)

Apply on every new VPS or when exposing admin UIs:

1. **Portainer / monitoring UIs / pgAdmin:** restrict UFW to operator IP(s), e.g.:
   ```bash
   sudo ufw delete allow 9000/tcp
   sudo ufw allow from <OPERATOR_IP> to any port 9000 proto tcp
   ```
2. **Fail2ban:** SSH on **`remote.ssh_port`**; avoid hammering SSH from misconfigured clients.
3. **Backups:** schedule `pg_dump` from `db` container — see [reference.md](reference.md).
4. **Secrets:** never commit `.env`, `.env.test`, `.env.staging`, or private keys.

## Relationship to other skills

| Skill | Role |
|-------|------|
| `docker-compose-runtime-preflight` | Local dev stack only — **not** VPS SSH deploy |
| local deploy preflight | `scripts/deploy/preflight-local-deploy.sh` — prove script changes on this machine before VPS |
| `vps-deploy-integration-gate` | Mandatory post-deploy verification on server |
| `backend-docker-integration-gate` | Local Laravel integration after code changes |
| `git-branch-handoff-preflight` | Push feature branch before handoff |

## Must / Must not

**Must**
- Read test spec before changing `scripts/setup-server.sh`, deploy scripts, or deploy workflows.
- After editing deploy scripts: run `bash scripts/deploy/preflight-local-deploy.sh` on the current machine (Workflow 0) before VPS.
- Use SSH port **`remote.ssh_port`** and user **`remote.deploy_user`** post-bootstrap in docs and operator SSH config.
- Record which profile (test vs staging) is active after deploy.
- Run `vps-deploy-integration-gate` before closing VPS deploy tasks.

**Must not**
- Use the VPS as the first test of a changed deploy script (run Workflow 0 first).
- Document root SSH login after `setup-server.sh` (only `deploy`).
- Approve VPS deploy without GitHub Deploy Key (read-only) for `git pull` on the server.
- Leave Portainer port 9000 open to `0.0.0.0/0` without admin initialized or IP restriction.

## Failure / blocked response

| Symptom | Likely cause | Action |
|---------|--------------|--------|
| SSH connection refused | Wrong port (`22` vs **`remote.ssh_port`**) or UFW | Fix operator SSH config / cloud firewall |
| `git ls-remote` fails on server | Missing Deploy Key | Add deploy pubkey in GitHub |
| Node build OOM | <2GB RAM | Add swap (setup script) or resize VPS |
| `docker info` permission denied | Group not applied | Re-login as `deploy` |
| Health check fails | Nginx/app not up | `docker compose … logs nginx app` |
| Staging deploy exits on TLS | Missing ssl pem files | Generate or copy certs |

Status **blocked** until remote evidence exists; status **failed** if deploy ran but health/integration gate fails.

## References

- [reference.md](reference.md) — secrets matrix, rollback, backup snippets, evidence template
