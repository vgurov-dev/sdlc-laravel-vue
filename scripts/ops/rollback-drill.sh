#!/usr/bin/env bash
# Rollback drill for an ephemeral stand on the DEV server (docs/infra/rollback-drill.md).
# Deploys the current commit twice (release N, then N+1), rolls back to N, checks health, records timings.
#
# Usage (on the dev server / stand runner, from the repo root):
#   scripts/ops/rollback-drill.sh [stand_id]        # default: drill-<yyyymmdd>
# Env: KEEP_STAND=1 to skip teardown; ANSIBLE_EXTRA="-e stand_routing=traefik" for extra vars.
# Refuses to run unless env_kind=dev (enforced by the playbooks). Never prod.
set -euo pipefail

STAND_ID="${1:-drill-$(date +%Y%m%d)}"
PB=infra/ansible/playbooks
ARGS=(-i "localhost," -c local -e target_hosts=localhost -e env_kind=dev -e "stand_id=${STAND_ID}" -e "stand_src=${PWD}")
read -r -a EXTRA <<< "${ANSIBLE_EXTRA:-}"
export ANSIBLE_CONFIG=infra/ansible/ansible.cfg

ts() { date +%s; }
log() { printf '[rollback-drill %s] %s\n' "$(date +%H:%M:%S)" "$*"; }

cleanup() {
  if [[ "${KEEP_STAND:-0}" != "1" ]]; then
    log "teardown stand-${STAND_ID}"
    ansible-playbook "${ARGS[@]}" "${EXTRA[@]}" "$PB/destroy-stand.yml" >/dev/null || true
  fi
}
trap cleanup EXIT

t0=$(ts); log "deploy release N";   ansible-playbook "${ARGS[@]}" "${EXTRA[@]}" "$PB/deploy-stand.yml"
t1=$(ts); log "deploy release N+1"; ansible-playbook "${ARGS[@]}" "${EXTRA[@]}" "$PB/deploy-stand.yml"
t2=$(ts); log "rollback to N";      ansible-playbook "${ARGS[@]}" "${EXTRA[@]}" "$PB/rollback-stand.yml"
t3=$(ts)

log "RESULT stand-${STAND_ID}: deploy N=$((t1 - t0))s, deploy N+1=$((t2 - t1))s, rollback (incl. healthcheck)=$((t3 - t2))s"
log "Record the result in docs/infra/rollback-drill.md (journal table)."
