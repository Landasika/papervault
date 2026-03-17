#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/pv_common.sh"

# API: POST /api/v1/papers/upload?title=...
# Usage: ./pv_upload.sh /path/to/paper.pdf "Optional title"
FILE="${1:?pdf path required}"
TITLE="${2:-}"

[[ -f "$FILE" ]] || { err "file not found: $FILE"; exit 1; }

ENC_TITLE=$(python3 - <<'PY' "$TITLE"
import sys, urllib.parse
print(urllib.parse.quote(sys.argv[1], safe=''))
PY
)

curl -fsS -X POST "${PV_BASE_URL}/api/v1/papers/upload?title=${ENC_TITLE}" \
  -H "X-API-Token: ${API_TOKEN}" \
  -F "file=@${FILE};type=application/pdf"

echo
