#!/usr/bin/env bash
set -euo pipefail

# Shared config
PV_BASE_URL="${PV_BASE_URL:-http://127.0.0.1:8000}"
API_TOKEN="${API_TOKEN:-dev-token}"

# Common helpers
err() { echo "[pv] $*" >&2; }
need_cmd() { command -v "$1" >/dev/null 2>&1 || { err "missing command: $1"; exit 127; }; }

need_cmd curl
