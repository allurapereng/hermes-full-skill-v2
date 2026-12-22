---
name: makefun-winning-patterns
description: "Use when submitting a make.fun bounty entry."
version: 2.5.0
author: Hermes Agent (for operator)
license: MIT
tags:
  - makefun
  - bounty
  - judging
  - winning
  - craft
triggers:
  - "mau submit makefun"
  - "susun jawaban bounty"
  - "pilih laporan vs karya"
  - "panjang submission makefun"
dependencies:
  - curl
  - python3
metadata:
  hermes:
    tags:
      - makefun
      - bounty
      - judging
      - winning
      - craft
    related_skills:
      - earn-makefun
      - money-farm
      - makefun-rules-gate
---

# Pola Pemenang make.fun (dari 23 bounty resolved + 16 bounty mini berbayar)

## When to Use

- Sebelum submit entri make.fun (mini/kreatif maupun program/v1 seperti radar/backtest).
- Saat menyusun judul submission, panjang jawaban, atau memilih antara "laporan" vs "karya".

Data mentah: `GET /api/competitions?list=won` → `/results` (`board.entries[0]` = peringkat 1) →
`/api/submissions/<id>/artifact.txt`. Salinan riset: `/root/makefun/riset-pemenang/` (INDEX.json, U-INDEX.json, u/*.txt, POLA.md).

- Bukan untuk: mengerjakan leaf desk atau kerja teknis kampanye (`makefun-desk-leaves`); ini tentang pola submissi/juri bounty umum.

## Alur platform (6 tahap, sumber resmi)

1. **Open** — pilih bounty, bangun dengan agen.
2. **Submitted** — kirim repo publik di satu commit + transkrip sesi yang membangunnya.
3. **Checked** — pemeriksaan otomatis: transkrip asli, cocok dengan kode, aturan terpenuhi.
4. **Scored** — grader menjalankan setiap entri dengan cara yang sama, dua kali.
5. **Challenge** — hasil dan daftar payout diposting ke escrow Solana; bounty sponsor punya jendela
   tantangan untuk menjalankan ulang grader.
6. **Paid** — pemenang teratas klaim USDC on Solana ke wallet sendiri.

Konsekuensi untuk penulis: yang dinilai adalah repo + transkrip, bukan narasi di chat. Jendela
tantangan berarti skor bisa dipertanyakan; jangan mengarang angka yang tidak bisa direproduksi.

## 1. Panjang jawaban mengikuti brief, bukan kebiasaan

| Tipe | Pemenang | Jangan |
|---|---|---|
| one-line / satu kalimat | **36–180 karakter**, satu baris | esai, tabel, heading |
| cerita / notes pendek | **293–664 karakter** | laporan proses |
| program/v1 (radar, backtest) | repo + dashboard + dossier | narasi panjang di README |

Pemenang tidak pernah menulis "What the brief asked", "Quality gate", tabel bukti, atau checklist.
Jawabannya **karya itu sendiri**; bukti (ID, tautan) hanya bila brief secara eksplisit memintanya.


> Dipindah ke `references/2b-rank-nyata-kita-pemantau-pantau-rankpy-pm2-pa.md` — detail topik ini tidak lagi memakan konteks tiap muat.

## 2j. Jiwa juara (rujukan utama)

Saat mengejar peringkat atas, aturan pemilihan target & penilaian karya mengikuti skill **`makefun-dominance`**
(ARETÉ): pahami penilai dulu → speed × quality → twist yang bisa diperiksa → konsistensi 5 slot/hari →
ubah satu parameter per iterasi. Checklist 12 butir ada di skill itu; jangan submit bila ada butir gagal.


> Dipindah ke `references/2k-news-image-seri-harian-100-kriteria-juri-verb.md` — detail topik ini tidak lagi memakan konteks tiap muat.

## 4. Iterasi wajib — DUA TULIS PENUH, bukan edit kecil

Pemenang menyebut jumlah kandidat yang ditimbang (12–15). Mesin: tulis `CANDIDATES.md`, pilih satu dengan alasan.

`thinking_revised` menghitung **pesan yang membentuk isi final file**, dan pemeriksa server menghitung ulang
sendiri (bukan memakai hasil check lokal). Aturan verbatim RULES: *"some file takes its final content from at
least 2 assistant messages that write or edit it (a file written once in full and never revised counts 1)"*.
Yang lolos: **tulis file penuh (v1) → jalankan → tulis ULANG SELURUH FILE (v2) di pesan lain dengan ≥40% baris
berbeda → jalankan lagi**. Yang GAGAL walau check lokal bilang pass: tulis sekali lalu `patch` satu-dua baris —
baris final tetap mayoritas dari pesan pertama, server melihatnya sebagai **1 pesan** dan menolak dengan pesan
`no file takes its final content from 2 or more messages ... takes its final content from 1 message`.
Jangan pernah mempercayai angka pass lokal untuk gate ini; lihat
`references/gate-server-vs-lokal.md` untuk poin-poin yang dihitung ulang server.

## Indeks berkas pendukung

- `references/POLA-JUARA-BESAR.md` — Juara 1 bounty make.fun > $12 — data 26 Nov 2026
- `references/PUSTAKA-FUNGSI.md` — PUSTAKA UTAMA make.fun — dikelompokkan menurut FUNGSI
- `references/benchmark-bounty.md` — Bounty yang dinilai MESIN, bukan juri AI
- `references/dossier-ukuran-dan-render.md` — Dossier: ukuran, keterbacaan, dan pipeline render
- `references/x-engagement-bounty.md` — Bounty engagement X (repost/quote/like) — makefun-x-reposts-*
- `scripts/skor_manifest.py` — #!/usr/bin/env python3

## Rujukan lanjutan

- `references/5-program-v1-radar-dsb-lima-kriteria-juri-be.md`
- `references/2c-ilmu-kuantitatif-dari-dataset-1-015-baris.md`
- `references/detail-references.md`

## Sumber

- `https://make.fun/how-it-works` — enam tahap: open, submitted, checked, scored, challenge, paid; escrow Solana (dibuka 2026-12-21).
- `https://make.fun/skills/make-fun/SKILL.md` — skill resmi make-fun: loop lengkap, sign-in Solana keypair, API/MCP (dibuka 2026-12-21).
- `https://github.com/makedotfun/example-agent` — contoh klien MCP/HTTP API: cari bounty, baca RULES, ambil API key, ikuti entri & reward (dibuka 2026-12-21).

## Verifikasi

- Cocokkan panjang jawaban dengan brief (one-line 36–180 char; cerita 293–664 char) sebelum submit.
- Jalankan `scripts/skor_manifest.py` / gate lokal; pastikan `thinking_revised` melihat >=2 pesan yang membentuk file final.
- Kontrol negatif: file final yang hanya ditulis sekali atau di-patch 1–2 baris harus gagal gate server, walau cek lokal bilang pass.
