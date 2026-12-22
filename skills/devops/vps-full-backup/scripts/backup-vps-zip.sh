#!/usr/bin/env bash
# backup-vps-zip.sh — satu VPS (atau sebagian) -> satu zip + manifest yang bisa dibangun ulang.
#
# Pakai:
#   OUT=/root/nama-yang-diminta.zip bash backup-vps-zip.sh
#   OUT=/root/x.zip EXTRA_EXCLUDE="root/lab/data/* root/big/*" bash backup-vps-zip.sh
#
# Default MASUK : seluruh /root (kecuali SKIP) + /etc + cron + manifest (4 file).
# Default BUANG : runtime/cache yang bisa dipasang ulang (lihat EX[]) — semuanya dicatat di manifest.
set -uo pipefail

OUT="${OUT:?pakai: OUT=/path/nama.zip bash backup-vps-zip.sh}"
EXTRA_EXCLUDE="${EXTRA_EXCLUDE:-}"
SKIP="root/.cache root/.npm"          # cache murni: tidak pernah diarsipkan

command -v zip >/dev/null || apt-get install -y zip unzip   # exit 127 kalau zip belum ada

# --- 1. daftar MASUK (globbing, tahan spasi di nama file)
INC=()
for p in /root/* /root/.[!.]*; do
  [ -e "$p" ] || continue
  rel="${p#/}"
  for s in $SKIP; do [ "$rel" = "$s" ] && continue 2; done
  INC+=("$rel")
done
INC+=(etc var/spool/cron)

# --- 2. daftar BUANG (runtime/cache). zip -x pattern: '*' juga mencakup '/'
EX=(
  '*/.venv/*' '*/venv/*' '*/__pycache__/*' '*.pyc' '*/logs/*' '*/node_modules/*'
  'root/.hermes/tools/*-linux-x64/*' 'root/.hermes/tools/chromium-*/*' 'root/.hermes/tools/ripgrep-*/*'
  'root/.hermes/installs/*' 'root/.hermes/cache/*' 'root/.hermes/hermes-agent/*'
  'root/.hermes/logs/*' 'root/.hermes/sessions/*' 'root/.hermes/audio_cache/*'
  'root/.hermes/image_cache/*' 'root/.hermes/sandboxes/*' 'root/.hermes/runtime/*'
  'root/.hermes/pending/*' 'root/.hermes/telemetry/*' 'root/.hermes/.curator_backups/*'
  'root/.hermes/*.lock' 'root/.hermes/*.sock' 'root/.hermes/*.pid'
  'root/.hermes/*.db-shm' 'root/.hermes/*.db-wal'
  'root/.npm/_cacache/*' 'root/.local/share/uv/*'
)
[ -n "$EXTRA_EXCLUDE" ] && EX+=($EXTRA_EXCLUDE)

# --- 3. manifest (ikut masuk ke dalam arsip)
M=$(mktemp -d); trap 'rm -rf "$M"' EXIT
{ echo "BACKUP VPS — $(basename "$OUT")"
  echo "dibuat : $(date -u '+%Y-%m-%d %H:%M UTC') (WITA $(TZ=Asia/Makassar date '+%H:%M'))"
  echo "host   : $(hostname)  ip $(hostname -I 2>/dev/null | awk '{print $1}')"
  echo "sistem : $( . /etc/os-release 2>/dev/null; echo "$PRETTY_NAME" )  kernel $(uname -r)"
  echo "disk   : $(df -h / | tail -1 | awk '{print $2" total, "$4" sisa"}')"
  echo; echo "MASUK:"; printf '  %s\n' "${INC[@]}"
  echo; echo "BUANG (bisa dipasang ulang):"; printf '  %s\n' "${EX[@]}"
  echo; echo "CARA PASANG ULANG:"
  echo "  venv python  : cd <proyek> && python3.10 -m venv .venv && ./.venv/bin/pip install -r requirements-lock.txt"
  echo "  cache browser: python3 -m camoufox fetch  (atau: playwright install)"
  echo "  binari agen  : dipasang otomatis saat Hermes start"
  echo "  logs/sessions: dibuat sendiri"
  echo; echo "CATATAN: symlink disimpan SEBAGAI symlink (isi file tujuan tidak ikut)."
} > "$M/MANIFEST-$(basename "${OUT%.zip}").txt"
dpkg --get-selections 2>/dev/null | grep -v deinstall > "$M/dpkg-selections.txt" || true
V=$(find /root -maxdepth 4 -type f -path '*/.venv/bin/pip' 2>/dev/null | head -1)
[ -n "$V" ] && "$V" freeze > "$M/requirements-lock.txt" 2>/dev/null
{ ss -tlnp 2>/dev/null; echo; echo "# crontab"; crontab -l 2>/dev/null
  echo; echo "# pm2"; pm2 jlist 2>/dev/null | tr ',' '\n' | grep -E '"name"|"status"|"pm_cwd"' | head -60
} > "$M/layanan-dan-cron.txt" 2>/dev/null

echo "=== folder terberat di /root (pastikan tidak ada kejutan sebelum zip) ==="
du -sh -x /root/* /root/.[!.]* 2>/dev/null | sort -h | tail -8

# --- 4. build  (rm -f: zip MENAMBAH kalau file sudah ada; -y: symlink tidak diikuti)
cd / || exit 1
rm -f "$OUT"
echo "=== menyusun $OUT"
zip -r -6 -q -y "$OUT" "${INC[@]}" -x "${EX[@]}" \
  || echo "catatan: zip ada peringatan (file berubah saat dibaca) — lanjut, buktikan lewat unzip -t"
zip -j -q -y "$OUT" "$M"/*.txt || true
chmod 600 "$OUT"

# --- 5. verifikasi — WAJIB sebelum lapor
unzip -t "$OUT" | tail -2
printf 'file   : %s\nukuran : %s\nentri  : %s\nsha256 : %s\n' \
  "$OUT" "$(du -h "$OUT" | cut -f1)" \
  "$(unzip -l "$OUT" | tail -1 | awk '{print $2}')" "$(sha256sum "$OUT" | cut -d' ' -f1)"
echo "kalau >50MB (batas Telegram): scp root@$(hostname -I | awk '{print $1}'):$OUT ."
