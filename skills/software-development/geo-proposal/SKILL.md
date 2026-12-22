---
name: geo-proposal
description: 'Use when drafting a GEO proposal from a site audit.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Geo proposal

## When to use

- User minta proposal layanan GEO client-ready dari audit `~/.geo-prospects/audits/<domain>*.md`.
- Perlu 3 tier layanan dengan harga dan rekomendasi tier berdasarkan skor audit.
- Mau memperbarui status prospect setelah proposal dibuat.

- Bukan untuk: menjalankan audit itu sendiri (pakai `/geo quick <domain>`), mengirim proposal ke prospect, atau menjamin skor GEO = peringkat platform/AI.

## Alur kerja

1. Cek audit: `ls ~/.geo-prospects/audits/<domain>*.md`. Bila tidak ada, sarankan `/geo quick <domain>` dulu.
2. Ekstrak skor keseluruhan/per-kategori, 3 critical finding, quick wins, business type, estimasi organic traffic.
3. Tentukan tier: `0-40` Premium, `41-60` Standard, `61-75` Basic. Jangan memilih paket mahal hanya dari skor yang belum tervalidasi.
4. Isi template: company, skor, 3 pain point dalam bahasa bisnis, revenue at risk hanya bila ada input terukur (beri label skenario).
5. Tulis `~/.geo-prospects/proposals/<domain>-proposal-<date>.md`.
6. Update `prospects.json` hanya bila workflow lokal diminta; jangan menyentuh file audit.
7. Baca ulang: tidak ada placeholder `[ ]`, setiap angka punya sumber/tanggal, klaim kapabilitas/harga/klien hanya bila dikonfirmasi.

## Perintah kunci

```
/geo proposal <domain-or-audit-file> [--tier basic|standard|premium] [--client-name "Name"] [--monthly EUR]
/geo proposal electron-srl.com
/geo proposal electron-srl.com --tier standard --client-name "Electron Srl"
/geo proposal ~/.geo-prospects/audits/electron-srl.com-2026-03-12.md
```

```
ls ~/.geo-prospects/audits/ | grep electron-srl
grep -n "^## \|GEO Score\|Score" ~/.geo-prospects/audits/electron-srl.com-*.md
```

## Jebakan

- Audit read-only: jangan publish, deploy, atau mengubah situs target tanpa persetujuan eksplisit.
- Jangan mengarang angka traffic/revenue; skenario tanpa input terukur harus dilabeli jelas.
- Jangan mengisi nama agensi, harga, syarat, atau klaim studi kasus tanpa konfirmasi.
- GEO score adalah heuristik internal, bukan skor platform resmi atau prediktor pendapatan.
- Preserve file yang sudah ada; update prospect record hanya bila diminta.

## Verifikasi

- Jalankan `/geo proposal` pada satu audit contoh; cek file proposal muncul dan exit sukses.
- Periksa proposal: semua placeholder terisi, angka konsisten dengan audit.
- Uji domain tanpa audit: harus menyarankan audit dulu, bukan mengarang isi.

## Sumber

- https://arxiv.org/abs/2311.09735
- https://developers.google.com/search/docs/appearance/ai-features
- https://schema.org/
