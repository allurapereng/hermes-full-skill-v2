# Provenance — hx-spec-audit-keamanan

## Sumber (verbatim, tidak dinormalisasi)

source_url_verbatim: `https://apis.guru/openapi-directory`
fetch_url: `https://api.apis.guru/v2/list.json` (API katalog, terpisah dari halaman)
retrieved_at: `2026-12-19T22:55:12Z`
grup: K · mode: **M2 REGISTRY API** · tier: T1 · auth: `-` · rps: 1

STATUS TAUTAN: **LINK-STALE** — halaman `source_url_verbatim` membalas **HTTP/2 404**
(`evidence/K-apisguru/openapi-directory-404.hdr`, sha256 `e76776a9…c6d`). Yang hidup adalah API
`https://api.apis.guru/v2/list.json` (**200**, 8855894 byte) dan spec per-provider di bawah
`https://api.apis.guru/v2/specs/...`.

url_arsip: `http://web.archive.org/web/20210614111026/https://apis.guru/openapi-directory/`
(`evidence/K-apisguru/archive-available.json`, status 200, sha256 `785c71b6…a51`)

## Snapshot + sha256 (diambil sebelum skill ditulis)

| berkas | sha256 | isi |
|---|---|---|
| `evidence/K-apisguru/openapi-directory-404.html` | `7014f9ab26d7a47307fbf17f309cba75d2cc89235f88083f29952ad6903e5085` | halaman 404 (21213 byte) |
| `evidence/K-apisguru/openapi-directory-404.hdr` | `e76776a96bd1dac8445eca1f3f7e740e44efb2ea0f3b30c1ade8f18171f59c6d` | header 404 |
| `evidence/K-apisguru/list.json` | `dfac835d2d1f13dfdb82723d72be1acf567df53c1b710bf6d68e28b795696e66` | katalog API lengkap |
| `evidence/K-apisguru/retrieved_at.txt` | `1533372ded81946fcfba296d345fd7bb34b1c4c729d8230f123370f657f7ea45` | stempel UTC |
| `evidence/K-apisguru/github-license.json` | `789e0aca1b2d5d8ba2e8f5f082e62858630600a2444617864682d71beb0612b1` | metadata lisensi |

## Spec yang diaudit (snapshot + sha, disalin verbatim ke `references/`)

| URL unduh (verbatim) | sha256 | ukuran | referensi |
|---|---|---|---|
| `https://api.apis.guru/v2/specs/abstractapi.com/geolocation/1.0.0/openapi.json` | `5f6e8c821cc406727963c89fcd62b5fdf145029fee58c179058ce9b8ad6196d7` | 6998 | `references/spec-abstractapi-geolocation.json` |
| `https://api.apis.guru/v2/specs/6-dot-authentiqio.appspot.com/6/openapi.json` | `c80f55a97519b0b77838e17d309a1dea17c9659a3316c17b9b084c4ed7037a82` | 27382 | `references/spec-authentiq.json` |
| `https://api.apis.guru/v2/specs/apache.org/airflow/2.5.1/openapi.json` | `d64b718d898f5f0d3da615e61a9491e31f603dff4dbd64ba6365b472026b1b87` | 192450 | `references/spec-airflow.json` |

Perubahan pada spec: **nol** — hanya nama berkas diberi prefiks `spec-`. Spec tak diedit agar temuan
bisa direproduksi persis.

## Lisensi

**CC0-1.0** (Creative Commons Zero v1.0 Universal), dari `GET api.github.com/repos/APIs-guru/openapi-directory`
→ `license.spdx_id = CC0-1.0`. Snapshot: `evidence/K-apisguru/github-license.json`. CC0 → boleh
disalin, diubah, dan didistribusikan tanpa atribusi; atribusi tetap dicantumkan di atas.

## Akses

- `https://api.apis.guru/v2/list.json` → 200 tanpa kunci, cookie, atau header khusus.
- `https://apis.guru/openapi-directory` → 404 tanpa login (bukan 401/403 paywall).
- Ketiga spec per-provider → 200 anonim. Tidak ada halaman di balik login pada jalur yang dipakai.

## Dedup L4 / L5

L4 (isi pustaka): `grep -rilE 'openapi|swagger' ~/.hermes/skills --include=SKILL.md` → 18 skill.
Kandidat terdekat:

| skill | fokus | tumpang tindih | putusan |
|---|---|---|---|
| `hx-api-spec-ke-klien` | spec → klien + request tervalidasi, lab 8893 | sama-sama membaca spec | **tidak duplikat**: keluaran dan metode beda (lihat tabel di SKILL.md) |
| `security/api-security` | uji API hidup (REST/GraphQL) | sama-sama "API security" | beda: di sini nol request |
| `hx-peta-permukaan-api` | enumerasi path/status | sama-sama pasif | beda: di sini tak menyentuh host |

L5 (nama): `grep -rl 'hx-spec-audit'` → belum ada skill lain; nama `hx-spec-audit-keamanan` unik,
tidak bentrok dengan `hx-api-spec-ke-klien`. Uji tembak 5 pemicu + 3 mirip: **5/5 · 0/3**
(`tembak.txt`).

## Gerbang G25–G31

| gate | tuntutan | status | bukti |
|---|---|---|---|
| G25 | verbatim ada | PASS | `source_url_verbatim` di atas, persis baris katalog #98 |
| G26 | snapshot + hash | PASS | 5 snapshot ber-sha di tabel |
| G27 | retrieved_at ≤7 hari | PASS | 2026-12-19, hari yang sama |
| G28 | mode tercatat | PASS | M2 REGISTRY API |
| G29 | dedup L4/L5 | PASS | §Dedup, 18 kandidat diperiksa |
| G30 | tidak di balik login | PASS | 404 page & list.json 200 tanpa kunci/cookie |
| G31 | lisensi diketahui | PASS | CC0-1.0 + snapshot API GitHub |

Catatan: G26 dipenuhi dengan snapshot HTML 404 **dan** snapshot API hidup; keduanya disimpan karena
sumber verbatim sudah mati.
