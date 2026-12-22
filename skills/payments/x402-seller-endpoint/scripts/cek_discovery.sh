#!/usr/bin/env bash
# cek_discovery.sh — jalankan VALIDATOR RESMI penemuan (MPP/x402) atas satu origin.
# Pakai:  bash cek_discovery.sh https://<origin-tepi>
# Lulus bila: tidak ada [error], dan AUTH_MODE_MISSING tidak muncul lagi.
set -uo pipefail
T="${1:?pakai: cek_discovery.sh <origin>  (mis. https://mpp-front-one.vercel.app)}"
command -v npx >/dev/null 2>&1 || { echo "butuh npx/node"; exit 1; }
echo "=== discover: $T ==="
npx -y @agentcash/discovery@latest discover "$T" 2>&1 | tee /tmp/discovery-discover.txt
echo
echo "=== ringkasan temuan (urut jumlah) ==="
grep -oE "\[(error|warn|info)\] [A-Z0-9_]+" /tmp/discovery-discover.txt | sort | uniq -c | sort -rn || echo "(bersih)"
echo
echo "=== check ==="
npx -y @agentcash/discovery@latest check "$T" 2>&1 | tail -25
