#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/pv_common.sh"

# API: POST /api/v1/papers/upload/batch
# Usage: ./pv_batch_upload.sh a.pdf b.pdf c.pdf
[[ "$#" -gt 0 ]] || { err "usage: $0 file1.pdf [file2.pdf ...]"; exit 1; }

ARGS=()
for f in "$@"; do
  [[ -f "$f" ]] || { err "file not found: $f"; exit 1; }
  ARGS+=( -F "files=@${f};type=application/pdf" )
done

curl -fsS -X POST "${PV_BASE_URL}/api/v1/papers/upload/batch" \
  -H "X-API-Token: ${API_TOKEN}" \
  "${ARGS[@]}"

echo
