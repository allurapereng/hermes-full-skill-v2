#!/usr/bin/env bash
# selftest.sh — bukti ujung-ke-ujung: parse, susun, validasi lulus, validasi gagal, kirim.
set -u
L="${LAB:-/root/.hermes/labs/api-spec-klien}"
SPEC="${1:-$L/spec-hubspot.json}"
BASE="http://127.0.0.1:${PORT:-8893}"
SK="$L/spec_client.py"
OP='post-/communication-preferences/v3/subscribe_subscribe'

python3 "$L/server_lab.py" >"$L/server.log" 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT
sleep 1

python3 "$SK" parse --spec "$SPEC" || { echo "HASIL: GAGAL (parse)"; exit 1; }
python3 "$SK" build --spec "$SPEC" --op "$OP" --out "$L/req.json" || { echo "HASIL: GAGAL (build)"; exit 1; }

if python3 "$SK" validate --spec "$SPEC" --req "$L/req.json"; then
  SAH=1
else
  SAH=0
fi

python3 - "$L" <<'PY'
import json, sys
r = json.load(open(sys.argv[1] + "/req.json"))
r["body"].pop("subscriptionId", None)
r["body"]["legalBasis"] = "GDPR_SAJA"
json.dump(r, open(sys.argv[1] + "/req-salah.json", "w"), indent=1)
PY

if python3 "$SK" validate --spec "$SPEC" --req "$L/req-salah.json"; then
  SALAH=0
else
  SALAH=1
fi

python3 "$SK" send --spec "$SPEC" --req "$L/req.json" --base "$BASE"
KIRIM=$?

echo "---"
echo "parse=ok sah=$SAH salah_gagal=$SALAH kirim_rc=$KIRIM"
[ "$SAH" = 1 ] && [ "$SALAH" = 1 ] && [ "$KIRIM" = 0 ] && echo "HASIL: LULUS" || echo "HASIL: GAGAL"
