---
name: flat
description: 'Use when flat color and clear icons carry the interface.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, flat, color, icons, states, accessibility]
triggers: ["flat design", "tanpa gradient dan shadow", "desain 2d bersih", "ikon datar"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Flat — warna dan ikon yang memikul UI

Flat design menghapus kedalaman palsu: permukaan 2D, warna solid, ikon garis, tipografi jelas.
Karena tidak ada bayangan untuk menunjukkan "bisa diklik" atau "ada di atas", semua itu harus
diganti oleh state, label, dan kontras yang eksplisit.

## When to use

- Aplikasi/landing yang ingin cepat, ringan, dan mudah dipindai; brief "flat", "2D", "tanpa bayangan".
- Ikon dan ilustrasi jadi bahasa utama; palet dibatasi 3 warna brand + 2 netral.
- Redesign dari UI penuh gradient/shadow yang terasa berat dan tidak konsisten.

Bukan untuk: UI yang butuh elevasi/lapisan modal yang jelas dalam sistem besar (`material`);
tampilan cetak bertekstur (`paper`); antarmuka yang justru menjual materialitas (`vintage`).

## Aturan inti (ambang, bukan selera)

1. **Permukaan**: warna solid; tanpa gradient, tanpa bayangan (kecuali scrim overlay modal).
   Kalau elevasi wajib, pakai satu skala (1 level) dan andalkan overlap/urutan, bukan blur.
2. **Warna**: 3 warna brand + 2 netral; 1 aksen untuk aksi utama; status sukses/warning/danger
   terpisah dan tidak dipakai dekoratif. Kontras teks >= 4.5:1, teks besar >= 3:1.
3. **State**: hover, focus, active, disabled, loading wajib didefinisikan dengan perubahan yang
   terlihat tanpa warna saja (border 2px, underline, ikon, teks).
4. **Ikon**: garis 2px pada grid 24px; ikon bermakna >= 3:1 terhadap latar (WCAG 1.4.11); ikon
   tanpa label wajib `aria-label`.
5. **Kontras non-teks**: border field, checkbox, ikon status >= 3:1; jangan garis 1px abu muda.
6. **Radius**: satu nilai (mis. 8px) atau 0; jangan campur 2, 4, 12, 999px tanpa alasan.
7. **Fokus**: `outline: 2px solid` offset 2px; jangan mengandalkan perubahan warna latar saja.

## Langkah kerja

1. Kumpulkan 1 aksi utama per layar; tandai dengan satu-satunya warna aksen.
2. Definisikan token `--brand`, `--accent`, `--neutral-*`, `--danger`, `--focus`.
3. Buat komponen dasar tanpa shadow: tombol, field, kartu, badge; beri 5 state.
4. Gambar ikon di grid 24px, stroke 2px, sudut round; uji di 16px dan 24px.
5. Ganti setiap petunjuk kedalaman dengan petunjuk eksplisit: label, border, ikon, teks status.
6. Uji kontras, keyboard, 360px; cek icon-only button dan state disabled (tetap terbaca tetapi jelas nonaktif).

## Contoh

```css
:root {
  --brand:#1d4ed8; --accent:#f59e0b; --ink:#111827; --muted:#4b5563;
  --surface:#ffffff; --line:#d1d5db; --danger:#b91c1c; --radius:8px;
}
.btn { background: var(--brand); color:#fff; border:2px solid transparent;
       border-radius: var(--radius); padding:.625rem 1rem; font-weight:600; }
.btn:hover { background:#1e40af; }
.btn:active { background:#1e3a8a; }
.btn:focus-visible { outline:3px solid var(--accent); outline-offset:2px; }
.btn[disabled] { background:#e5e7eb; color:var(--muted); border-color:var(--line); cursor:not-allowed; }
.field { border:2px solid var(--line); border-radius:var(--radius); padding:.5rem .75rem; }
.field:focus { border-color:var(--brand); outline:none; } /* selalu barengi focus-visible */
.icon { width:24px; height:24px; stroke:currentColor; stroke-width:2; fill:none; }
```

## Edge cases

- **Flat + tabel**: zebra halus boleh, tapi jangan menghapus garis pemisah dan header; sort indicator
  butuh ikon, bukan warna teks saja.
- **Modal**: butuh scrim (satu-satunya "kedalaman" yang diizinkan); tetap beri border atau shadow
  sangat tipis bila batas modal tidak terbaca di latar gelap.
- **Ikon putih di atas foto**: tambahkan shape/label atau overlay; 3:1 tidak bisa dijamin dari foto.
- **Brand color terlalu terang** untuk teks: pakai untuk isian/ikon besar, versi gelap untuk teks.
- **Dark mode**: flat tetap flat; ganti netral dengan ramp gelap dan uji ulang semua 3:1.

## Guardrail

- Jangan "flat" dengan menghapus focus ring, border field, atau label sehingga aksi tak terbaca.
- Jangan memakai abu-abu rendah kontras sebagai pengganti state disabled.
- Jangan menambah shadow/blur "sedikit" tanpa sistem elevasi; itu memunculkan ambiguitas lapisan.
- Jangan memakai warna sebagai satu-satunya pembawa arti (WCAG 1.4.1).

## Kriteria selesai

- [ ] Tidak ada gradient/shadow dekoratif; maks 1 nilai radius; 1 aksen.
- [ ] Semua komponen punya state hover/focus/active/disabled/loading yang terlihat.
- [ ] Teks >= 4.5:1; ikon/border field >= 3:1; focus 2-3px terlihat.
- [ ] Ikon 24px stroke 2px konsisten; ikon tanpa teks ber-aria-label.
- [ ] 360px tanpa scroll horizontal; dark mode diuji ulang.

## Sumber

Dibuka 21 Des 2026 (query: "flat design principles 2025 critique", "flat design ui shadows depth",
"flat design accessibility contrast icons"):

- Flat Design: key principles — 3 warna brand + 2 netral, state harus terlihat, risiko legibilitas:
  https://www.dualmedia.fr/en/flat-design-interface-principles/
- Depth Hierarchy in UI Design — kapan bayangan/overlap/blur menandai lapisan:
  https://blurscreens.com/blog/depth-hierarchy-in-ui-design
- W3C WCAG 2.2 SC 1.4.11 Non-text Contrast (3:1, tanpa pembulatan):
  https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast
