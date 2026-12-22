---
name: hx-spec-audit-keamanan
description: 'Use when audit spec OpenAPI untuk cacat desain keamanan.'
version: 1.1.0
author: kurasi-hermes
license: CC0-1.0
category: security
tags: ["openapi", "audit", "spectral", "owasp", "security-scheme", "pasif"]
triggers: ["audit spec OpenAPI", "security scheme hilang", "spectral OWASP ruleset", "review kontrak API"]
dependencies: ["python3", "curl", "spectral"]
metadata:
  hermes:
    category: security
    tags: [openapi, audit, spectral, owasp, security-scheme, pasif]
    related_skills: [hx-api-spec-ke-klien, hx-api-top10-audit]
    passive_only: true
    gates: [G25, G26, G27, G28, G29, G30, G31]
---

# Audit keamanan spec OpenAPI: baca kontrak, bukan server

Spec OpenAPI adalah **pernyataan desain**. Kalau operasi tidak menyebut skema keamanan, kunci API
ditaruh di query, versi server ditulis di deskripsi, atau respons 429 tidak pernah didokumentasikan,
itu cacat desain yang bisa dibaca tanpa satu pun request ke host. Skill ini mengubah spec menjadi
temuan berlabel aturan + severity, lalu membuktikan bahwa alatnya tidak menghukum spec bersih.

Sifat: **PASSIVE_ONLY=true** — hanya `curl` ke katalog `api.apis.guru` (unduh spec) dan pembacaan
berkas lokal. Nol request ke host API asli. Tahun acuan: 2026.

Beda dengan `hx-api-spec-ke-klien` (jangan diduplikasi):

| Aspek | `hx-api-spec-ke-klien` | skill ini |
|---|---|---|
| Keluaran | klien + request tervalidasi skema | daftar temuan desain + severity |
| Arah | spec → request → stub lab | spec → aturan audit (statis) |
| Pertanyaan | "request apa yang sah?" | "apa yang salah dari kontraknya?" |
| Butuh lab HTTP | ya (`127.0.0.1:8893`) | tidak |

Gerbang v6:

| Gate | Tuntutan | Dipenuhi di |
|---|---|---|
| G25 | URL sumber verbatim | `provenance.md` baris `source_url_verbatim` |
| G26 | snapshot + sha256 sebelum menulis | `/root/.hermes/staging/skillforge/evidence/K-apisguru/*` + `provenance.md` |
| G27 | `retrieved_at` ISO ≤7 hari | `provenance.md` (2026-12-19) |
| G28 | mode tercatat | M2 REGISTRY API (`api.apis.guru/v2/list.json`) |
| G29 | dedup L4/L5 | `provenance.md` §Dedup (grep pustaka + tembak) |
| G30 | tidak di balik login | `provenance.md` §Akses: 200 tanpa kunci |
| G31 | lisensi diketahui / NO-LICENSE | CC0-1.0 (`provenance.md`) |

## When to use

- Menerima `openapi.json` / `openapi.yaml` (vendor, repo, hasil panen) dan harus menilai postur
  keamanan desainnya sebelum integrasi.
- Review pra-kontrak: API pihak ketiga akan diberi akses ke data pengguna; perlu tahu apakah
  autentikasi, batas laju, dan kebocoran versi terdokumentasi.
- Membandingkan dua versi spec yang sama: temuan bertambah = desain mundur.
- Due diligence ringan atas API publik dari katalog sebelum menyusun PoC.

Bukan untuk: mengirim request, menguji auth nyata (itu `hx-oauth-token-flow-uji`), membangun klien
(itu `hx-api-spec-ke-klien`), atau memindai host (itu `hx-peta-permukaan-api`).

## Prasyarat

- Python 3.11+ (diuji 3.14.9), `curl 8.x`, `sha256sum`. Tanpa dependensi eksternal untuk JSON;
  `pyyaml` hanya bila spec berformat YAML.
- Tanpa kunci API. Katalog `api.apis.guru` terbuka; host spec boleh diakses anonim.
- Folder kerja: `W=~/.hermes/cache/scratch/audit-spec` (jangan `/tmp`, hilang).
- Rate limit: 1 request/detik ke `api.apis.guru`, maks 5 spec per sesi, `timeout 30` per unduhan.
- Versi spec yang diaudit dicatat apa adanya (OpenAPI 3.0.x/3.1.x); jangan "diperbaiki" dulu —
  spec yang cacat struktur adalah temuan, bukan alasan membuang berkas.

## Prosedur

1. Siapkan alat dan catat waktu ambil. Semua langkah berikut statis setelah unduhan:
```bash
export W=~/.hermes/cache/scratch/audit-spec S=$(pwd)
mkdir -p "$W/spec"; cp "$S"/scripts/spec_audit.py "$W/"
date -u +%Y-%m-%dT%H:%M:%SZ | tee "$W/retrieved_at.txt"
```
2. Ambil daftar dari API katalog (halaman `apis.guru/openapi-directory` sudah 404 — pakai API-nya):
```bash
curl -sS -m 30 -o "$W/list.json" -w '%{http_code} %{size_download}\n' https://api.apis.guru/v2/list.json
python3 - "$W/list.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
for k,v in list(d.items()):
    for ver,m in v["versions"].items():
        if m.get("openapiVer","").startswith("3.") and k.count(":")<1:
            print(m["swaggerUrl"]); break
PY
```
3. Pilih 3–5 spec **kecil** (5–60 KB) dan beragam domain. Unduh, lalu kunci dengan sha256 —
   tanpa sha, spec bisa tertukar dan temuan tak bisa direproduksi:
```bash
for u in <url-1> <url-2> <url-3>; do
  f="$W/spec/$(echo "$u" | awk -F/ '{print $(NF-3)"__"$(NF-2)}').json"
  curl -sS -m 30 -o "$f" -w "%{http_code} %{size_download} $f\n" "$u"; sleep 1
done
(cd "$W/spec" && sha256sum *.json | tee "$W/spec.sha256")
```
4. Audit satu spec. `--min-sev MEDIUM` saat triase awal; `LOW` saat laporan penuh:
```bash
python3 "$W/spec_audit.py" --spec "$W/spec/<berkas>.json" --min-sev MEDIUM
```
Keluaran sah diawali `OPERASI: n · publik eksplisit: m · temuan: k (H=… M=… L=…)`, diakhiri
`PUTUSAN: TIDAK LOLOS — k temuan` dan rc=1; spec bersih berakhir `PUTUSAN: BERSIH — 0 temuan`, rc=0.
5. Triase tiap temuan sebelum masuk laporan (lihat `## Jebakan`). Buang yang salah, turunkan severity
   bila ada kontrol di luar spec (gateway, mTLS, WAF). Catat alasan buang di kolom `catatan`:
```bash
python3 "$W/spec_audit.py" --spec "$W/spec/<berkas>.json" --json > "$W/<berkas>.json.out"
```
6. Klasifikasikan ke kelas: `SEC-OPS`/`SEC-PUBLIK` (autentikasi), `SEC-QUERY`/`SEC-SKEMA` (bocor
   kredensial ke log), `VER-BOCOR` (fingerprint), `RATE-NO429`/`RATE-HDR` (abuse), `HTTP-KASAR` (TLS).
   Tulis baris TSV: `spec rule sev where catatan`.
7. Kontrol negatif wajib: jalankan alat pada `references/bersih.json` — harus `BERSIH — 0 temuan`,
   rc=0. Bila tidak, aturan terlalu longgar dan laporan belum sah.
8. Simpan `temuan.tsv`, sha256-nya, dan `verification.md` bertanggal UTC. Jalankan seluruh rantai
   sekali jalan bila perlu: `bash scripts/selftest.sh` → `HASIL: LULUS`.

## Kriteria bukti

- Tiap spec menghasilkan `OPERASI: n` (n>0) dan minimal satu temuan ber-`where` `METHOD /path`.
- Keempat kelas inti muncul pada 3 spec nyata: tanpa-security, parameter sensitif di query,
  versi di deskripsi, tanpa 429. Boleh tersebar antar-spec, tidak harus di satu spec.
- Severity konsisten dengan metode: operasi tulis tanpa auth = HIGH, baca tanpa auth = MEDIUM,
  kunci/secret di query = HIGH, email/telepon/IP di query = MEDIUM, versi = LOW, tanpa 429 = MEDIUM.
- Kontrol negatif `references/bersih.json` = 0 temuan, rc=0; kontrol positif (spec yang sama,
  dirusak lima cara) ≥3 temuan, rc=1.
- `sha256sum -c spec.sha256` lulus; `verification.md` memuat keluaran asli, bukan rangkuman.

## Jebakan

- **API publik bukan cacat.** Spesifikasi yang memang publik (katalog, cuaca tanpa kunci) tetap
  menghasilkan `SEC-OPS`; turunkan ke LOW bila `info.description` menyatakan publik, dan sebut di laporan.
- `security: []` di akar = publik **eksplisit**, bukan lupa. Itu desain; laporkan sebagai MEDIUM
  "tanpa autentikasi di kontrak", jangan HIGH massal per operasi.
- `SEC-QUERY` pada `code`/`callback` sering OAuth yang sah (authorization code memang lewat query).
  Cek alur sebelum menaikkan severity.
- Spec hasil konversi (AWS/Google Discovery) menaruh autentikasi di `x-amazon-apigateway-*` atau
  header tak terdokumentasi; `SEC-OPS` di sana bisa false positive — cari `securitySchemes` dulu.
- `429` tanpa header `Retry-After` tetap temuan (klien tak tahu kapan kembali) — severity LOW, bukan nol.
- Query `token` bisa token unduhan sekali pakai (Airflow logs) yang wajar; HIGH hanya bila token
  adalah kredensial utama yang berlaku lama.
- `servers[].url` relatif (`/api/v1`) bukan berarti tanpa TLS — cek `servers` lain sebelum menuduh
  `HTTP-KASAR`.
- Alat ini tidak membaca `$ref` eksternal; temuan bisa bolong pada spec multi-berkas. Gabungkan dulu
  (`redocly bundle`) atau catat sebagai batasan.
- Spectral `OPENAPI009` (risk high) menandai path tanpa `security` bila `security` global juga tidak ada; ruleset `spectral-owasp-ruleset` memetakan aturan ke OWASP API Top 10 2023 (mis. `owasp:api4:2023-rate-limit`).

## Verifikasi

- Deterministik: jalankan perintah yang sama dua kali; jumlah dan urutan temuan harus identik.
- Kontrol negatif: `python3 scripts/spec_audit.py --spec references/bersih.json` → `BERSIH — 0 temuan`, rc=0.
- Kontrol positif: `bash scripts/selftest.sh` bagian "KONTROL POSITIF" → `TIDAK LOLOS — 6 temuan`, rc=1.
- Spec cacat: `head -c 200 spec.json > rusak.json` lalu audit → `GAGAL: spec tidak terbaca`, rc=2.
- sha256 spec harus sama dengan `provenance.md`; bila beda, ulangi unduhan sebelum menyimpulkan.
- `bash scripts/selftest.sh` harus berakhir `HASIL: LULUS` dengan ketiga spec nyata rc=1.

## Rujukan

- `scripts/spec_audit.py` — 7 aturan statis + keluaran teks/JSON, satu berkas.
- `scripts/selftest.sh` — kontrol negatif, kontrol positif, tiga spec nyata.
- `references/dorks.md` — cara menemukan spec untuk diaudit (≤25 baris).
- `references/lab-audit-spec.md` — tata letak lab, pembersihan, batas pasif.
- `references/bersih.json` — kontrol negatif.
- `references/spec-*.json` — 3 spec nyata ber-sha (dari `api.apis.guru`).
- `verification.md` — keluaran asli. `provenance.md` — URL verbatim, sha, lisensi, dedup.

## Sumber diperiksa

- `https://guides.spectralops.io/docs/openapi009` — OPENAPI009: semua path wajib punya security scheme; risk high (dibuka 2026-12-21).
- `https://github.com/stoplightio/spectral-owasp-ruleset` — ruleset Spectral pemetaan OWASP API Top 10 2023 (api4 rate-limit, api8 inventory-access, dsb.) (dibuka 2026-12-21).
