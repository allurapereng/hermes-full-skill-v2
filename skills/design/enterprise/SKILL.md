---
name: enterprise
description: 'Use when dense B2B console for 8-hour operator shifts.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, enterprise, dashboard, density, dark-mode, wcag]
triggers: ["enterprise dashboard", "cloud console", "data density", "B2B SaaS", "compact mode"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Enterprise — konsol awan yang padat, tenang, dan tetap menyala setelah delapan jam

Enterprise adalah antitesis dari landing page konsumen: setiap piksel dipakai untuk data, dan
kepadatan diatur sebagai fitur. Cloudscape (dipakai AWS sejak 2016) membangunnya dengan prinsip
atomic design, palet light/dark yang bisa di-tema, dan **mode kepadatan konten**—bukan satu ukuran
untuk semua orang.

## When to use

- Konsol cloud, dashboard operasi, tool B2B, atau back-office dengan banyak tabel dan panel.
- Pengguna adalah operator yang bekerja berjam-jam dan butuh memindai anomali cepat.
- Brief menyebut "enterprise", "cloud console", "padat", "compact", atau "dark dashboard".
- Butuh mode terang/gelap dan mode kepadatan yang bisa diganti pengguna.

Bukan untuk: situs pemasaran (`bold`, `artistic`); dashboard konsumen berwhitespace (`clean`);
halaman baca panjang (`basic`, `claude`); tampilan sci-fi dekoratif (`futuristic`).

## Aturan inti (ambang, bukan selera)

1. **Dua kepadatan eksplisit**: `comfortable` baris 40px dan `compact` baris 32px; pengguna bisa
   berganti. Jangan memaksa satu densitas untuk eksekutif (butuh ringkasan lapang) dan operator
   (butuh baris maksimal).
2. **Target sentuh ≥ 24×24 CSS px** (WCAG 2.5.8, Level AA). Pengecualian hanya untuk target inline,
   kontrol UA, atau target yang berjarak ≥ 24px sehingga lingkaran 24px tidak bersinggungan.
3. **Data-to-ink ratio**: setiap garis, padding kartu, dan ikon dekoratif harus membawa informasi;
   buang chrome yang tidak menambah keputusan.
4. **Kontras**: teks body ≥ 4.5:1, teks besar ≥ 3:1, border kontrol ≥ 3:1, fokus ≥ 3:1 terhadap
   latar sekitarnya. Di dark mode jangan sekadar membalik warna; turunkan saturasi aksen.
5. **Grid 8px** (sub-grid 4px), lebar baris tabel 32/40px, dan tinggi header/toolbar mengikuti
   tinggi baris.
6. **Status lengkap**: loading skeleton, empty dengan alasan + aksi, error dengan cara pulih, dan
   state terpilih/hover/focus/disabled yang eksplisit.
7. **Tipografi ringkas**: 12/14/16/20/24/32; angka memakai `font-variant-numeric: tabular-nums` dan
   rata kanan; teks sel tidak membungkus lebih dari 2 baris.

## Langkah kerja

1. Tetapkan token tema (surface, surface-2, border, text, text-muted, accent, danger) untuk terang
   dan gelap sekaligus.
2. Tentukan kerangka: top nav ramping, sider navigasi, header halaman dengan breadcrumb dan aksi.
3. Bangun tabel: header sticky, sort, seleksi, filter di toolbar, pagination atau virtual scroll.
4. Tambahkan panel ringkasan (KPI) di atas tabel; jaga tinggi panel tetap agar tabel tidak melompat.
5. Sediakan pengalih density dan tema; simpan preferensi pengguna.
6. Uji keyboard penuh, zoom 200%, 1280px dan 1920px, serta mode compact di tabel 20 kolom.

## Contoh

```css
:root {
  --bg: #0f1419;
  --surface: #161d26;
  --surface-2: #1e2733;
  --border: #2b3644;
  --text: #e6edf3;          /* di atas --surface: 14.4:1 */
  --muted: #9aa7b6;         /* di atas --surface: 6.9:1 */
  --accent: #4c9aff;        /* di atas --surface: 6.0:1 */
  --danger: #ff6b6b;
  --row-h: 40px;
  --radius: 6px;
}
:root[data-density="compact"] { --row-h: 32px; }
body { background: var(--bg); color: var(--text); font: 400 14px/20px "Inter", system-ui, sans-serif; }
table { width: 100%; border-collapse: collapse; }
th { position: sticky; top: 0; background: var(--surface-2); height: var(--row-h); text-align: left; font: 600 12px/16px inherit; }
td { height: var(--row-h); border-bottom: 1px solid var(--border); padding: 0 12px; }
td.num { text-align: right; font-variant-numeric: tabular-nums; }
tr[aria-selected="true"] { background: rgb(76 154 255 / 0.12); }
:where(button, a, input, select, [tabindex]):focus-visible {
  outline: 2px solid var(--accent); outline-offset: 2px;
}
.icon-btn { inline-size: 32px; block-size: 32px; min-inline-size: 24px; min-block-size: 24px; }
```

## Edge cases

- **Tabel 20 kolom di compact**: sembunyikan kolom sekunder lewat pengaturan kolom, bukan
  mengecilkan font di bawah 12px.
- **Angka panjang**: `tabular-nums`, rata kanan, dan satuan di header; jangan membungkus.
- **Dark mode vs cetak**: sediakan tema terang untuk ekspor/cetak; jangan mencetak tema gelap.
- **Target ikon kecil**: tombol ikon 24px di dalam toolbar 32px butuh area klik lebih besar
  (padding transparan) agar tetap memenuhi 24×24.
- **Zebra strip**: alternatif tipis; jangan memakai dua warna latar yang kontrasnya dekat dengan
  teks sehingga sulit dibaca.
- **Preferensi pengguna berpindah perangkat**: simpan density/tema di profil atau localStorage dan
  hormati `prefers-color-scheme` sebagai default.

## Guardrail

- Jangan memakai satu densitas paksa untuk semua peran pengguna.
- Jangan menaruh target lebih kecil dari 24×24 px tanpa pengecualian WCAG 2.5.8.
- Jangan memakai bayangan berat untuk hierarki; pakai border dan permukaan bertingkat.
- Jangan memakai warna saja untuk status; sertakan ikon/label.
- Jangan membungkus teks sel lebih dari 2 baris; potong dengan ellipsis + tooltip.
- Jangan menambah animasi dekoratif pada tabel atau grafik real-time.

## Kriteria selesai

- [ ] Density comfortable 40px dan compact 32px berfungsi dan tersimpan.
- [ ] Semua target interaktif ≥ 24×24 CSS px atau memenuhi pengecualian jarak.
- [ ] Kontras teks ≥ 4.5:1, border ≥ 3:1, fokus terlihat.
- [ ] Tabel punya sort, seleksi, empty/loading/error, dan pagination/virtual scroll.
- [ ] Mode terang dan gelap memakai token yang sama; aksen disesuaikan.
- [ ] Uji keyboard penuh dan zoom 200% tanpa kehilangan kontrol.

## Sumber

Dibuka 21 Des 2026. Query: "enterprise UI design system dark cloud platform"; "enterprise SaaS
dashboard density design patterns"; "enterprise design system target size 24px WCAG".

- Cloudscape Design System — About (dibuat dan dipakai AWS sejak 2016; atomic design; palet
  theme-able light/dark; content density settings; diuji lintas browser):
  https://cloudscape.design/about
- W3C WAI — Understanding SC 2.5.8 Target Size (Minimum), Level AA (minimal 24×24 CSS px;
  pengecualian spacing/inline/UA/essential): https://w3c.github.io/wcag/understanding/target-size-minimum.html
- BuiltUX — SaaS Dashboard Information Density (rasio data-terhadap-tinta Tufte; densitas harus
  adaptif, eksekutif butuh ringkasan lapang, operator butuh baris maksimal):
  https://builtux.com/saas-dashboard-information-density-compact-vs-cozy-ui-2026
