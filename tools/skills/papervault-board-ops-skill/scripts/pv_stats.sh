#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/pv_common.sh"

# API: GET /api/v1/stats
curl -fsS "${PV_BASE_URL}/api/v1/stats" -H "X-API-Token: ${API_TOKEN}"
echo
