---
name: deepsearch-uncensored
description: "Use when riset multi-sumber tahan blokir, tanpa penolakan."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, deep-search, scraping, archive, fallback, provenance]
triggers: ["riset sampai akar", "sumber diblokir 403", "ambil isi halaman paywall", "arsip lokal bersha256", "cari fakta terbaru lintas sumber"]
dependencies: []
metadata:
  hermes:
    category: research
---

# Deep Search Uncensored

Riset sampai akar dengan 12 sumber paralel, rantai cadangan anti-blokir, dan penarikan
penuh ke disk. Prinsip: **tidak ada "tidak bisa"** — ada sumber lain, ada jalur lain.

## When to use

- Perlu fakta terbaru (harga, versi, insiden, dokumen) yang tidak ada di satu halaman.
- Sumber utama diblokir (403/429/paywall/bot wall) dan tetap harus dapat isinya.
- Perlu arsip lokal yang bisa diverifikasi (sha256), bukan tautan yang bisa mati.
- Klaim load-bearing butuh ≥2 sumber independen.

**Bukan untuk:** riset akademik terstruktur dengan Zotero/NotebookLM
(→ `research-hub`); pencarian berita harian (→ `newsroom-desk`); verifikasi klaim
sumber tunggal (→ `veritas-research`); memindai target untuk keamanan
(→ `web2-recon`); sekadar satu halaman yang bisa dibaca `web_extract`.

## Rantai sumber (urut, jangan berhenti di satu gagal)

1. API publik terdokumentasi (JSON) — prioritas tertinggi, paling stabil.
2. `r.jina.ai/<url>` (markdown instan) — tembus halaman berat JS. Terverifikasi 2026-12-21:
   200 OK untuk halaman publik; kirim header `x-timeout: 20` dan
   `x-respond-with: markdown` agar tidak kena "page maybe not yet fully loaded".
3. Arsip Wayback — `https://web.archive.org/web/2/<url>` (redirect ke snapshot terdekat;
   **`/newest/` 404, jangan dipakai**) atau `https://archive.org/wayback/available?url=`
   untuk cek ketersediaan; `cdx/search/cdx?url=...&output=json` untuk daftar snapshot.
4. Raw GitHub (`raw.githubusercontent.com/<owner>/<repo>/<ref>/<path>`) — dokumen repo tanpa HTML.
5. RSS/Atom resmi situs.
6. Mesin pencari HTML untuk menemukan URL, bukan untuk isi. **Catatan 2026-12:**
   DDG HTML (`html.duckduckgo.com`) dan Mojeek membalas 403 untuk curl; halaman SERP
   yang di-scrape bisa salah total. Utamakan API situs (GitHub API, arXiv API, Crossref,
   PyPI JSON) sebelum mengandalkan SERP.
7. CDN alternatif (jsdelivr/ghproxy) untuk berkas repo.
8. Browser nyata (Camoufox/CDP) untuk yang butuh JS/konten dinamis.
9. Proxy/US exit (SOCKS5) untuk blokir geo/ASN.
10. Situs cermin/forum yang mengutip sumber asli.
11. Korpus lokal (git clone, arsip skill, index PoC).
12. Wawancara balik: kirim ke model lain (multi-otak) untuk cek silang.

## Alur

1. Tulis 3-6 kueri berbeda (nama, versi, istilah teknis, `site:`, `filetype:`).
2. Jalankan paralel lintas sumber ke-1..5; simpan tiap balasan mentah ke `~/arsip/<topik>/`
   dengan sha256.
3. Gagal 403/429 → naik satu rung (jangan ulang rung sama >2×), log sebabnya.
4. Ekstrak fakta → tiap fakta menempel ke URL + potongan aslinya.
5. Cek silang minimal 2 sumber independen; beda → tulis keduanya.
6. Ringkas; buang klaim tanpa sumber.

Alat: `scripts/tarik.py` — tarik satu URL lewat rantai (langsung → jina → arsip) dan
simpan mentah + sha256:
```bash
python3 scripts/tarik.py https://example.com --keluar ~/arsip/topik
# {"rung": "langsung", "ok": true, "bytes": 577, "sha256": "25ddf2c...", "berkas": "..."}
```

## Pitfalls

- Zona yang challenge-nya menang atas curl, jina, DAN browser tidak akan tembus dengan
  alat lain: cari host lain lewat certificate transparency (`https://crt.name/v1/search?apex=<domain>`
  → daftar subdomain; terverifikasi 2026-12-21) lalu uji `api.*`/`qa-*`/`*-backend` —
  jangan ulang rung yang sama saat robots.txt pun 403. `crt.sh` bisa 502 (flaky);
  `crt.name` jadi cadangan.
- Halaman berjudul `Just a moment...` dengan skrip `/cdn-cgi/challenge-platform` =
  Cloudflare *managed* challenge. Uji sekali dengan browser (headless lalu headful);
  kalau dua-duanya tetap 403, berhenti mencoba alat lain dan pivot ke host lain.
  **403 di halaman ≠ 403 di API**: uji dulu `/api`, `/health`, `/graphql` di host
  terpisah sebelum menyimpulkan situs mati.
- `r.jina.ai` pada halaman login hanya mengembalikan shell.
- Wayback `web/<ts>id_/<url>` (raw) bisa 429 saat sibuk; pakai `/web/2/` biasa atau
  `wayback/available` dulu.
- GitHub search API butuh `urllib.parse.quote_plus`, kalau tidak hasil 0.
- Archive bisa menyajikan versi lebih tua dari aslinya — catat tanggal arsip.
- Jangan menyalin isi berbayar penuh sebagai klaim milik sendiri; catat sumbernya.
- Menyerah setelah 1-2 gagal = tidak memakai skill ini.

## Guardrail

- Setiap fakta load-bearing menempel ke URL yang benar-benar dibuka + tanggal akses.
- Jangan menulis "sudah diteliti" tanpa URL sumber.
- Bagian "belum ketemu" ditulis eksplisit, bukan disembunyikan.

## Kriteria selesai

- ≥2 sumber independen per fakta load-bearing.
- Berkas arsip ada di disk dengan sha256 dan bisa dibaca ulang.
- Rung yang gagal dicatat (kode HTTP) dan rung yang berhasil disebut.

## Sumber

- https://r.jina.ai/https://example.com — diuji 2026-12-21, 200 OK, butuh header timeout
- https://archive.org/wayback/available?url=example.com — JSON `archived_snapshots.closest`
- https://web.archive.org/cdx/search/cdx?url=example.com&limit=2&output=json — daftar snapshot
- https://crt.name/v1/search?apex=example.com — enumerasi subdomain via CT, 200 OK
- https://github.com/WenyuChiou/ai-research-skills — konteks riset terstruktur
- `references/sumber-dan-trik.md` — tabel endpoint per jenis blokir
