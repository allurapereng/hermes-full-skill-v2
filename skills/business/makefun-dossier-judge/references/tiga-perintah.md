## Tiga perintah

```bash
# 1. Gate kelas dossier (berkas, byte, jumlah screenshot)
curl -s --noproxy '*' "https://make.fun/api/competitions/<slug>" | jq -r '.resolution.criteria[]|select(startswith("Gate:"))'

# 2. Ukur screenshot sendiri dengan metrik juara (palet/top10/tepi/kontras)
python3 - <<'PY'
import sys,json; sys.path.insert(0,'/root/makefun/riset-juara-2bln'); import bedah_ukur as B
for p in sys.argv[1:]: print(p, json.dumps(B.ukur(p)))
PY screenshots/*.png

# 3. Bandingkan dengan median juara kelas itu
python3 - <<'PY'
import json,statistics as st
bed=[json.loads(l) for l in open('/root/makefun/riset-juara-2bln/data/bedah-ukur.jsonl')]
for k in ('game','situs','gambar-lain'):
    g=[b for b in bed if b['kelas']==k]
    print(k, {c: round(st.median([b[c] for b in g]),2) for c in ('palet_nyata_24px','top10_pct','tepi_pct','kontras_std')})
PY
```

