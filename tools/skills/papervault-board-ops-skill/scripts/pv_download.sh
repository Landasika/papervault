#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/pv_common.sh"

# API: GET /api/v1/papers/{paper_id}/download
# Usage: ./pv_download.sh <paper_id> ./out.pdf
ID="${1:?paper id required}"
OUT="${2:-./paper.pdf}"

curl -fsS "${PV_BASE_URL}/api/v1/papers/${ID}/download" \
  -H "X-API-Token: ${API_TOKEN}" \
  -o "$OUT"

echo "saved: $OUT"
