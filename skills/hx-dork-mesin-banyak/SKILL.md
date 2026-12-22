---
name: hx-dork-mesin-banyak
description: 'Use when dork lintas mesin: Bing, GitHub, HF, npm.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: research
tags: [dork, github-code-search, npm, sourcegraph, osint, recon]
triggers: [dork lintas mesin, GitHub code search 10/menit, sourcegraph Cloudflare, permukaan target]
dependencies: [curl, jq, python3, bs4]
metadata:
  hermes:
    category: research
    tags: [dork, github-code-search, npm, sourcegraph, osint, recon]
    related_skills: [hx-nuclei-pilih-template, hx-ffuf-kalibrasi]
---

# Pindai lintas mesin, bukan satu kolom pencarian

Satu mesin selalu punya batas: GitHub 10 kueri/menit, sourcegraph di balik Cloudflare, grep.app 429,
searchcode API 404. Prosedur ini memakai beberapa mesin berurutan sesuai kekuatannya, dengan angka hasil
nyata sebagai patokan lulus.

## When to use

- Butuh permukaan target dari banyak sumber (bukan satu mesin) sebelum menjebol.
- Dork Google tidak lagi memberi hasil dan perlu padanan sintaks mesin lain.
- Mau mengukur apakah sebuah dork masih hidup atau sudah mati.

Bukan untuk: memindai satu host dengan nuclei (pakai `hx-nuclei-pilih-template`) atau membuktikan satu celah (pakai `hx-poc-*`).

## Prasyarat

- `curl`, `jq`, token GitHub di `/root/.secrets/gh-allura.key` (0600).
- Kuota GitHub code search = **10/menit**; satu token dipakai satu proses, jangan menguji manual saat batch jalan.
- Siapkan berkas dork (format `dork | placeholder | sinyal | pasif/aktif | catatan`) — lihat `references/dork-hidup.md`.

## Prosedur cepat (paduan 2026-12-20)

1. **Tentukan kelas**: sintaks penuh (Bing) · kode (GitHub code, 10/menit) · repositori/paket (npm, PyPI, HF) · arsip URL (Wayback CDX) · forum (HN Algolia).
2. **Jalankan lintas mesin paralel** (maks 5-8 request sekaligus, satu per mesin). Jangan pernah paralel di mesin yang sama.
3. **Verifikasi isi, bukan status**: `202`/200 bisa berisi tantangan (DDG 202, body 15 KB). Hitung hasil dengan parser (bs4/json), bukan `len(html)`.
4. **Pakai dork pack AI/agent** (`references/dork-ai-agent.md`) untuk kelas otomasi/agen: MCP, langchain, crewai, n8n, AGENTS.md, SKILL.md.
5. **Saring sebelum jaringan**: regex bentuk per penyedia, buang placeholder (`...`, `xxxx`), baru uji `GET /models` lalu satu completion nyata.
6. **Tanpa limit**: Wayback CDX (arsip), Common Crawl index (arsip), Marginalia (tanpa kunci), HN Algolia, npm/HF — semuanya tanpa kunci dan tanpa pagination error pada uji.

Status mesin terukur ada di `references/sumber-ukur.md`; jangan menebak, baca angka di sana lalu uji ulang 1 request sebelum batch besar.

## Prosedur

1. Petakan sintaks: `inurl:x.json` → `filename:x.json`, `inurl:/path` → `path:path` (**tanpa** garis miring depan), `intitle:"x"` → `filename:x*`.
2. Jalankan fase **GitHub** serial dengan jeda 7,5 detik:
   `curl -s -G -H "Authorization: Bearer $T" -H "Accept: application/vnd.github+json" --data-urlencode "q=$DORK" "https://api.github.com/search/code?per_page=30"`
3. Catat `total_count` + 30 item pertama per dork; tulis satu baris JSONL per dork.
4. Dork dengan `total_count` 0 → tandai MATI dan ganti bentuknya pada putaran berikut (jangan diulang apa adanya).
5. Untuk domain: jalankan `crt.sh` (`?q=%.domain&output=json`) → subdomain; lalu `index.commoncrawl.org` untuk URL historis.
6. Sumber tanpa kunci yang masih hidup: `crt.sh`, `index.commoncrawl.org/collinfo.json`. Kalau sourcegraph membalas `Just a moment...`, jangan ditembak ulang — pakai 2 sumber itu.
7. Jalankan **dua fase terpisah**, jangan dicampur: sumber berkuota (GitHub) serial 7,5 s; sumber tanpa kuota (`crt.sh`, `commoncrawl`) paralel. Menjalankan keduanya dalam satu pool membuat kuota GitHub habis di tengah batch dan sisa dork tercatat 0 palsu.
8. Hasil mentah diolah: hitung repo unik, kelas path (`.env`, `openapi`, `graphql`, `docker`), dan urutkan dork paling produktif.

## Kriteria bukti

- Satu baris JSONL per dork berisi `dork`, `total`, `n`, contoh `repo`+`path`+`url`.
- Ringkasan: jumlah dork hidup/mati, total temuan, repo unik.
- Klaim "dork ini produktif" hanya sah bila ada angka `total_count` dari sesi ini.

## Jebakan

- Tanda kutip di dork membuat GitHub membalas 0 (`"Authorization: Bearer"`), sedangkan tanpa kutip memberi 121 ribu (`"axios.create"` → 1,2 jt). Kutip hanya untuk frasa dua kata.
- `path:"/api/v1"` = 0, `path:api/v1` = 1.046.528 — garis miring depan mematikan dork.
- Kuota habis → `API rate limit exceeded`; jeda 7,5 detik per kueri wajib.
- Satu kueri search GitHub berhenti di 1.000 hasil walau `total_count` lebih besar — pakai beberapa dork sempit, jangan berharap pagination.
- sourcegraph membalas HTML Cloudflare dengan status 200 — periksa isi, bukan kode status.
- Wayback CDX (`web.archive.org/cdx`) bisa >25 dtk pada query `matchType=domain` — beri timeout 60-90 dan gagal-ulang sekali; untuk daftar cepat pakai `prefix=<prefix>` atau `limit` kecil.
- Bing memberi 7 hasil `<h2>` untuk `site:github.com "mcpServers"` (120 KB HTML) — hitung hasil dengan parser, bukan ukuran.
- Hasil 0 bisa berarti dork salah bentuk, bukan berarti permukaan kosong.
- **Batch yang selesai dengan SEMUA dork 0 adalah batch tidak sah.** Uji kendali di awal/akhir: `filename:.env` harus memberi jutaan hasil. Kalau ia 0, penyebabnya kuota/limit, bukan dork mati — ulangi setelah jeda, jangan menyimpulkan apa pun dari run itu.
- Jangan menjalankan probe manual saat batch jalan: satu token = satu kuota, dan uji sampingan memicu `API rate limit exceeded` yang merusak batch yang sedang berjalan.

## Verifikasi

- Ulangi satu dork hidup setelah 60 detik; `total_count` harus bergerak di kisaran sama.
- Uji kontrol: jalankan dork yang sengaja salah (`path:zzz-tidak-ada`) → harus 0.
- Pastikan jumlah baris JSONL = jumlah dork yang dijalankan.
- Bandingkan satu hasil GitHub dengan membuka `html_url`-nya.

## Rujukan

- `references/dork-hidup.md` — 57 dork ber-angka hasil, dipisah per mesin.
- `references/mesin-status.md` — mesin mana hidup/mati dan cara memeriksanya.

## Sumber diperiksa

- `https://docs.github.com/rest/search/search` — terautentikasi 30 request/menit untuk semua search kecuali *search code* (10/menit); tanpa autentikasi 10/menit; maksimum 1.000 hasil per kueri (dibuka 2026-12-21).
- `https://sourcegraph.com/docs/api` — API eksternal baru masuk bertahap sejak Sourcegraph 7.0; tersedia streaming search API, MCP server, Analytics API, dan webhook (dibuka 2026-12-21).
