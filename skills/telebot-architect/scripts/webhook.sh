#!/usr/bin/env bash
# set|get|delete webhook. Pakai: TOKEN=... URL=https://... SECRET=... ./webhook.sh set
set -euo pipefail
: "${TOKEN:?TOKEN required}"
API="https://api.telegram.org/bot${TOKEN}"
case "${1:?set|get|delete}" in
  set)
    : "${URL:?URL required}"; : "${SECRET:?SECRET required}"
    curl -sS "${API}/setWebhook" -d "url=${URL}" -d "secret_token=${SECRET}" \
      -d "max_connections=40" -d 'allowed_updates=["message","callback_query"]' | jq
    ;;
  get)    curl -sS "${API}/getWebhookInfo" | jq ;;
  delete) curl -sS "${API}/deleteWebhook" -d 'drop_pending_updates=true' | jq ;;
esac
