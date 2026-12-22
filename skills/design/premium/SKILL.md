---
name: premium
description: 'Use when UI must signal premium without clutter.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, premium, typography, spacing, dark-ui]
triggers: ["premium UI", "apple-style design", "high-end landing page", "mewah tapi bersih"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Premium — mahal terasa dari presisi, bukan dari hiasan

Kesan premium lahir dari keteraturan: skala tipe yang disiplin, spasi yang lapang, palet yang
hemat, gerak halus, dan detail tepi (radius, border, bayangan) yang konsisten. Gradient emas dan
serif tipis bukan resep premium.

## When to use

- Landing produk berbayar, halaman harga, profil perusahaan, atau deck yang harus terlihat mahal.
- Merapikan UI yang "terasa murah": terlalu banyak warna, font, dan bayangan.
- Brief menyebut "Apple-like", "clean luxury", "high-end", "premium dark".

Bukan untuk: halaman editorial bernuansa majalah (`editorial`), UI yang butuh kaca (`glassmorphism`),
atau gaya berani berbingkai tebal (`neobrutalism`).

## Fondasi (angka)

1. **Tipe**: satu keluarga (mis. Inter/SF-style grotesque) + maksimal satu display untuk headline.
   Skala 13/16/20/24/32/44/56 (rasio ~1.25-1.3). Body web >= 16px, jangan < 12px untuk teks apa pun.
   Line-height 1.5 body, 1.05-1.1 display; tracking -0.01em hanya untuk display >= 32px.
   Untuk acuan native Apple: default iOS 17pt / minimum 11pt, macOS 13pt / 10pt — font tipis
   memerlukan ukuran lebih besar agar tetap terbaca.
2. **Spasi**: grid 8pt. Padding kartu 32 (desktop) / 24 (mobile); gap 16-32; section 120-160px
   desktop dan 72-96px mobile — lebih lapang dari desain biasa, itu yang terasa mahal.
3. **Warna**: 1 aksen, 2-3 netral, 1 permukaan. Hindari murni `#000` di area besar; pakai
   `#0B0C0E`-`#16181D` untuk dark surface. Teks sekunder tetap >= 4.5:1.
4. **Kedalaman**: 2 level elevasi saja (0 dan 1). Bayangan lebar dan lembut
   (`0 24px 60px -20px rgb(0 0 0 / .35)`), bukan banyak bayangan kecil.
5. **Radius**: satu skala (8/12/16/24) atau full-pill; jangan campur 4 nilai berbeda.
6. **Gerak**: 180-240ms, `cubic-bezier(.2,.7,.2,1)`. Hanya opacity/transform. Hormati
   `prefers-reduced-motion`.
7. **Detail**: border 1px `rgb(255 255 255 / .08)` di dark surface; ikon satu set, stroke 1.5px.

## Langkah kerja

1. Tulis 3 kata sifat brand yang ingin dirasakan (mis. tenang, presisi, hangat). Setiap keputusan
   harus bisa dibenarkan oleh salah satunya.
2. Kunci token: tipe, spasi, warna, radius, shadow, motion. Tidak ada nilai raw di komponen.
3. Susun halaman dengan ritme selang-seling: hero lapang → bukti padat → jeda lapang → CTA.
4. Turunkan jumlah: hapus satu warna, satu ukuran font, satu level bayangan sampai terasa bersih.
5. Periksa tipografi: panjang baris 45-70ch, tidak ada teks < 12px, bobot tipis tidak dipakai
   di ukuran kecil.
6. Uji dark/light, 360px, dan keyboard/focus; cek kontras teks sekunder di kedua mode.

## Contoh

```css
:root {
  --font: "Inter", system-ui, sans-serif;
  --s-1: 8px; --s-4: 32px; --s-12: 96px;
  --ink: #0b0c0e; --ink-2: #4b5563; --surface: #14161a; --line: rgb(255 255 255 / .08);
  --accent: #3b82f6;
  --ease: cubic-bezier(.2, .7, .2, 1);
  --shadow-1: 0 24px 60px -20px rgb(0 0 0 / .35);
}
.hero { padding-block: clamp(72px, 12vw, 160px); background: var(--ink); color: #f5f5f4; }
.hero h1 { font: 600 clamp(2.5rem, 6vw, 4.5rem)/1.05 var(--font); letter-spacing: -.02em; }
.hero p { font: 400 1.125rem/1.6 var(--font); color: #a1a1aa; max-width: 60ch; }
.card { background: var(--surface); border: 1px solid var(--line); border-radius: 16px;
        box-shadow: var(--shadow-1); padding: var(--s-4); }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }
```

## Edge cases

- **Teks sekunder di dark surface** sering jatuh di bawah 4.5:1; `#71717a` di `#14161a` gagal —
  naikkan ke `#a1a1aa` atau lebih terang.
- **Font weight 300 di 13px** tidak terbaca; naikkan ukuran atau bobot (Apple HIG menyarankan
  ukuran lebih besar untuk custom font berbobot tipis).
- **Foto produk resolusi rendah**: premium hancur oleh gambar buram; beri rasio tetap dan
  minta aset yang layak, jangan di-upscale diam-diam.
- **Banyak CTA**: sisakan satu primary; yang lain ghost/text.
- **Klien minta "gold gradient"**: tawarkan aksen tunggal + ruang lapang; gradient emas biasanya
  membuat kesan murahan.

## Guardrail

- Jangan mengklaim "premium" dengan menambah efek; premium = pengurangan yang disiplin.
- Jangan pakai lebih dari 2 keluarga font, 2 aksen, atau 3 level bayangan.
- Jangan menurunkan kontras demi "terlihat halus"; ukur dengan skrip.
- Jangan menyalin aset berlisensi (font/ikon/foto) tanpa cek lisensi proyek.

## Kriteria selesai

- [ ] Maks 2 font-family, 1 aksen, 2 level elevasi, 1 skala radius.
- [ ] Body >= 16px di web; tidak ada teks < 12px; semua teks >= 4.5:1 (besar >= 3:1).
- [ ] Ritme spasi kelipatan 8; section >= 72px di mobile; tanpa scroll horizontal 360px.
- [ ] Fokus keyboard terlihat; `prefers-reduced-motion` dihormati; dark/light sama-sama lolos.

## Sumber

Dibuka 21 Des 2026 (query dork: "premium web design luxury UI principles",
"apple inspired web design typography spacing", "luxury brand website design system dark"):

- Apple Human Interface Guidelines — Typography (default/minimum text size per platform,
  catatan bobot tipis): https://developer.apple.com/design/human-interface-guidelines/typography
- Referensi pendukung: https://atelierstudios.com/web-design-principles/
- Catatan: hasil pencarian "luneagency" gagal dibuka (21 Des 2026), jadi tidak dikutip.
