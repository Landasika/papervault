#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/pv_common.sh"

# API: GET /api/v1/papers
# Usage: ./pv_search.sh "query" "tag" "read_status" 1 10
Q="${1:-}"
TAG="${2:-}"
STATUS="${3:-}"
PAGE="${4:-1}"
SIZE="${5:-10}"

curl -fsS -G "${PV_BASE_URL}/api/v1/papers" \
  -H "X-API-Token: ${API_TOKEN}" \
  --data-urlencode "q=${Q}" \
  --data-urlencode "tag=${TAG}" \
  --data-urlencode "read_status=${STATUS}" \
  --data-urlencode "page=${PAGE}" \
  --data-urlencode "page_size=${SIZE}"

echo
