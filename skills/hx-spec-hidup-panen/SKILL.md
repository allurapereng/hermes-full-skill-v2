---
name: hx-spec-hidup-panen
description: 'Use when panen spec API hidup lalu ubah jadi klien+audit.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: security
tags: [openapi, swagger, graphql, recon, dork, spec]
triggers: [panen openapi.json, cari swagger terbuka, spec API jadi klien, audit spec API]
dependencies: [curl, jq, python3, openapi-generator]
metadata:
  hermes:
    category: security
    tags: [openapi, swagger, graphql, recon, dork, spec]
    related_skills: [hx-dork-mesin-banyak, hx-api-spec-ke-klien, hx-spec-audit-keamanan]
---
# Panen spec hidup → klien → audit

Dork spec hanya berguna bila hasilnya benar-benar spec, bukan halaman dokumentasi. Rutekan tiga langkah:
temukan → validasi JSON → ubah jadi klien/audit.

## When to use

- Hasil dork memuat `openapi.json`, `swagger`, atau `.graphql` dan perlu dipisah spec asli vs halaman UI.
- Butuh klien uji coba dari spec pihak luar tanpa menulis manual.
- Ingin audit cacat desain dari spec sebelum menyentuh server.

Bukan untuk: audit manual kontrak/kode (pakai `hx-api-top10-audit`), atau fuzzing parameter (`hx-ffuf-kalibrasi`).

## Prasyarat

- `curl`, `jq`, `python3`.
- Tiga skill pendamping: `hx-dork-mesin-banyak` (temukan), `hx-api-spec-ke-klien` (bangun klien), `hx-spec-audit-keamanan` (audit).
- Batas sopan: 1 req/detik ke host asing; simpan tiap spec ke `spec/<sha>.json`.

## Prosedur

1. Kumpulkan kandidat URL dari dork `filename:"openapi"`, `path:swagger`, `path:redoc`, `path:.well-known/`.
2. Ambil dengan `curl -s -D hdr -o body -m 20`; **tolak** bila `content-type` bukan JSON/YAML atau body diawali `<!DOCTYPE`.
3. Sahkan struktur: `jq -e '.openapi or .swagger' body` — wajib keluar 0.
4. Sidik jari + simpan: `sha256sum body` → `spec/<sha>.json`; catat URL asal di `spec/index.tsv` (URL verbatim, jangan dinormalkan).
5. Ubah jadi klien: jalankan `hx-api-spec-ke-klien` (OpenAPI Generator / `openapi-typescript`).
6. Audit: jalankan `hx-spec-audit-keamanan` pada berkas yang sama; catat temuan HIGH lebih dulu.
7. Untuk GraphQL: buang `path:playground` yang hanya UI; sahkan dengan POST `{"query":"{__typename}"}`.
8. Ringkas hasil: jumlah kandidat, jumlah spec sah, jumlah ditolak (dengan alasan), temuan per tingkat.

## Kriteria bukti

- Tiap spec sah punya `sha256` + URL verbatim + kode keluar `jq`.
- Tabel penolakan: URL, alasan (bukan-JSON, HTML, 401, 404).
- Minimal satu klien terbangun dan satu temuan audit tercetak dari spec yang sama.

## Jebakan

- Halaman Swagger UI membalas 200 dengan HTML; `filename:swagger.json` di GitHub bisa 0 — pakai `path:swagger`.
- `path:"/openapi.json"` = 0, `filename:"openapi"` = 884.736 — kutip hanya pada kata, bukan path berslash.
- Spec di dalam repo sering contoh/tutorial, bukan milik host hidup: cek `servers[0].url` cocok dengan domain.
- `.well-known/openapi` banyak boilerplate AI-agent; saring yang punya `paths` > 3.
- Rate limit host asing: 429 berarti berhenti 60 detik, bukan ganti UA.

## Verifikasi

- Ulangi `jq -e '.openapi or .swagger' spec/<sha>.json`; harus tetap exit 0.
- Kontrol negatif: ambil satu URL yang sengaja salah (mis. `/openapi.json` pada host statis) → wajib ditolak di langkah 3, bukan disimpan.
- Bandingkan `sha256` saat ambil ulang: berubah = spec dinamis, catat di `spec/index.tsv`.
- Jumlah baris `spec/index.tsv` = jumlah berkas di `spec/`; setiap baris punya URL verbatim.
- Minimal satu klien terbangun dan satu temuan audit tercetak dari spec yang sama.

## Rujukan

- `references/penolakan.md` — daftar alasan tolak dan contoh body.
- `references/dork-spec.md` — dork spec ber-angka hasil.

## Sumber diperiksa

- `https://learn.openapis.org/specification/structure.html` — struktur dokumen OpenAPI, acuan memvalidasi `.openapi`/`.swagger` (diambil 2026-12-21).
- `https://stackoverflow.com/questions/63676429/openapi-standard-location-and-name-of-openapi-document` — alasan tidak ada lokasi baku `/openapi.json` (hasil pencarian 2026-12-21).
