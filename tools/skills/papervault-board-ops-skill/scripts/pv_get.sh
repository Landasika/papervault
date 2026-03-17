#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/pv_common.sh"

# API: GET /api/v1/papers/{paper_id}
# Usage: ./pv_get.sh <paper_id>
ID="${1:?paper id required}"

curl -fsS "${PV_BASE_URL}/api/v1/papers/${ID}" \
  -H "X-API-Token: ${API_TOKEN}"

echo
