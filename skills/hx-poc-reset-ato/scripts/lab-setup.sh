#!/usr/bin/env bash
# Siapkan realm lab + korban + client uji di Keycloak lokal (https 127.0.0.1:8889).
set -euo pipefail
B="${B:-https://127.0.0.1:8889}"
REALM="${REALM:-lab}"
PASS="${ADMIN_PASS:-LabAdmin!2026}"

tok=$(curl -sk -X POST "$B/realms/master/protocol/openid-connect/token" \
  -d grant_type=password -d client_id=admin-cli -d username=admin -d "password=$PASS" \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')
api() { curl -sk -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $tok" -H 'Content-Type: application/json' "$@"; }

curl -sk -X POST "$B/admin/realms" -H "Authorization: Bearer $tok" -H 'Content-Type: application/json' \
  -d "{\"realm\":\"$REALM\",\"enabled\":true,\"sslRequired\":\"none\",\"verifyEmail\":true,
       \"resetPasswordAllowed\":true,\"loginWithEmailAllowed\":true,\"duplicateEmailsAllowed\":false,
       \"smtpServer\":{\"host\":\"127.0.0.1\",\"port\":\"2525\",\"from\":\"sso@lab.local\",
       \"ssl\":\"false\",\"starttls\":\"false\",\"auth\":\"false\"}}" >/dev/null

# client uji login (direct grant) + client alur (account-console sudah ada)
echo "client: $(api -X POST "$B/admin/realms/$REALM/clients" -d '{"clientId":"lab-cli","publicClient":true,"directAccessGrantsEnabled":true,"standardFlowEnabled":true,"protocol":"openid-connect"}')"

# korban: password lama diketahui, email belum terverifikasi
curl -sk -X POST "$B/admin/realms/$REALM/users" -H "Authorization: Bearer $tok" -H 'Content-Type: application/json' \
  -d '{"username":"victim","email":"victim@lab.local","emailVerified":false,"enabled":true,
       "firstName":"Vic","lastName":"Tim",
       "credentials":[{"type":"password","value":"OldPass!123","temporary":false}]}' >/dev/null
echo "realm $REALM siap: victim@lab.local / OldPass!123"
