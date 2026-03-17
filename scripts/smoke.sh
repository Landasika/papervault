#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://127.0.0.1:8000}"
TOKEN="${API_TOKEN:-dev-token}"

echo "[1/6] health"
curl -fsS "$BASE_URL/api/v1/health" | jq .

echo "[2/6] auth guard"
code=$(curl -s -o /tmp/pv_no_token.out -w '%{http_code}' "$BASE_URL/api/v1/stats")
[[ "$code" == "401" ]] || { echo "expected 401, got $code"; cat /tmp/pv_no_token.out; exit 1; }

echo "[3/6] create tag"
curl -fsS -X POST "$BASE_URL/api/v1/tags" -H "X-API-Token: $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"smoke-tag","slug":"smoke-tag"}' >/tmp/pv_tag.json || true

echo "[4/6] list tags"
curl -fsS "$BASE_URL/api/v1/tags" -H "X-API-Token: $TOKEN" | jq 'length'

echo "[5/6] stats"
curl -fsS "$BASE_URL/api/v1/stats" -H "X-API-Token: $TOKEN" | jq .

echo "[6/6] list papers paged"
curl -fsS "$BASE_URL/api/v1/papers?page=1&page_size=5" -H "X-API-Token: $TOKEN" | jq '{page,total,total_pages}'

echo "Smoke OK"
