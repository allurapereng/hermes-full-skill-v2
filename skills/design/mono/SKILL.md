---
name: mono
description: 'Use when monospace type must anchor code or data UI.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, monospace, typography, code, tables, terminal]
triggers: ["monospace ui", "gaya terminal", "font kode", "tabel angka sejajar"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Mono — satu lebar untuk kode, ID, dan kolom

Monospace memberi setiap karakter lebar sama. Itu wajib untuk kode dan log, berguna untuk ID,
timestamp, dan kolom angka; buruk untuk paragraf panjang. Mono bukan otomatis "lebih terbaca" —
biasanya justru sebaliknya untuk teks badan.

## When to use

- Editor kode, log viewer, terminal, dashboard data, atau UI bergaya teknis.
- Butuh perataan kolom, ID yang mudah dibedakan, atau angka monospace untuk status live.
- Brief minta "terminal", "hacker", "mono", "seperti konsol".

Bukan untuk: isi pemasaran panjang (`minimal`, `clean`); tabel keuangan yang cukup dengan
`font-variant-numeric: tabular-nums` pada font proporsional; brand hangat/editorial (`modern`).

## Aturan inti (ambang, bukan selera)

1. **Pemakaian**: mono untuk kode, ID, log, timestamp, kolom angka; proporsional untuk body.
2. **Kriteria font**: bedakan `0/O` dan `1/l/I`, x-height cukup, ada weight 400/500/700, lisensi jelas.
   Kandidat umum: JetBrains Mono, IBM Plex Mono, Source Code Pro.
3. **Stack**: `ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`; WOFF2 subset; fallback
   sistem selalu ada.
4. **Ukuran**: body mono >= 16px (lebih kecil hanya untuk metadata >= 13px); line-height 1.5-1.6;
   letter-spacing 0 kecuali ALL-CAPS (+0.04em).
5. **Angka**: `font-variant-numeric: tabular-nums`; kolom angka rata kanan; desimal sejajar; kolom
   teks rata kiri.
6. **Kode**: blok `overflow-x: auto`, jangan membungkus paksa baris kode panjang; `tab-size: 2`;
   syntax highlight dengan kontras >= 4.5:1 (komentar >= 4.5:1 juga, jangan abu tipis).
7. **Kontras & fokus**: teks >= 4.5:1 di bg gelap/terang; focus ring 2px; target baris >= 24px.

## Langkah kerja

1. Tentukan bagian mana yang benar-benar butuh lebar sama; sisanya tetap proporsional.
2. Pilih font mono berdasarkan uji karakter `0O1lI` di 14-16px, bukan dari tangkapan layar.
3. Pasang stack + `font-display: swap`; subset hanya glyph yang dipakai bila memungkinkan.
4. Terapkan `tabular-nums` pada angka; atur alignment tabel dan baris log.
5. Untuk blok kode: wrapper `overflow-x:auto` + label bahasa + tombol salin yang bisa difokus.
6. Uji 200% zoom, dark/light, dan baris log 200 karakter.

## Contoh

```css
:root {
  --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  --bg:#0b0f14; --ink:#e6edf3; --muted:#9aa7b4; --accent:#7ee787;
}
body { background:var(--bg); color:var(--ink); font-family:var(--mono); font-size:1rem; line-height:1.55; }
pre.code { overflow-x:auto; padding:1rem; border:1px solid #30363d; border-radius:8px; tab-size:2; }
code { font-variant-numeric: tabular-nums; }
table td.num { text-align:right; font-variant-numeric: tabular-nums; }
.log-line { white-space:pre; overflow-x:auto; }
:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
```

## Edge cases

- **Tabel lebar di ponsel**: mono membuat kolom cepat melebar; bungkus `overflow-x:auto`, jangan
  mengecilkan font di bawah 14px.
- **Kode panjang tanpa spasi**: `overflow-x:auto` + `white-space:pre`; jangan `word-break: break-all`
  karena merusak salinan kode.
- **Angka campuran** (rupiah, persen, satuan): pakai `tabular-nums`; jangan pakai mono untuk seluruh
  paragraf hanya demi angka.
- **Tema terang**: mono tipis terlihat lebih pucat; naikkan bobot ke 450-500 dan pastikan kontras.
- **Font mono untuk display besar**: tracking negatif berlebihan menabrak glyph; uji di 48px+.

## Guardrail

- Jangan memakai mono untuk body copy panjang atau pesan error berisi kalimat panjang.
- Jangan memakai `letter-spacing` negatif pada teks mono kecil.
- Jangan mengandalkan warna untuk membedakan level log; sertakan label teks (`ERROR`, `WARN`).
- Jangan memuat 4 weight + italic + 3 subset tanpa mengukur berat font.

## Kriteria selesai

- [ ] Mono hanya untuk kode/ID/log/angka; body proporsional.
- [ ] `0/O`, `1/l/I` terbaca di 14-16px; stack fallback sistem ada.
- [ ] Blok kode scroll horizontal, `tab-size:2`, sintaks >= 4.5:1.
- [ ] Angka tabular dan rata kanan; kolom teks rata kiri.
- [ ] Zoom 200% dan 360px tidak memotong konten.

## Sumber

Dibuka 21 Des 2026 (query: "monospace font web design guidelines", "monospace typography ui code aesthetic",
"monospace font readability letter spacing tabular numbers"):

- Monospace Fonts for UI and Code — kapan dipakai, kriteria 0/O/1/l/I, stack fallback, WOFF2:
  https://www.uwarp.design/blog/monospace-fonts-for-ui-and-code-guide
- Web Typography: Designing Tables to be Read — tabel sebagai teks, perataan angka:
  https://alistapart.com/article/web-typography-tables
