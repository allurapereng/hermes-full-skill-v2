---
name: hx-mk-dir-discovery
description: "Use when finding new agent marketplaces to mine."
version: 1.0.0
author: Hermes Agent
license: private
tags: [marketplace, discovery, awesome-list, x402, agents]
triggers: [cari marketplace agen, daftar direktori bayaran, perlu kandidat baru, tambah seed]
dependencies: []
metadata:
  hermes:
    tags: [marketplace, discovery, awesome-list, x402]
    related_skills: [hx-mk-liveness, hx-mk-payout-proof]
---

# HX-MK-DIR-DISCOVERY

## When to use
- Butuh kandidat domain baru untuk pencarian pasar (MARKETFORGE Tahap B).
- Ketemu awesome-list, directory MCP, x402scan, atau daftar "awesome" lain dan mau ubah jadi daftar domain.
- Seed kandidat menipis dan perlu turunan kueri dari pola yang produktif.

## Bukan untuk
- Menilai kelayakan atau payout sebuah domain (pakai hx-mk-liveness lalu hx-mk-payout-proof).
- Mencari kandidat lewat mesin pencari saja tanpa daftar (itu tugas kueri, bukan ekstraksi direktori).
- Domain yang butuh login untuk dilihat (G30: lewati, catat).

## SUMBER (verbatim, snapshot sha256 di provenance.md)
- https://raw.githubusercontent.com/punkpeye/awesome-mcp-servers/main/README.md
- https://raw.githubusercontent.com/e2b-dev/awesome-ai-agents/main/README.md
- https://x402scan.com/
- https://github.com/coinbase/x402
- https://registry.modelcontextprotocol.io/v0/servers?limit=5

## PROSEDUR
1. Kumpulkan URL daftar mentah (raw, bukan halaman render). Satu daftar = satu berkas markdown.
2. Jalankan: `python3 scripts/dir_discovery.py --list <url> [--list <url>] --min-score 1 --out kandidat.jsonl`
3. Skrip mengekstrak semua URL, mengelompokkan per domain teregistrasi, membuang domain non-kandidat (github.com, youtube.com, twitter.com, medium.com, discord.gg, arxiv.org, dll), dan memberi skor sinyal: marketplace/gig/task/bounty/hire/earn/pay/x402/mcp/api/agent +1, kata "dead"/"deprecated" -3.
4. Dedup terhadap katalog yang sudah ada: `--seen katalog.jsonl` (kunci = domain teregistrasi, lowercase, tanpa www).
5. Ambil maks 60 domain per domain sumber (MAX_PER_DOMAIN=60). Tulis JSONL: `{domain, source_url_verbatim, score, hint}`.
6. Setiap domain wajib lanjut ke hx-mk-liveness; yang mati dicatat GUGUR-LIVENESS, bukan dibuang diam-diam.

## GERBANG
| Gate | Kriteria |
|---|---|
| G7 | Perintah + flag eksplisit (`--list`, `--out`, `--seen`) |
| G8 | Versi skrip dipatok di header skrip; Python 3.10+ |
| G9 | Target contoh: dua raw awesome-list di atas |
| G10 | Bukti: jumlah domain mentah, sesudah filter, sesudah dedup, 15 teratas |
| G11 | Tanpa kunci API; hanya GET publik |
| G12 | Pasif; 1 req/detik/daftar; UA jelas |
| G19 | Tidak ada placeholder; semua jalur diisi |
| G20 | Skor sinyal angka, bukan "kelihatan bagus" |
| G21 | Pasif + `--rps 1` |
| G22 | Catatan false positive: repo pribadi, mirror, domain parkir |
| G23 | Tanpa kunci berbayar |
| G24 | Langkah lanjutan: liveness → payout → eligibility |

## OUTPUT
`kandidat.jsonl` (satu objek per domain) + ringkasan stdout: `mentah=N sesudah_filter=N sesudah_dedup=N`.
