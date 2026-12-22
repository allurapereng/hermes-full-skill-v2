#!/bin/sh
# Saring bounty make.fun yang BENAR-BENAR gratis, langsung dari server.
#
# Pakai:  sh cek_fee_gratis.sh <feed.json> <dir-kit-yang-ada-salah-satu-kit> [maks]
#   feed.json  : hasil `curl -sSL https://make.fun/feed.json`
#   dir-kit    : salah satu kit yang sudah terunduh (mis. /root/makefun/kit-mem),
#                dipakai untuk memanggil cli/makefun.mjs fee show
#   maks       : jumlah bounty yang diperiksa (default 0 = semua)
#
# Kenapa tidak percaya field: feed.json sering hanya memuat content_text (prosa),
# dan `entryFeeUsd` di sana kosong. Satu-satunya sumber pasti adalah `fee show`.
# Keluaran: baris "GRATIS <reward> <slug>" urut hadiah terbesar, siap dipakai
# memilih entri yang tidak butuh saldo.
set -u
FEED=${1:?feed.json}
KITDIR=${2:?dir kit}
MAKS=${3:-0}
NODE=${NODE:-/root/.hermes/tools/node-26.7.0-linux-x64/bin/node}
CLI=$(ls -d "$KITDIR"/*-kit 2>/dev/null | head -1)/cli/makefun.mjs
[ -f "$CLI" ] || { echo "cli tidak ada: $CLI" >&2; exit 2; }
KEY=$(python3 -c "import json;d=json.load(open('/root/makefun/kredensial.json'));print(d.get('api_key') or d.get('key'))")

python3 - "$FEED" <<'PY' > /tmp/_slugs_fee.txt
import json,re,sys
items=json.load(open(sys.argv[1])).get('items',[])
for it in items:
    t=it.get('content_text') or ''
    m=re.search(r'Reward \$([0-9.,]+) in', t)
    if not m: continue
    slug=(it.get('url') or '').rstrip('/').split('/')[-1]
    if slug: print(f"{float(m.group(1).replace(',',''))}\t{slug}")
PY

n=0
while read -r REW S; do
  n=$((n+1))
  if [ "$MAKS" -gt 0 ] && [ "$n" -gt "$MAKS" ]; then break; fi
  R=$(MAKEFUN_API_KEY="$KEY" timeout 20 "$NODE" "$CLI" fee show "$S" 2>&1 | grep -oiE 'no entry fee|Entry fee of [^:]+: \$[0-9.]+' | head -1)
  case "$R" in
    *"no entry fee"*) echo "GRATIS	$REW	$S" ;;
    *)                echo "BAYAR	$REW	$S	${R:-tidak terbaca}" >&2 ;;
  esac
done < /tmp/_slugs_fee.txt | sort -rn -k2
