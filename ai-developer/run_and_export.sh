#!/usr/bin/env bash
set -euo pipefail

API_URL="${API_URL:-http://127.0.0.1:8000}"
GOAL="${1:-Asegura que exista README.md en el workspace y resume el resultado.}"
WORKSPACE_ROOT="${2:-/home/sulheru/fada/ai-developer/runs/api_workspace_validation}"

RESPONSE="$(
  curl -s -X POST "$API_URL/runs" \
    -H "Content-Type: application/json" \
    -d "{
      \"goal\": \"${GOAL//\"/\\\"}\",
      \"workspace_root\": \"${WORKSPACE_ROOT//\"/\\\"}\"
    }"
)"

SESSION_ID="$(printf '%s' "$RESPONSE" | python3 -c 'import sys, json; print(json.load(sys.stdin)["session_id"])')"
RUN_ID="$(printf '%s' "$RESPONSE" | python3 -c 'import sys, json; print(json.load(sys.stdin)["run_id"])')"
STATUS="$(printf '%s' "$RESPONSE" | python3 -c 'import sys, json; print(json.load(sys.stdin)["status"])')"
SUMMARY="$(printf '%s' "$RESPONSE" | python3 -c 'import sys, json; print(json.load(sys.stdin)["summary"])')"

echo "# Response:"
echo "$RESPONSE" >&2
echo >&2
echo "# Exporting variables..." >&2
echo "export SESSION_ID='$SESSION_ID'"
echo "export RUN_ID='$RUN_ID'"
echo "export RUN_STATUS='$STATUS'"
echo "export RUN_SUMMARY='${SUMMARY//\'/\'\"\'\"\'}'"
