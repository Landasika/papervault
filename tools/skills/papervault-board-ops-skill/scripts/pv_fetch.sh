#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/pv_common.sh"

# API: POST /api/v1/papers/fetch
# Usage: ./pv_fetch.sh "https://example.com/paper.pdf" "Optional title"
URL="${1:?url required}"
TITLE="${2:-}"

BODY=$(python3 - <<'PY' "$URL" "$TITLE"
import sys, json
url, title = sys.argv[1], sys.argv[2]
p = {"url": url}
if title:
    p["title"] = title
print(json.dumps(p, ensure_ascii=False))
PY
)

curl -fsS -X POST "${PV_BASE_URL}/api/v1/papers/fetch" \
  -H "X-API-Token: ${API_TOKEN}" \
  -H 'Content-Type: application/json' \
  -d "$BODY"

echo
