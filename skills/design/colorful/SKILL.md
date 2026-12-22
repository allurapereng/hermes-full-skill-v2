---
name: colorful
description: 'Use when saturated multi-hue palette must stay AA.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, colorful, palette, contrast, accessibility, css]
triggers: ["colorful UI", "bright palette", "vibrant colors", "WCAG contrast", "color tokens"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Colorful — warna cerah yang tetap terbaca, bukan pelangi yang menyilaukan

Warna cerah terasa kuat karena saturasi, tetapi keterbacaan ditentukan oleh **lightness**. Kuning
lemon dan hijau mint bisa sangat kontras dengan tinta gelap, sementara merah dan pink terang justru
gagal untuk teks putih. Skill ini mengatur palet jenuh dengan bukti rasio, bukan selera.

## When to use

- Landing page, kampanye, dasbor kreatif, atau produk anak muda yang butuh palet banyak warna.
- Brief menyebut "vibrant", "colorful", "cerah", "candy", "neobrutalism", atau "banyak warna".
- Butuh grafik/chart dengan beberapa seri warna dan tetap lolos buta warna.
- Palet sudah ada tetapi belum diuji terhadap WCAG.

Bukan untuk: tampilan tenang satu aksen (`claude`, `clean`); tampilan gelap sinematik (`dramatic`);
konsol kerja padat (`ant`, `enterprise`).

## Aturan inti (ambang, bukan selera)

1. **Kontras adalah keputusan lightness, bukan saturasi**. Untuk teks body: ≥ 4.5:1 (AA); teks besar
   ≥ 3:1; target internal 7:1 (AAA, SC 1.4.6) untuk teks utama.
2. **Jangan menaruh teks putih di atas warna cerah**. Rasio terhadap putih: Lemon `#FFD60A` 1.41:1,
   Aqua `#00C2FF` 2.07:1, Mint `#00D1B2` 1.95:1, Bright Green `#34C759` 2.22:1; merah/pink cerah
   sekitar 3.5:1 (gagal untuk body). Pakai tinta `#111111` (13.38:1 di lemon, 8.51:1 di hijau).
3. **Maksimal 3 hue jenuh + 1 netral** dalam satu layar; salah satu menjadi dominan, dua lainnya
   aksen. Tinta gelap `#121212` boleh menjadi teks, border, dan bayangan keras sekaligus.
4. **Border dan bayangan struktural** (gaya neobrutalis): border 3px dan hard shadow 4px adalah titik
   awal; tanpa blur, offset konsisten.
5. **Jangan mengandalkan warna saja** untuk status/seri: sertakan label, pola, atau ikon; untuk chart
   sediakan palet aman buta warna (3 palet uji) dan urutan yang tetap.
6. **Latar krem lebih ramah** daripada putih murni: `#FFFDF5` dengan tinta `#121212` = 18.40:1 dan
   terasa seperti kertas.
7. **Batasi gradien**: gradien hanya untuk bidang dekoratif, tidak di belakang teks kecil; jika
   dipakai di belakang teks, ukur kontras di titik paling buruk.

## Langkah kerja

1. Tetapkan 1 netral (krem/putih) + 1 tinta gelap + 3 warna jenuh dengan peran (utama, sekunder,
   sinyal).
2. Hitung rasio setiap pasangan teks/latar yang akan dipakai; catat di tabel token.
3. Tentukan warna teks per bidang: bidang terang → tinta gelap; bidang gelap → putih.
4. Bangun komponen: tombol, badge, kartu, alert; beri border 2–3px dan shadow keras bila gaya
   neobrutalis.
5. Untuk chart, pilih 4–6 warna dengan lightness berbeda dan uji dalam mode buta warna.
6. Uji di layar terang dan redup, zoom 200%, dan cetak hitam-putih.

## Contoh

```css
:root {
  --ink: #121212;
  --cream: #fffdf5;          /* ink di atas cream: 18.4:1 */
  --canary: #ffe600;         /* ink: 14.8:1 */
  --mint: #2ee090;           /* ink: 10.9:1 */
  --pink: #ff5c8a;           /* ink: 6.4:1 — putih hanya untuk headline besar */
  --blue: #3b82f6;           /* ink: 5.1:1 */
  --border: 3px solid var(--ink);
  --hard: 4px 4px 0 var(--ink);
}
.btn { background: var(--canary); color: var(--ink); border: var(--border); box-shadow: var(--hard); padding: 12px 20px; border-radius: 0; }
.btn:hover { transform: translate(-2px, -2px); box-shadow: 6px 6px 0 var(--ink); }
.btn:active { transform: translate(2px, 2px); box-shadow: 2px 2px 0 var(--ink); }
.card { background: var(--cream); color: var(--ink); border: var(--border); box-shadow: var(--hard); padding: 20px; }
.pill { background: var(--mint); color: var(--ink); border: 2px solid var(--ink); border-radius: 999px; padding: 4px 12px; font-weight: 700; }
/* Untuk chart: jangan pakai warna saja */
.series-1 { background: #1f77b4; border-left: 4px solid var(--ink); }
```

## Edge cases

- **Kuning di atas putih**: jangan untuk teks atau ikon garis tipis; kuning butuh tinta gelap atau
  border.
- **Merah untuk error**: merah `#FF3B30` dengan teks hitam lolos, tetapi untuk tombol pakai teks
  putih hanya jika ukuran ≥ 24px; tambahkan ikon.
- **Foto berwarna di kartu cerah**: beri border tinta dan jangan menaruh teks langsung di foto.
- **Mode gelap**: warna jenuh menyilaukan di latar gelap; turunkan saturasi 10–20% atau turunkan
  lightness, dan uji ulang semua pasangan.
- **Grafik banyak seri (> 6)**: kelompok ke "lainnya" atau gunakan pola/ tekstur; jangan menambah
  hue baru tanpa uji.
- **Print**: warna neon hilang; pastikan ada versi grayscale dengan kontras dan pola yang sama.

## Guardrail

- Jangan memakai teks putih untuk body di atas kuning, aqua, mint, atau hijau terang.
- Jangan memakai lebih dari 3 hue jenuh + 1 netral per layar.
- Jangan mencampur radius besar dan sudut tajam dalam satu komponen (pilih satu bahasa bentuk).
- Jangan memakai gradien di belakang teks kecil tanpa mengukur titik terlemah.
- Jangan memakai warna sebagai satu-satunya pembeda status.
- Jangan memakai lebih dari 2 jenis hard shadow (offset/ukuran harus konsisten).

## Kriteria selesai

- [ ] Setiap pasangan teks/latar tercatat rasionya; body ≥ 4.5:1, teks besar ≥ 3:1.
- [ ] Tidak ada teks putih body di atas warna terang; tinta gelap dipakai di semua bidang terang.
- [ ] Maksimal 3 hue jenuh + 1 netral; satu hue dominan.
- [ ] Border/shadow konsisten (3px/4px atau setara); tanpa blur pada shadow.
- [ ] Chart punya palet aman buta warna + label/pola.
- [ ] Ada uji mode gelap dan cetak grayscale.

## Sumber

Dibuka 21 Des 2026. Query: "colorful web design palette accessibility contrast"; "vibrant color
palette UI design high contrast"; "gradient colorful design system tokens".

- accessibility.build — palet teruji WCAG 2.2 (8 palet terang/gelap + 3 palet aman buta warna untuk
  chart; kontras teks terendah 6.70:1; body 17.85:1, target AAA 7:1 SC 1.4.6):
  https://accessibility.build/accessible-color-palettes
- Gradiently — palet cerah yang tetap terbaca (Lemon `#FFD60A` 1.41:1 lawan putih / 13.38:1 lawan
  hitam; Aqua 2.07/9.14; Mint 1.95/9.68; Green 2.22/8.51; merah/pink ±3.5:1):
  https://gradiently.design/guide/bright-color-palettes
- ColorIndicator — palet neobrutalis (6 warna: `#FFE600`, `#2EE090`, `#FF5C8A`, `#3B82F6`, ink
  `#121212`, krem `#FFFDF5`; border 3px, hard shadow 4px; ink di krem 18.40:1):
  https://colorindicator.com/academy/neobrutalism-ui-color-palette
