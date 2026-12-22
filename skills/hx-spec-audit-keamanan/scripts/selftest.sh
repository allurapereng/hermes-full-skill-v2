#!/usr/bin/env bash
# selftest.sh — bukti deterministik: kontrol negatif bersih, kontrol positif rusak, 3 spec nyata.
set -u
cd "$(dirname "$0")"
S=${SPEC_DIR:-/root/.hermes/staging/skillforge/evidence/K-apisguru/specs}
T=$(mktemp -d)
rc=0

echo "== KONTROL NEGATIF (spec bersih, harus 0 temuan)"
python3 spec_audit.py --spec ../references/bersih.json > "$T/bersih.out"; b=$?
tail -1 "$T/bersih.out"; [ "$b" -eq 0 ] || { echo "GAGAL: spec bersih tidak 0"; rc=1; }

echo "== KONTROL POSITIF (spec bersih dirusak, harus >=3 temuan)"
python3 - "$T/rusak.json" <<'PY'
import json, sys
d = json.load(open("../references/bersih.json"))
d.pop("security")
d["servers"][0]["url"] = "http://api.widget.example"
d["paths"]["/widgets"]["get"]["parameters"].append(
    {"name": "api_key", "in": "query", "schema": {"type": "string"}})
for op in d["paths"]["/widgets"].values():
    op["responses"].pop("429", None)
d["info"]["description"] += " Dibangun dengan nginx/1.24.0."
json.dump(d, open(sys.argv[1], "w"), indent=1)
PY
python3 spec_audit.py --spec "$T/rusak.json" > "$T/rusak.out"; p=$?
tail -1 "$T/rusak.out"; n=$(sed -n '2s/.*temuan: \([0-9]*\).*/\1/p' "$T/rusak.out")
[ "$p" -eq 1 ] && [ "${n:-0}" -ge 3 ] || { echo "GAGAL: mutasi tidak tertangkap"; rc=1; }

echo "== SPEC NYATA (harus rc=1, tiap kelas aturan muncul)"
for f in abstractapi-geolocation.json authentiq.json airflow.json; do
  python3 spec_audit.py --spec "$S/$f" --maks 1 > "$T/$f.out"; c=$?
  printf '%-28s rc=%s  %s\n' "$f" "$c" "$(sed -n '2p' "$T/$f.out")"
  [ "$c" -eq 1 ] || rc=1
done
cat "$T"/*.out | grep -oE 'SEC-OPS|SEC-QUERY|SEC-PUBLIK|VER-BOCOR|RATE-NO429|RATE-HDR' | sort -u | tr '\n' ' '; echo
[ "$rc" -eq 0 ] && echo "HASIL: LULUS" || echo "HASIL: GAGAL"
rm -rf "$T"; exit "$rc"
