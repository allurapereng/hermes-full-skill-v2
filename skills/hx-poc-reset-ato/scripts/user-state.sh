#!/usr/bin/env bash
# Tampilkan emailVerified + requiredActions akun uji (bukti efek samping handler).
set -euo pipefail
B="${B:-https://127.0.0.1:8889}"
REALM="${REALM:-lab}"
U="${U:-victim}"
PASS="${ADMIN_PASS:-LabAdmin!2026}"

tok=$(curl -sk -X POST "$B/realms/master/protocol/openid-connect/token" \
  -d grant_type=password -d client_id=admin-cli -d username=admin -d "password=$PASS" \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')

curl -sk -H "Authorization: Bearer $tok" "$B/admin/realms/$REALM/users?username=$U&exact=true" \
  | python3 -c 'import json,sys; u=json.load(sys.stdin)[0]; print("emailVerified:",u["emailVerified"],"requiredActions:",u.get("requiredActions"),"enabled:",u["enabled"])'
