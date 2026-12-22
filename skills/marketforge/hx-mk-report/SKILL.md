---
name: hx-mk-report
description: "Use when reporting funnel and proof tables."
version: 1.0.0
author: Hermes Agent
license: private
tags: [report, funnel, statistics, proof]
triggers: [tulis laporan corong, tabel temuan, statistik gugur per gate, laporan pasar]
dependencies: []
metadata:
  hermes:
    tags: [report, funnel, statistics]
    related_skills: [hx-mk-ledger, hx-mk-scam-screen]
---

# HX-MK-REPORT

## When to use
- Pencarian pasar selesai/sebagian dan perlu tabel TEMUAN, GUGUR, statistik.
- Perlu memastikan angka kandidat/lolos/gugur konsisten dengan data mentah.
- Menyusun 10 teratas, 5 butuh manusia, 3 pola mati, bagian Celah.

## Bukan untuk
- Menulis narasi pemasaran.
- Menghitung ulang ledger pendapatan (hx-mk-ledger).
- Mengarang baris untuk mengisi tabel; data kosong ditulis apa adanya.

## SUMBER
- https://x402scan.com/ (contoh kategori temuan pay-per-call)
- https://registry.modelcontextprotocol.io/ (contoh direktori)
- https://raw.githubusercontent.com/e2b-dev/awesome-ai-agents/main/README.md (contoh kandidat)

## PROSEDUR
1. Data: `kandidat.jsonl` (satu baris per domain, status gate + skor + bukti).
2. `python3 scripts/report.py --data kandidat.jsonl --out REPORT-bagian.md`
3. Skrip menghitung: total kandidat, unik, lolos, gugur per gate (`Counter`), otomatis penuh/semi/manual, dan memeriksa `lolos + gugur == total`.
4. Tabel TEMUAN kolom: domain, model, fee, minimum, metode payout, kelayakan ID, otomatis/semi/manual, skor, bukti (snapshot).
5. Tabel GUGUR: domain, gate yang menggagalkan. Tiap domain wajib punya snapshot; tanpa snapshot → tidak ditulis (aturan keras).
6. Tulis 10 teratas, 5 butuh manusia, 3 pola mati, Celah (model tanpa sumber) dari kolom data, bukan karangan.
7. Akhiri dengan angka `OTOMATIS-PENUH: N` — hanya hitung `mode=auto`.

## GERBANG
| Gate | Kriteria |
|---|---|
| G7 | `--data`, `--out` eksplisit |
| G8 | Python 3.10+ |
| G9 | Target contoh: kandidat.jsonl hasil Tahap A/B |
| G10 | Bukti: hitungan cocok dengan `--cek` (assert jumlah) |
| G11 | Tanpa kunci |
| G12 | Tanpa jaringan (offline) |
| G19 | Sel kosong ditulis `-`, bukan placeholder |
| G20 | Angka dari Counter, bukan ditulis tangan |
| G21 | Tidak ada scan |
| G22 | Domain yang belum dicek ditulis `PENDING`, tidak dihitung lolos |
| G23 | Tanpa kunci berbayar |
| G24 | Hasil → REPORT.md operator; state.json diperbarui |

## OUTPUT
Bagian markdown siap tempel + statistik.
