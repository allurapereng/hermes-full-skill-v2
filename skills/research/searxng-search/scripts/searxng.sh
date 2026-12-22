#!/bin/bash
# Usage: ./searxng.sh <query> [max_results]
# Example: ./searxng.sh "python async" 10
# SearXNG has no documented "limit"/"engines" API params: fetch JSON, slice here.

set -u
QUERY="${1:-}"
MAX="${2:-5}"

if [ -z "${SEARXNG_URL:-}" ]; then
    echo "Error: SEARXNG_URL is not set" >&2
    exit 1
fi
if [ -z "$QUERY" ]; then
    echo "Usage: $0 <query> [max_results]" >&2
    exit 1
fi

BASE="${SEARXNG_URL%/}"
RESP="$(curl -sS --max-time 15 --get "$BASE/search" \
    --data-urlencode "q=$QUERY" \
    --data-urlencode "format=json")"

printf '%s' "$RESP" | python3 - "$MAX" <<'PY'
import json, sys
raw = sys.stdin.read()
try:
    data = json.loads(raw)
except Exception:
    print(raw[:300], file=sys.stderr)
    sys.exit(2)
for r in data.get("results", [])[: int(sys.argv[1])]:
    print(r.get("title", ""))
    print(r.get("url", ""))
    print((r.get("content", "") or "")[:200])
    print()
PY
