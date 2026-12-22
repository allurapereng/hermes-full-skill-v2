#!/bin/bash
# vnc_jaga.sh — penjaga: jalankan vnc_stack.sh tiap 60 dtk (tanpa PM2; dipanggil dari background terminal).
# Hentikan dengan men-kill PID loop ini (jangan pkill -f: pola mematikan shell pemanggilnya sendiri).
DIR="$(cd "$(dirname "$0")" && pwd)"
while true; do
  bash "$DIR/vnc_stack.sh"
  sleep 60
done
