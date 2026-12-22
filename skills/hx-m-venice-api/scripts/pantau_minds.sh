#!/usr/bin/env bash
# Pemantau Mind Market: cek tiap jam, berhenti diam kalau kosong, lapor ke Telegram kalau berisi.
# Jalankan: pm2 start pantau_minds.sh --name pantau-minds --interpreter bash
# Saklar berhenti: /root/venice-minds/STOP
set -u
DIR=/root/venice-minds
TANDA="No Minds yet"
mkdir -p "$DIR"

kirim_tele() {
  local isi="$1" token chat
  chat=${TELE_CHAT:-1413126031}
  token=$(grep -m1 '^TELEGRAM_BOT_TOKEN' /root/.hermes/.env | sed 's/^[^ ]*[ ="]*//; s/"$//')
  [ -n "$token" ] && curl -s -o /dev/null -m 20 \
    -d "chat_id=$chat" --data-urlencode "text=$isi" \
    "https://api.telegram.org/bot$token/sendMessage"
}

while :; do
  [ -f "$DIR/STOP" ] && { echo "[$(date -u +%FT%TZ)] STOP"; break; }
  OUT=$(hermes -z "Buka https://venice.ai/minds pakai browser_exec, tunggu 5 detik, lalu jawab TEPAT satu baris: 'KOSONG' bila tidak ada kartu Mind, atau 'ADA <jumlah>' bila ada kartu. Jangan lain." --yolo 2>/dev/null | tail -3 | tr -d '\r')
  STAMP=$(date -u +%FT%TZ)
  printf '%s %s\n' "$STAMP" "${OUT//$'\n'/ }" >> "$DIR/pantau.log"
  case "$OUT" in
    *KOSONG*|*"$TANDA"*) : ;;
    *ADA*) kirim_tele "Venice Mind Market berisi: $OUT — panen pakai skill venice-minds." ;;
  esac
  sleep 3600
done
