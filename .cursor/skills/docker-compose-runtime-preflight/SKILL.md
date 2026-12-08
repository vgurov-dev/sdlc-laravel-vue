---
name: docker-compose-runtime-preflight
description: Mandatory Docker Compose stack verification before backend/frontend development, auditor sign-off, and QA evidence. Reads compose.* from project-profile.yaml. Runtime-auditor must verify required services are up (not Exited).
---

# Docker Compose runtime preflight

**Instance values:** read `project-profile.yaml` at repo root (`compose.app_container`, `compose.node_container`, `compose.required_up`, …). Do not hardcode container names in evidence — cite profile keys.

## When to use this skill

Activate **before** any of:

- `backend-generator` / `frontend-generator` / `qa-generator` starting substantive work (code, tests, or execution evidence),
- `backend-auditor` / `frontend-auditor` / `qa-auditor` / `runtime-auditor` issuing an **approve** verdict when their scope touches runtime or frontend build tooling,
- marking implementation or QA stages **done** when those stages depend on a running Laravel app, browser-accessible UI, or **npm/Vite inside Compose**.

This repo expects PHP/Artisan **only inside** the `app` service (`docker compose exec app …`). Container name: **`compose.app_container`** from `project-profile.yaml` (e.g. `app`). Laravel Boost MCP tools assume the application context matches this project; if `app` is down, development and audits must **stop** until the stack is runnable.

**Frontend / Vite contract:** for any work that uses `npm` in this repo (`package.json`, Vite, Vue build), the **Node service must be part of the running stack**, not replaced by ad-hoc host Node or only `docker compose run --rm node` without proving the stack service is up. Compose service: **`compose.node_service`**; container: **`compose.node_container`** (default: `node`).

## Applicability formula

- **When to apply:** first command that needs `docker compose exec <compose.app_service>` or stack HTTP, or any npm/node for frontend.
- **Must:** confirm **`compose.required_up`** services are up, prove `exec` into **`compose.app_service`** works, HTTP via **`compose.http_service`** when UI scope; for frontend, prove **`compose.node_container`** is Up and accepts `exec`.
- **Must not:** mark **frontend** complete if **`compose.node_container` is not Up** (see § Node in stack).
- **Done when:** checks below pass or work is explicitly `blocked` with remediation steps.
- **If conflict:** **fail closed** — `blocked`, fix compose/MCP connectivity first.

## Mandatory checks (from repository root)

Run next to `docker-compose.yml`:

1. **Compose state**

   ```bash
   docker compose ps
   ```

   At minimum for full-stack work (from **`compose.required_up`**):

   - **`compose.app_service`** — **running** (container: **`compose.app_container`**).
   - For HTTP/UI: **`compose.http_service`** — **running**.

   **`runtime-auditor`** (and **qa-executor-phpunit**): require the **full default project stack** — see **All services up (runtime-auditor)** below.

### All services up (`runtime-auditor` mandatory)

`runtime-auditor` **must** verify that **all** Compose services of the **default** project are brought up and that **every daemon** is **running**, not only `app` or a subset.

1. From repo root:

   ```bash
   docker compose up -d
   ```

2. Expected service names (default profile, no `--profile ssr`) — confirm against `docker-compose.yml`:

   ```bash
   docker compose config --services
   ```

   Typical list: `composer`, `node`, `app`, `queue-worker`, `db`, `nginx` (+ optional `pgadmin`, monitoring, search engine) — the authoritative list is `compose.required_up` in `project-profile.yaml`. **`inertia-ssr`** is **not** in the default profile (requires `--profile ssr`).

3. Inspect **every** service state:

   ```bash
   docker compose ps -a
   ```

   (optional: `docker compose ps -a --format "table {{.Service}}\t{{.State}}\t{{.Status}}"`)

4. **Pass:** for each service **except the exemptions below**, **State** is **running** / **Up** — **not** `Exited`, **not** `Dead`.

   - **`compose.one_shot_ok_exited`** (e.g. `composer`): may show `Exited` — document in evidence.
   - **`inertia-ssr`:** only required when the feature **explicitly** validates SSR; then `docker compose --profile ssr up -d` and include that profile in evidence.

5. **Fail `approved`:** if any **non-exempt** service is missing, **Exited**, or unreachable after `docker compose up -d`.

6. **Evidence:** paste or attach `docker compose ps -a` (or the table format) in runtime audit notes with timestamp.

3. **App container executable (Laravel Boost / Artisan contract)**

   ```bash
   docker compose exec <compose.app_service> php artisan about
   ```

   If this fails, do not proceed with backend/frontend implementation or auditor approval that depends on runtime. Remediate (`docker compose up -d`, fix `.env`, fix mounts) until it succeeds.

4. **Node in stack — required for frontend/qa/runtime when JS/Vue/Vite/npm scope**

   - **`compose.node_service`** Up; container **`compose.node_container`** not Exited.

     ```bash
     docker compose exec <compose.node_service> node -v
     docker compose exec <compose.node_service> npm -v
     ```

   - Preferred npm evidence: `docker compose exec <compose.node_service> npm run build`.

   - **`docker compose run --rm <compose.node_service> …`** only when stack node is proven Up; not a substitute for **done** / **approved**.

   If node is Exited: `docker compose logs <compose.node_service>`, `docker compose up -d <compose.node_service>`. Fail closed until Up or waiver in `events.log`.

5. **Web entrypoint (when the feature touches Inertia/Vue, routes, or user-visible behavior)**

   - Resolve base URL: `APP_URL` in `src/.env` (e.g. `http://localhost`) and port mapping from root `.env` / `NGINX_PORT` (e.g. host `8080` → container `80`).
   - Smoke check (pick one):

     - `curl -sfI "$APP_URL"` or `curl -sfI "http://localhost:8080"` (adjust port to match `NGINX_PORT`),
     - or browser open of the same URL and the feature route.

   If nginx or curl fails, treat as **blocked** for UI/QA sign-off until the stack serves HTTP.

6. **Laravel Boost MCP**

   - MCP is used from the IDE against this project; **effective** Boost usage requires a healthy Laravel app and consistent project root. If `docker compose exec app php artisan about` fails, treat Boost/MCP as **unavailable** for this session: stop, bring `app` up, re-run step 2, then continue.

## Search index schema (when the project has an external search engine and search is in scope)

Activate when the wave touches public search, admin search, the indexer, or the engine config (`docker/<search-service>/*`).

A healthy `<search-service>` container ≠ a fresh index. Stale index volumes cause `INDEX_DRIFT` / `SEARCH_UNAVAILABLE` while the container stays Up.

**Must (local Cursor / laptop):**

```bash
bash <ensure-search-script>   # project script: wipe volume on schema drift + reindex
```

Rule: `.cursor/rules/search-index-full-rebuild.mdc`.

**Must not:** claim search runtime OK after only `docker compose up -d <search-service>` when the live index description lacks required attributes.

## Remediation (allowed automation)

- `docker compose up -d` — include **`compose.node_service`** so node container is running.
- Search scope: `bash <ensure-search-script>` after compose is Up.
- Re-check steps 1–6 (including **All services up** for `runtime-auditor`).
- If MCP still fails after `app` is healthy, fix IDE MCP server config / project path — do not “finish” the stage silently.

## Evidence for auditors / QA

Record in audit notes or QA evidence:

- For **`runtime-auditor`:** full `docker compose ps -a` (or table format) proving **all** default services Up per **All services up** section.
- Timestamped outcome of `docker compose ps` (must show **`compose.required_up`** services; node container when frontend/npm scope).
- Success line or short output from `docker compose exec app php artisan about`.
- For frontend/npm scope: output of `docker compose exec node node -v` and `npm -v` (or successful `npm run build` via **`exec node`**).
- For UI scope: HTTP smoke result (curl exit 0 or explicit browser check).

## Acceptable / Unacceptable

- **Acceptable:** `blocked` verdict with exact failing command and fix steps.
- **Unacceptable:** `approved` / `done` while `docker compose exec app` cannot run.
- **Unacceptable:** Frontend **done** while **`compose.node_container` is not Up** (unless explicit waiver in `events.log`).
- **Unacceptable:** QA “pass” for a Vue/Vite feature with npm evidence only from host Node or only `run --rm` while **node stack service is down** — fail closed or document waiver.
- **Unacceptable:** QA “pass” based only on PHPUnit without noting that tests were **not** run via `docker compose exec app` when that is the repo standard.
