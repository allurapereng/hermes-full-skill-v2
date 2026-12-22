---
name: hx-api-spec-ke-klien
description: 'Use when ubah spec OpenAPI jadi klien/SDK tervalidasi.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: security
tags: ["openapi", "jsonschema", "klien", "spec", "validasi", "apis-guru"]
triggers: ["openapi.json jadi klien", "validasi request dengan skema", "openapi-spec-validator", "apis.guru spec"]
dependencies: ["python3", "jsonschema", "openapi-spec-validator", "curl"]
metadata:
  hermes:
    category: security
    tags: [openapi, jsonschema, klien, spec, validasi, apis-guru]
    related_skills: [hx-spec-audit-keamanan, hx-spec-hidup-panen]
    passive_only: true
    gates: [G19, G20, G21, G22, G23, G24]
---

# OpenAPI spec → klien request tervalidasi skema

Spec OpenAPI adalah kontrak mesin: `required`, `enum`, `type`, `format` di dalamnya bisa dipakai untuk
membangun request yang **sah menurut skema**, lalu menolak request yang melanggar sebelum menyentuh
jaringan. Skill ini menurunkan klien/koleksi request dari spec dan membuktikannya di lab lokal.

Sifat: **PASSIVE_ONLY=true** — tidak memindai target, tidak butuh kunci API, tidak memanggil host asli.
Satu-satunya lalu lintas adalah satu request ke stub `127.0.0.1`. Tahun acuan: 2026.

Gerbang v5 yang dipatuhi:

| Gate | Isi | Di mana |
|---|---|---|
| G19 | Sumber spec dipatok: URL apis.guru + SHA256 + lisensi, maks 5 spec | `provenance.md`, `references/spec-*.json` |
| G20 | Versi tool & spec dipatok (OpenAPI 3.0.x, jsonschema 4.26, openapi-spec-validator 0.7.1) | `## Prasyarat` |
| G21 | Target lab tetap `127.0.0.1:8893`, tanpa keluar jaringan | `references/lab-api-spec-klien.md` |
| G22 | Kriteria bukti: spec terparse, request sah LULUS, request salah GAGAL | `## Kriteria bukti` |
| G23 | Tanpa kunci hardcoded; placeholder dari env | `## Prasyarat` |
| G24 | Pasif: nol scan, nol tulis, satu kirim ke lab | `## Prosedur` langkah 5 |

## When to use

- Ada file `openapi.json` / `openapi.yaml` dan butuh klien, koleksi request, atau contoh payload yang pasti valid.
- Perlu membuktikan pemahaman kontrak API tanpa kunci: cek field wajib, enum, dan bentuk body.
- Menyiapkan basis uji (fuzzing/normalisasi) dari spec resmi sebelum menyentuh host asli.

Bukan untuk: menebak endpoint tanpa spec, memindai parameter tersembunyi, atau menguji auth nyata.

## Prasyarat

- Python 3.11+ dan `pip` (diuji 3.14.9).
- Versi dipatok: `python3 -m pip install "jsonschema==4.26.0" "openapi-spec-validator==0.7.1"` (cek: `python3 -c "import jsonschema, openapi_spec_validator"`).
- `curl`, `sha256sum`, port `8893` bebas (`ss -ltn | grep 8893`).
- Spec OpenAPI **3.0.x/3.1.x** lokal; ambil dari `https://api.apis.guru/v2/list.json` (lihat `references/dorks.md`).
- Kunci API **tidak** diisi di badan skrip; bila perlu, `export HX_API_KEY=...` lalu sisipkan manual ke `headers`.
- Rate limit: nol panggilan ke host asli saat uji; bila `send` diarahkan ke host asli, 1 request per operasi, `timeout 10`.

## Prosedur

Lima langkah, satu arah: **parse → pilih operasi → susun request → validasi → kirim**.

0. Siapkan lab (sekali):
```bash
mkdir -p ~/.hermes/labs/api-spec-klien && cd ~/.hermes/labs/api-spec-klien
cp <skill>/scripts/*.py <skill>/scripts/selftest.sh .
```

1. Parse + validasi dokumen. Gagal di sini berarti spec cacat, bukan request cacat:
```bash
python3 spec_client.py parse --spec spec-hubspot.json
```
Keluaran sah: `SPEC SAH: OpenAPI 3.0.1 · 4 operasi` diikuti tabel `METHOD PATH operationId wajib=…`.

2. Pilih **satu** operasi dari tabel — utamakan yang punya `required` dan `enum` agar bukti tajam. Pakai
   `operationId` (stabil) atau pasangan method+path:
```bash
python3 spec_client.py build --spec spec-hubspot.json --op 'post-/communication-preferences/v3/subscribe_subscribe' --out req.json
```
`build` mengisi path param dari `example`/`default`/heuristik nama (`email` → alamat contoh), body hanya
dari field `required`, dan enum diambil nilai pertamanya.

3. Periksa request tersusun; ganti nilai contoh yang tidak realistis (email, ID) dengan data uji:
```bash
cat req.json && python3 - <<'PY'
import json; r=json.load(open('req.json')); r['body']['emailAddress']='uji@example.com'
json.dump(r,open('req.json','w'),indent=1)
PY
```

4. Validasi terhadap JSON Schema operasi — **wajib lulus sebelum kirim**:
```bash
python3 spec_client.py validate --spec spec-hubspot.json --req req.json
```
Keluaran sah: `VALIDASI LULUS: request sesuai JSON Schema operasi`.

5. Kirim hanya ke lab (bukan host asli), lalu cek kode status:
```bash
python3 spec_client.py send --spec spec-hubspot.json --req req.json --base http://127.0.0.1:8893
```
Keluaran sah: `KIRIM: POST … -> HTTP 200`. `send` menolak mengirim bila validasi gagal (kode keluar 1).

Kontrol negatif (wajib, sekali per spec): buang satu field `required` dan rusak satu `enum`, lalu validasi —
harus `VALIDASI GAGAL` dengan dua pelanggaran.

Jalankan seluruh rantai sekaligus:
```bash
bash selftest.sh          # cetak "HASIL: LULUS"
```

## Kriteria bukti

- `parse` mencetak `SPEC SAH` + jumlah operasi > 0 (spec benar-benar terparse, bukan ditebak).
- Request dari `build` **LULUS** `validate` dan `send` mengembalikan HTTP 200 dari lab.
- Request yang dimanipulasi (field wajib dibuang + enum salah) **GAGAL** `validate` dengan ≥1 pelanggaran
  `required` dan ≥1 pelanggaran `enum` — dua jenis, bukan satu.
- `send` atas request tidak sah berhenti dengan kode keluar 1 dan tidak menghasilkan HTTP 200.
- Spec cacat (dipotong) ditolak `parse` dengan kode 2, bukan crash.

## Jebakan

- Spec hasil konversi Google Discovery sering menaruh `required` hanya di teks `description`; `build` lalu
  menghasilkan body kosong yang **tetap lolos** validasi. Cek `wajib=` di tabel sebelum percaya.
- `$ref` siklik (skema pohon) membuat dereference tak berujung; skrip memotong siklus jadi `{}` — jangan
  kaget bila field bersarang dalam hilang dari contoh.
- `nullable: true` (OpenAPI 3.0) bukan JSON Schema; harus jadi `type: [x, "null"]` sebelum divalidasi.
- Path param wajib di-`quote`; `@` dibiarkan agar email tetap terbaca, spasi tetap jadi `%20`.
- `Content-Type` tanpa `application/json` membuat banyak server menolak sebelum skema diperiksa.
- Operasi GET tanpa `requestBody` harus **tidak** divalidasi sebagai objek; `None is not of type object`
  adalah gejala skrip lama, bukan request salah.
- Host asli kerap butuh kunci (`hapikey`, Bearer); lab lokal tidak. Jangan simpulkan 401 sebagai request cacat.
- openapi-spec-validator 0.9.0 (PyPI, Apache-2.0) sudah ada; pin 0.7.1 tetap dipakai untuk reproducibility — catat versinya di bukti.

## Verifikasi

- Ulangi langkah 4 dua kali; hasil harus tetap `VALIDASI LULUS` (deterministik).
- Kontrol negatif: `req-salah.json` harus `VALIDASI GAGAL: 2 pelanggaran skema` dan `send` rc=1.
- `bash selftest.sh` harus berakhir `HASIL: LULUS` dengan `sah=1 salah_gagal=1 kirim_rc=0`.
- `sha256sum` spec harus sama dengan `provenance.md` (spec tidak tertukar).
- `python3 spec_client.py parse --spec rusak.json` (400 byte pertama) harus `GAGAL: spec tidak terbaca`, rc=2.

## Rujukan

- `scripts/spec_client.py` — parse/build/validate/send, satu berkas.
- `scripts/server_lab.py` — stub kontrak (200/422), port 8893.
- `scripts/selftest.sh` — rantai bukti + kontrol negatif.
- `references/lab-api-spec-klien.md` — lab lengkap + pembersihan.
- `references/dorks.md` — cara memilih spec kecil dari apis.guru (≤25 baris).
- `references/spec-*.json` — 3 spec contoh ber-SHA (maks 5).
- `verification.md` — keluaran asli. `provenance.md` — URL, SHA, lisensi, perubahan.

## Sumber diperiksa

- `https://pypi.org/project/openapi-spec-validator` — validator OpenAPI 2.0/3; versi terbaru 0.9.0 (dibuka 2026-12-21).
- `https://github.com/python-openapi/openapi-spec-validator` — repo resmi, lisensi Apache 2.0 (dibuka 2026-12-21).
