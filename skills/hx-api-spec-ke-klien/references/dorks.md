# Memilih spec kecil dari apis.guru

1. Ambil katalog: `curl -sS -m 60 -o list.json https://api.apis.guru/v2/list.json`
2. Saring kandidat OpenAPI 3 + operasi ber-`requestBody`:
```bash
python3 - <<'PY'
import json
d=json.load(open('list.json'))
for n,v in d.items():
    for ver,i in (v.get('versions') or {}).items():
        if (i.get('openapiVer') or '').startswith('3') and i.get('swaggerUrl'):
            print(i['swaggerUrl'])
PY
```
3. Unduh 100–150 URL acak, buang yang >60 KB: `curl -sS -m 25 -o f.json <url>; stat -c%s f.json`
4. Pertahankan yang punya `required` nyata (bukan hanya di `description`) dan `enum` — bukti jadi tajam.
5. Prioritas: 1–4 operasi, tanpa `security` wajib, `servers` jelas, JSON (bukan YAML).
6. Hindari: spec hasil konversi Discovery (Google) untuk bukti `required`; spec >100 KB; spec ber-`oneOf` dalam.
7. Catat `x-origin[0].url`, simpan **maks 5** spec di `references/`, tulis SHA256 di `provenance.md`.
8. Uji cepat sebelum dipakai: `python3 spec_client.py parse --spec kandidat.json` harus `SPEC SAH`.
