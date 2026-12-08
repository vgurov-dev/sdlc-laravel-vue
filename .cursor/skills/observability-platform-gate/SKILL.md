---
name: observability-platform-gate
description: Observability gate for colocated monitoring on staging and production (reference stack: Uptime Kuma, Beszel, Dozzle, autoheal; heavier stacks such as Grafana/Loki/Promtail were deliberately dropped). OPTIONAL — adapt or delete if the project uses other monitoring. Activate when changing those Compose services or their ports.
---

# Observability Platform Gate

> Kit note: reference monitoring decision (lightweight colocated stack instead of Grafana/Loki/Promtail). Record your own decision as an ADR (`docs/arch/ADR.md`) and operator steps in `docs/platform/manuals/production-operator-runbook.md`; edit this skill if your stack differs.

## When to activate

- Changes to `uptime-kuma`, `beszel`, `beszel-agent`, `dozzle`, or `autoheal` in `docker-compose.production.yml` / `docker-compose.staging.yml`
- Changes to `KUMA_PORT`, `BESZEL_PORT`, `DOZZLE_PORT`, or `docker/dozzle/users.yml`
- **Not** for Laravel `Log::` usage unless the monitoring services change

## Stack

| Service | Role | Default host port |
| --- | --- | --- |
| Uptime Kuma | HTTP/SSL checks, Telegram and email | `KUMA_PORT` `3001` |
| Beszel hub | Host and container metrics | `BESZEL_PORT` `8090` |
| Beszel agent | Host network, no published port | — |
| Dozzle | Live container logs | `DOZZLE_PORT` `8080` |
| autoheal | Restarts containers labeled `autoheal=true` | none |

`db` and the search engine have no autoheal label. Ports are not rewritten to `127.0.0.1` by `harden_env_bindings`.

## Checks

```bash
COMPOSE=( -f docker-compose.yml -f docker-compose.production.yml )
docker compose "${COMPOSE[@]}" config --services | sort
# expect: uptime-kuma beszel beszel-agent dozzle autoheal
# absent: heavy log/metrics stacks you deliberately dropped
```

Staging adds `-f docker-compose.staging.yml` and must show the same monitoring services. Dozzle password in `docker/dozzle/users.yml` must not stay `change_me` on a host where `DOZZLE_PORT` is reachable.
