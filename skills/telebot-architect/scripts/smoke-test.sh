#!/usr/bin/env bash
# Cek kewarasan pasca-deploy. Pakai: TOKEN=... EXPECTED_URL=https://... ./smoke-test.sh
set -euo pipefail
: "${TOKEN:?TOKEN required}"
API="https://api.telegram.org/bot${TOKEN}"
UA="Mozilla/5.0"
me=$(curl -sS -A "$UA" "${API}/getMe")
[ "$(echo "$me" | jq -r .ok)" = "true" ] || { echo "GAGAL getMe: $me"; exit 1; }
echo "ok: @$(echo "$me" | jq -r .result.username) (id $(echo "$me" | jq -r .result.id))"
wh=$(curl -sS -A "$UA" "${API}/getWebhookInfo")
url=$(echo "$wh" | jq -r '.result.url // ""')
echo "webhook: ${url:-<tidak ada>}"
[ -z "${EXPECTED_URL:-}" ] || [ "$url" = "$EXPECTED_URL" ] || { echo "GAGAL webhook tidak cocok"; exit 1; }
[ "$(echo "$wh" | jq -r '.result.last_error_message // ""')" = "" ] || echo "peringatan: ada last_error"
echo "pending: $(echo "$wh" | jq -r '.result.pending_update_count // 0')"
echo "smoke ok"
