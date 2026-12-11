#!/usr/bin/env bash
# Idempotent Docker Engine bootstrap for the Cloud Agent VM.
#
# The project stack runs entirely in Docker Compose, but the Cloud Agent base
# image ships without Docker, and the VM is a nested container (no systemd).
# This script installs Docker when missing, applies nested-container-safe daemon
# settings, and starts dockerd as a plain background process.
#
# Nested-container specifics handled here:
#   - storage-driver "fuse-overlayfs": the kernel "overlay" mount fails with
#     EINVAL inside this VM, so the containerd snapshotter is disabled and the
#     classic fuse-overlayfs driver is used instead.
#   - iptables-legacy: Docker's nftables NAT does not masquerade traffic from
#     user-defined bridge networks here, so containers on the compose app
#     network cannot reach the internet. Switching the iptables alternative to
#     the legacy backend fixes outbound NAT.
set -euo pipefail

log() { printf '\033[36m[ensure-docker]\033[0m %s\n' "$*"; }

install_docker() {
  if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
    log "Docker already installed: $(docker --version)"
    return 0
  fi
  log "Installing Docker Engine + Compose plugin..."
  sudo install -m 0755 -d /etc/apt/keyrings
  if [ ! -f /etc/apt/keyrings/docker.gpg ]; then
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
      | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
    sudo chmod a+r /etc/apt/keyrings/docker.gpg
  fi
  local codename
  codename="$(. /etc/os-release && echo "$VERSION_CODENAME")"
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu ${codename} stable" \
    | sudo tee /etc/apt/sources.list.d/docker.list >/dev/null
  sudo apt-get update -qq
  # fuse3 pulls in an interactive conffile prompt for /etc/fuse.conf; with no
  # TTY (build pods) dpkg aborts unless we force-keep existing conffiles.
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
    -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold \
    docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin \
    fuse-overlayfs iptables >/dev/null
  sudo DEBIAN_FRONTEND=noninteractive dpkg --configure -a --force-confdef --force-confold >/dev/null 2>&1 || true
  log "Installed: $(docker --version)"
}

configure_daemon() {
  sudo mkdir -p /etc/docker
  # Overwrite is idempotent; keeps nested-container-safe settings authoritative.
  echo '{
  "features": {"containerd-snapshotter": false},
  "storage-driver": "fuse-overlayfs"
}' | sudo tee /etc/docker/daemon.json >/dev/null
  # Use the legacy iptables backend so NAT works for user-defined bridges.
  if [ -x /usr/sbin/iptables-legacy ]; then
    sudo update-alternatives --set iptables /usr/sbin/iptables-legacy >/dev/null 2>&1 || true
    sudo update-alternatives --set ip6tables /usr/sbin/ip6tables-legacy >/dev/null 2>&1 || true
  fi
}

start_daemon() {
  if sudo docker info >/dev/null 2>&1; then
    log "dockerd already running"
    sudo chmod 666 /var/run/docker.sock 2>/dev/null || true
    return 0
  fi
  # Use a root-owned, world-writable log path created explicitly so the redirect
  # never fails on a stale file owned by another user (e.g. from a snapshot).
  local logf=/var/log/cloud-agent-dockerd.log
  sudo install -m 666 /dev/null "$logf" 2>/dev/null || logf=/dev/null
  log "Starting dockerd (log: $logf)..."
  sudo sh -c "nohup dockerd >>'$logf' 2>&1 &"
  # Wait for the socket to accept connections (up to ~90s; container restore
  # from a snapshot can take a while).
  for _ in $(seq 1 90); do
    if sudo docker info >/dev/null 2>&1; then
      sudo chmod 666 /var/run/docker.sock 2>/dev/null || true
      log "dockerd is up: $(docker --version)"
      return 0
    fi
    sleep 1
  done
  log "ERROR: dockerd did not become ready in time. Recent log:"
  sudo tail -n 40 "$logf" 2>/dev/null || true
  return 1
}

install_docker
configure_daemon
start_daemon
