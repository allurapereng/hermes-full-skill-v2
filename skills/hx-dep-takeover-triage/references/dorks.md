# Dork & perintah triage dependensi (≤25 baris)

- `python3 skor_dep.py $(cat daftar.txt) | jq -c 'select(.banding=="TINGGI")'`
- `jq -r '.results[]|"\(.skor) \(.paket)"' hasil.jsonl | sort -rn | head -5`
- `curl -s https://registry.npmjs.org/PKG | jq -c '{m:[.maintainers[].name],t:.time.modified}'`
- `curl -s https://registry.npmjs.org/PKG | jq -c ".versions[.\\"dist-tags\\".latest].scripts"`
- `curl -s https://registry.npmjs.org/PKG | jq -c ".versions[.\\"dist-tags\\".latest].dist.attestations"`
- `curl -s https://api.npmjs.org/downloads/point/last-week/PKG | jq .downloads`
- `curl -s "https://api.github.com/repos/OWNER/REPO" | jq -c '{archived,stargazers_count,pushed_at}'`
- `curl -s -o /dev/null -w "%{http_code}\n" "https://api.github.com/repos/OWNER/REPO/contents/SECURITY.md"`
- `grep -rl '"postinstall"' node_modules/*/package.json | head`
- `npm ls --all --json 2>/dev/null | jq -r 'paths(scalars)|join(">")' | grep -c .` (hitung dependensi)
- Pola nama paket tiruan: `-` ganda, `1` vs `l`, `npm-<paket>`, `<paket>-js`, `@scope/<paket>-core`
- Paket arsip tapi populer: cek `time.modified` dan `archived:true` bersamaan.
- Rilis tanpa commit pasangan: bandingkan `time[versi]` dengan `pushed_at` repo.
- Provenance kosong pada paket >1 juta unduhan/minggu = catat, bukan vonis.
- Repo tanpa SECURITY.md + maintainer tunggal = prioritas baca manual.
