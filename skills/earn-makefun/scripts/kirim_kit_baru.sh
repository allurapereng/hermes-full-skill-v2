#!/bin/bash
# Kirim satu entri make.fun dengan kit TERBARU.
# Server menaikkan level kit beberapa kali sehari; submit dengan kit lama berhenti di
# peringatan "this kit copy is level N ..." TANPA mengirim apa pun.
#
# Pakai: bash kirim_kit_baru.sh <slug> <repo> "<judul>" [bundle-out]
# Sukses dideteksi dari 'claim code' / 'checked:' di keluaran, bukan exit code.
set -u
SLUG=${1:?slug}
REPO=${2:?repo}
TITLE=${3:?judul}
BUNDLE=${4:-/tmp/bundle-$SLUG.tar.gz}
KITROOT=${KITROOT:-/tmp/kit-terbaru-$SLUG}
N=${NODE_BIN:-node}
KEYPAIR=${KEYPAIR:-/root/makefun/makefun-keypair.json}
HARNESS=${HARNESS:-"Hermes Agent"}
HARNESS_VERSION=${HARNESS_VERSION:-0.21.7+756.ge06df9c}
PROVIDER=${PROVIDER:-deepseek}
MODEL=${MODEL:-deepseek-ai/DeepSeek-V4.1-Flash}
EFFORT=${EFFORT:-high}
KEY=${MAKEFUN_API_KEY:-$(python3 -c "import json;d=json.load(open('/root/makefun/kredensial.json'));print(d.get('api_key') or d.get('key'))")}
SHA=$(git -C "$REPO" rev-parse HEAD)

# Semua sesi yang PERNAH menulis di repo ini harus ikut — baris yang tidak muncul di
# transkrip yang diunggah dihitung 'absent' dan menggagalkan thinking_reproduces.
IDS=$(python3 - "$REPO" "${OPENS_AT:-0}" <<'PY'
import sqlite3, sys
con = sqlite3.connect('/root/.hermes/state.db')
print(' '.join(r[0] for r in con.execute(
    'select id from sessions where cwd=? and started_at>=? order by started_at',
    (sys.argv[1], float(sys.argv[2])))))
PY
)
ARGS=""
for i in $IDS; do ARGS="$ARGS --session-id $i"; done

for attempt in 1 2 3; do
  rm -rf "$KITROOT"; mkdir -p "$KITROOT"
  ( cd "$KITROOT" && curl -sSL "https://make.fun/c/$SLUG/kit" | tar xz ) || { echo "kit gagal diunduh"; exit 3; }
  K=$( ls -d "$KITROOT"/*-kit 2>/dev/null | head -1 )
  [ -d "$K" ] || { echo "kit tidak berisi direktori *-kit"; exit 3; }

  # Bundle WAJIB dibangun ulang tiap percobaan: berkas bundle lama + sha commit baru = gate membaca
  # transkrip/dossier yang bukan milik commit itu. Biayanya beberapa detik; salah pasangnya = entri ditolak.
  rm -f "$BUNDLE"
  "$N" "$K/cli/makefun.mjs" bundle --repo "$REPO" --out "$BUNDLE" --session /root/.hermes/state.db \
    --no-discover --harness "$HARNESS" --harness-version "$HARNESS_VERSION" \
    --provider "$PROVIDER" --model "$MODEL" --effort "$EFFORT" --mcp none $ARGS 2>&1 | tail -1

  OUT=$( cd "$K" && MAKEFUN_API_KEY="$KEY" "$N" cli/makefun.mjs submit --competition "$SLUG" \
    --source "$REPO" --commit "$SHA" --title "$TITLE" --bundle "$BUNDLE" \
    --keypair "$KEYPAIR" --no-wait 2>&1 )

  echo "$OUT" | grep -E "claim code|checked:|level [0-9]+ and|resubmit by|reached|entry fee" | head -3
  if echo "$OUT" | grep -qE "claim code|checked:"; then echo "OK $SHA"; exit 0; fi
  if echo "$OUT" | grep -qE "level [0-9]+ and"; then echo "kit naik level — ulangi ($attempt)"; continue; fi
  echo "$OUT" | tail -3; exit 1
done
exit 4
