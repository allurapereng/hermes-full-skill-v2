#!/bin/bash
# Tunggu tailnet login, lalu selidiki mesin tujuan. Cetak hasil ke stdout (tanpa kirim apa pun).
# Pakai: bash jaga_tailnet.sh <ip-tujuan> [port1,port2,...]
IP_TUJUAN="${1:?ip tujuan wajib}"
PORTS="${2:-22,80,443,3389,8080,8000,11434,5000}"
for i in $(seq 1 180); do
  st=$(tailscale status --json 2>/dev/null | /usr/bin/python3 -c "import sys,json;print(json.load(sys.stdin).get('BackendState'))" 2>/dev/null)
  [ "$st" = "Running" ] && break
  sleep 20
done
if [ "$st" != "Running" ]; then echo "TAILSCALE: belum login setelah 60 menit."; exit 1; fi
echo "TAILSCALE: VPS tersambung ($(tailscale ip -4 2>/dev/null | head -1))"
tailscale status 2>/dev/null | grep "$IP_TUJUAN" | head -1
ping -c 3 -W 3 "$IP_TUJUAN" 2>&1 | tail -2 | head -1
terbuka=""
for p in ${PORTS//,/ }; do
  timeout 3 bash -c "echo > /dev/tcp/$IP_TUJUAN/$p" 2>/dev/null && terbuka="$terbuka $p"
done
echo "port terbuka:${terbuka:- tidak ada}"
if echo "$terbuka" | grep -q ' 22'; then
  timeout 12 ssh -o BatchMode=yes -o StrictHostKeyChecking=no -o ConnectTimeout=8 root@"$IP_TUJUAN" 'uname -a; whoami' 2>&1 | head -2
fi
