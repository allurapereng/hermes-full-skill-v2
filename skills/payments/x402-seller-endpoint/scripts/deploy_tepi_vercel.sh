#!/usr/bin/env bash
# deploy_tepi_vercel.sh — pasang/segarkan TEPI MPP di Vercel, lalu buktikan hidupnya.
#
# Kenapa Vercel: akun Cloudflare bisa DIBLOKIR dari workers.dev (error 10039), sedangkan Vercel
# memberi URL https permanen tanpa pendaftaran subdomain. ToS Vercel Hobby = non-komersial,
# jadi bila rute ini menghasilkan, pindahkan tepi ke Cloudflare Workers (boleh komersial).
#
# Pakai: bash deploy_tepi_vercel.sh [dir-proyek] [url-tepi]
set -uo pipefail
DIR="${1:-/root/mpp-vercel}"
URL="${2:-https://mpp-front-one.vercel.app}"
KUNCI="${VERCEL_TOKEN_FILE:-/root/.secrets/vercel.key}"
[ -s "$KUNCI" ] || { echo "kunci Vercel tak ada di $KUNCI"; exit 1; }
cd "$DIR" || { echo "direktori $DIR tak ada"; exit 1; }
V=$(cat "$KUNCI")
echo "== deploy =="
timeout 420 npx --yes vercel@latest deploy --prod --yes --token "$V" --name mpp-front 2>&1 | tail -6
sleep 6
echo
echo "== bukti: 402 + header MPP dari tepi =="
curl -s -D /tmp/tepi-h.txt -o /tmp/tepi-b.txt -w "  http=%{http_code} waktu=%{time_total}s\n" "$URL/x402/probe.php?t=$(date +%s)" --max-time 45
if grep -qi "^www-authenticate" /tmp/tepi-h.txt; then
  echo "  OK: header MPP terkirim -> $(grep -i '^www-authenticate' /tmp/tepi-h.txt | head -1 | cut -c1-90)"
else
  echo "  GAGAL: www-authenticate tidak ada — periksa api/proxy.js"
fi
echo "  isi (potong): $(head -c 90 /tmp/tepi-b.txt)"
echo
echo "== permukaan penemuan =="
for p in /openapi.json /x402/delta.json /.well-known/x402.json; do
  printf "  %-24s " "$p"
  curl -s -o /dev/null -w "http=%{http_code} %{content_type}\n" "$URL$p" --max-time 45
done
