---
name: power
description: 'Use when a dark page must feel expensive, not harsh.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, power, dark, monochrome, luxury, typography]
triggers: ["dark premium", "monokrom mewah", "hero hitam besar", "high-end brand"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Power — hitam yang tenang, bukan hitam yang menusuk

Power adalah halaman gelap dengan tipografi besar, palet monokrom, dan satu aksen metalik tipis.
Kesan mahalnya datang dari penghematan: empat tingkat teks, dua bobot, ruang besar, dan tidak ada
glow di mana-mana. Hitam murni + putih murni terasa tegas di mockup, tetapi melelahkan setelah satu
paragraf.

## When to use

- Hero brand, halaman agensi, peluncuran produk premium, atau portofolio yang harus terasa mahal.
- Brief menyebut "dark luxury", "monokrom", "premium", "bold heading", atau "seperti fashion house".
- Konten utama berupa headline besar, visual kualitas tinggi, dan CTA tunggal.

Bukan untuk: aplikasi dengan banyak data dan warna semantik (`enterprise`, `material`); halaman
  yang harus terasa hangat/ramah (`lingo`, `cafe`); bacaan panjang (`editorial`, `refined`); brand
  yang identitasnya terang — jangan memaksa tema gelap hanya karena tren.

## Aturan inti (ambang, bukan selera)

1. **Empat tingkat teks, tidak lebih**. Contoh di latar `#080A0F`: primary `#F4F7FB` (~175:1),
   secondary `#D8E0EA` (~60:1), body `#9BA7B7` (8.2:1), muted `#7B8CA0` (5.75:1).
2. **Jangan pakai abu yang gagal**: `#64748B` di atas latar itu hanya 4.2:1 — di bawah 4.5:1 untuk
   teks normal. Label kecil, tanggal, dan caption wajib memakai tingkat muted yang lolos.
3. **Hitam tidak harus #000**. Untuk permukaan besar, `#080A0F` atau `#0A0A0B` lebih nyaman dan
   mengurangi smearing OLED; `#000000` boleh untuk aksen/hero pendek.
4. **Tipe**: Oswald (atau display lain) untuk headline, `clamp(3.5rem, 9vw, 8.75rem)`, tracking
   -0.02em, line-height 0.95-1.02. Body 17-18px/1.55, maksimal dua bobot (400 dan 600).
5. **Satu aksen metalik tipis**: champagne/emas (`#C8A96A`) hanya untuk hairline, label, atau kata
   kunci, <= 5% area; jangan untuk paragraf atau tombol besar. Sisanya monokrom.
6. **Tanpa glow di teks kecil**: `text-shadow`/`filter: blur` hanya untuk display besar atau dekorasi
   tepi dengan opacity <= 0.15. Di bawah 24px, glow menurunkan ketajaman.
7. **Ruang adalah kemewahan**: satu ide per viewport, section 96-160px, maksimal 66ch untuk teks;
   jangan menjejalkan tiga CTA dan lima badge.
8. **Garis dan fokus**: border struktural 1px `#2A2A2E`; border input minimal `#52525B` (>= 3:1 pada
   latar gelap); focus ring 2px `#F4F7FB` + offset 2px. Bayangan tidak terlihat di hitam — pakai
   garis/tepian cahaya.

## Langkah kerja

1. Tentukan satu pesan per layar dan satu aksi; tulis headline tanpa hiasan.
2. Pasang token 4 tingkat teks + 1 aksen; hitung kontras terhadap latar sebenarnya.
3. Pilih skala tipe dan ruang section; tetapkan 2 bobot saja.
4. Susun komposisi: headline, satu visual, satu CTA, satu baris bukti. Buang sisanya.
5. Tambahkan tekstur/garis metalik seperlunya; jangan lebih dari satu jenis aksen.
6. Uji di layar OLED dan LCD, di ruangan terang, zoom 200%, dan dengan `prefers-reduced-motion`.
7. Periksa semua teks < 24px terhadap 4.5:1; perbaiki yang memakai abu `#64748B`.

## Contoh

```css
:root {
  --bg: #080a0f;
  --bg-deep: #000000;
  --ink: #f4f7fb;
  --ink-2: #d8e0ea;
  --body: #9ba7b7;   /* 8.2:1 */
  --muted: #7b8ca0;  /* 5.75:1 */
  --line: #2a2a2e;
  --gold: #c8a96a;
  --display: "Oswald", "Arial Narrow", sans-serif;
}
body { background: var(--bg); color: var(--body); font: 400 17px/1.55 var(--display); }
h1 {
  color: var(--ink); font-size: clamp(3.5rem, 9vw, 8.75rem);
  line-height: .98; letter-spacing: -.02em; font-weight: 600; text-wrap: balance;
}
.label { color: var(--muted); font: 400 12px/1 var(--display); letter-spacing: .14em; text-transform: uppercase; }
.section { padding-block: clamp(96px, 12vw, 160px); }
.rule { border: 0; border-top: 1px solid var(--line); }
:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
```

## Edge cases

- **Abu "elegan" yang gagal**: `#64748B` (4.2:1) sering dipilih karena terlihat halus; naikkan ke
  `#7B8CA0` atau lebih terang.
- **Teks tipis di latar gelap**: bobot 300 yang tipis terlihat lebih tipis di dark mode; pakai 400+
  untuk body di bawah 24px.
- **Gradien dan glow berlebihan**: lebih dari 2 stop atau blur besar membuat halaman terasa murah;
  batasi gradien pada satu area, blur pada dekorasi.
- **OLED smearing**: hitam murni dan transisi abu-abu gelap bisa meninggalkan jejak; gunakan `#080A0F`.
- **Gambar stok**: foto terang dengan filter gelap sering kehilangan detail; pilih gambar dengan
  pencahayaan rendah asli atau beri scrim.
- **Bayangan di hitam**: `box-shadow` hitam tidak terbaca; gunakan border `#2A2A2E` atau highlight 1px.
- **Zoom 200%**: headline `clamp` bisa menabrak CTA; uji tinggi viewport pendek dan orientation landscape.

## Guardrail

- Jangan memakai lebih dari empat tingkat teks atau menambah aksen kedua.
- Jangan menaruh glow/blur di belakang teks kecil atau paragraf.
- Jangan memakai hitam pekat + putih murni untuk blok bacaan panjang; turunkan ke `#080A0F`/`#F4F7FB`.
- Jangan mengorbankan kontras demi "kesan mewah"; kemewahan bukan alasan untuk 3:1.
- Jangan memakai badge, stok foto, atau animasi otomatis untuk mengisi ruang yang kosong.

## Kriteria selesai

- [ ] Semua teks >= 4.5:1 (besar >= 3:1); tidak ada `#64748B` untuk teks normal.
- [ ] Maksimal 4 tingkat teks dan 2 bobot; body >= 17px.
- [ ] Satu aksen metalik <= 5% area; tidak ada glow pada teks < 24px.
- [ ] Section 96-160px; satu pesan dan satu CTA utama per viewport.
- [ ] Focus ring 2px terlihat; keyboard mencapai semua kontrol.
- [ ] Uji OLED/LCD dan 200% zoom; tidak ada teks terpotong atau CTA menabrak.
- [ ] Reduced motion mematikan transisi; tidak ada animasi otomatis yang mengganggu.

## Sumber

Dibuka 21 Des 2026 (query: "high-end dark website design bold typography", "luxury dark UI contrast small text accessibility", "monochrome dark hero section design"):

- Accessible Dark UI: Getting Contrast Right Without Killing Your Design — latar `#080A0F`, empat
  tingkat teks (175:1, 60:1, 8.2:1, 5.75:1), dan `#64748B` 4.2:1 yang gagal:
  https://davidkilgallon.dev/blog/accessible-dark-ui
- Dark interfaces that stay readable — ambang WCAG tidak berubah untuk tema gelap; hitam/putih murni
  terasa keras dan glow berat mengaburkan teks kecil: https://steo.io/journal/dark-interfaces-that-stay-readable
- Dark Luxe Design Reference — kedalaman charcoal/obsidian dengan aksen emas/champagne tipis dan
  pencahayaan dramatis: https://chrislemke.github.io/website_designs/designs/Dark_Luxe.html
