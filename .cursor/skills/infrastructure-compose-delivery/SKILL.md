---
name: infrastructure-compose-delivery
description: Delivers Docker Compose, container images, and nginx edge config changes for this project. Use when editing docker-compose*.yml, docker/nginx, docker/php Dockerfile, service healthchecks, env profiles (default/test/staging/production), or adding internal services.
---

# Infrastructure Compose Delivery

## When to use

Activate for **changes to the platform stack**, not Laravel feature code in `src/`.

Triggers: `docker-compose.yml`, `docker-compose.test.yml`, `docker-compose.staging.yml`, `docker-compose.production.yml`, `docker/nginx/`, `docker/php/Dockerfile`, new Compose service, port publish policy, healthchecks, volumes, networks, `docs/platform/specs/`.

**Pair with:** `docker-compose-runtime-preflight` after edits (prove stack runs).
**Not for:** VPS SSH deploy — see `vps-ci-cd-delivery`.
**Not for:** `.github/workflows/` — see `ci-workflow-delivery`.

## Source of truth

| Doc | Scope |
| --- | --- |
| `docs/platform/specs/SPEC-FORMAT.md` | Comment/header standard for specs, compose, env examples |
| `docs/platform/specs/README.md` | Spec registry |
| `docs/platform/specs/production-deploy-spec.md` | production profile (create per project) |
| `docs/arch/ARCHITECTURE_VISION.md` | internal-only services (e.g. search engine) |
| `docs/platform/specs/ci-cd-test-spec.md` | test profile |
| `docs/platform/manuals/StagingSecurityHardening.md` | staging bind addresses, TLS |
| `docker-compose.yml` + overrides | actual topology |

## Profiles (must know)

| Profile | Files | Public edge | Extra services |
| --- | --- | --- | --- |
| **local default** | `docker-compose.yml` | `default.conf`, env ports | search engine (internal), db admin UI (optional) |
| **test** | + `docker-compose.test.yml` | `test.conf`, HTTP 80 | inertia-ssr optional |
| **staging** | + `docker-compose.production.yml` + `docker-compose.staging.yml` | `staging.conf`, TLS | monitoring (+ shared production services) |
| **production** | + `docker-compose.production.yml` | `production.conf`, TLS (e.g. Let's Encrypt) | log shipping, search engine; extras per `OQ-PROD-<nn>` decisions |

**Single-IP model (`remote.model: single-ip`):** test and staging **replace** each other on one host — `vps-ci-cd-delivery`. Production is a separate host unless the spec says otherwise.

> The profile/file table above is a typical default topology — adapt it to your `compose.overrides` in `project-profile.yaml`.

## Workflow

1. **Planner scope** — which profile(s), which services, rollback plan.
2. **Edit** compose/nginx/Dockerfile with minimal diff.
3. **Validate config** (repo root):
   ```bash
   docker compose config
   docker compose -f docker-compose.yml -f docker-compose.test.yml config
   docker compose -f docker-compose.yml -f docker-compose.production.yml -f docker-compose.staging.yml config
   docker compose -f docker-compose.yml -f docker-compose.production.yml config
   ```
4. **Bring up** affected profile and run `docker-compose-runtime-preflight`.
5. **Smoke** — HTTP through nginx, service-specific health (see profile table).
6. Record evidence for `infrastructure-auditor` (INF-01, INF-02).

## Nginx (in this skill — no separate nginx skill until edge complexity grows)

Configs: `docker/nginx/default.conf`, `test.conf`, `staging.conf`, `production.conf` (draft).

| Rule | Detail |
| --- | --- |
| Upstream | `app:9000` or project convention — match existing files |
| TLS staging | `ssl/` volume; see `StagingSecurityHardening.md` |
| Test | HTTP only on 80 — no accidental TLS in test profile |
| Reload | config change → recreate nginx container or document `nginx -s reload` in entrypoint |
| SSR | If Inertia SSR — align with `inertia-ssr` service and nginx proxy rules |

**Unacceptable:** new public port for internal DB/search without ADR; copying full staging nginx into default profile.

## Docker / Compose rules

| Must | Must not |
| --- | --- |
| `restart` policy on daemons in prod profiles | `$guarded = []` style — unpinned `latest` on critical data services without note |
| Healthchecks on new long-running services | Publish host port for internal-only engines (search-engine pattern) |
| Use named volumes for state | Bind-mount docker.sock without documenting risk (promtail/portainer) |
| `depends_on` + health where order matters | Change `container_name` without updating promtail/docs |

## New service checklist

- [ ] Service in correct profile only (not all overrides by default)
- [ ] Join the project network (see `docker-compose.yml`) unless an isolated reason is documented
- [ ] Env vars in `.env.example` / `.env.test.example` — not secrets in compose
- [ ] `docker compose config` clean for all affected profiles
- [ ] Auditor can reproduce `docker compose ps` service list from plan

## Observability hooks

If adding log shipping: coordinate with `observability-platform-gate` — promtail paths in `docker/promtail/config.yml`, Laravel `storage/logs` mount.

## Output contract

- Code changes under `docker/`, `docker-compose*.yml`
- Plan/evidence: `docs/epic/<epic>/plans/infrastructure-generator/` or `docs/platform/`
- INF-01/INF-02 evidence in handoff

## Failure / blocked

- `docker compose config` fails → **blocked**
- Required service Exited after `up -d` → **blocked** until root cause in evidence
- Spec drift (`ci-cd-test-spec.md`) → fix spec or code same task
