---
name: matrix
description: 'Use when a terminal-green console needs dense mono data.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, matrix, terminal, monospace, dark, data]
triggers: ["tampilan terminal hijau", "console mono", "tema Matrix", "dark data dashboard"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Matrix — terminal hijau yang bisa dibaca

Matrix adalah bahasa visual terminal: latar nyaris hitam, satu hijau fosfor, huruf monospace, dan
data yang padat. Referensi filmnya berguna untuk atmosfer, tetapi layar kerja butuh yang lebih
membosankan: kontras cukup, angka sejajar, dan hujan karakter yang tidak menutupi teks.

## When to use

- Dashboard internal, log viewer, konsol admin, atau alat developer yang boleh terasa teknis.
- Brief menyebut "terminal", "Matrix", "hijau di atas hitam", "cyber", atau "monospace".
- Data utama berupa angka, kode, log, atau status yang butuh perataan vertikal.

Bukan untuk: situs publik dengan audiens luas (`clean`, `professional`); konten bacaan panjang
  (`editorial`, `refined`); antarmuka yang butuh banyak warna semantik (`material`); halaman yang
  brand-nya terang dan ramah (`lingo`, `cafe`).

## Aturan inti (ambang, bukan selera)

1. **Latar nyaris hitam, bukan abu**: `#0B0C14` atau `#050905`; teks utama hijau fosfor `#33FF33`
   (14.2:1 pada latar tema) atau putih `#F4F7FB` bila angka harus paling terbaca.
2. **Satu aksen hijau** untuk aksi/status; hijau redup untuk data sekunder tetap harus >= 4.5:1;
   merah/amber hanya untuk error/warning dan selalu dengan ikon/teks.
3. **Mono untuk semuanya**: Space Mono; angka `font-variant-numeric: tabular-nums`; label uppercase
   11-12px tracking 0.06em; body 14-16px; jangan di bawah 13px untuk teks yang perlu dibaca.
4. **Grid 8px**: padding 8/16/24, tinggi baris tabel 32-36px, border 1px `#1F3B2F`. Sudut 0-2px.
5. **Hujan karakter hanya dekorasi**: `aria-hidden`, di belakang konten, opacity <= 0.30, berhenti
   saat `prefers-reduced-motion: reduce`, dan tidak pernah menutupi teks. Jangan memakai canvas
   full-screen di halaman login tanpa tombol mati.
6. **Tabel padat**: angka rata kanan, header tetap, zebra <= 5% atau garis 1px; sel kosong "—";
   teks panjang `text-overflow: ellipsis` + `title`; jangan menyembunyikan kolom tanpa indikator.
7. **Fokus**: outline 2px solid hijau + offset 2px; hover menaikkan luminance, bukan hanya glow.
   Jangan mengandalkan `text-shadow` untuk membuat teks terbaca.
8. **Gerak**: kursor berkedip maksimal 1 Hz; flash maksimal 3 kali per detik (WCAG 2.3.1); tidak ada
   kedipan penuh layar.

## Langkah kerja

1. Tentukan data utama dan aksi tunggal; tulis layar tanpa hiasan lebih dulu.
2. Pasang token: latar, 3 tingkat teks hijau/putih, garis, error/warning, focus.
3. Pilih skala tipe dan grid 8px; pastikan angka memakai `tabular-nums` dan lebar kolom stabil.
4. Bangun tabel/log dengan header tetap, baris 32-36px, dan state kosong/loading/error.
5. Tambahkan lapisan atmosfer (scanline/hujan) hanya jika perlu: `aria-hidden`, opacity rendah,
   berhenti saat reduced motion, dan tombol mati bila animasi penuh layar.
6. Uji kontras semua pasangan, zoom 200%, keyboard, dan performa pada perangkat lemah.
7. Cek bahwa tidak ada info yang hanya dibedakan oleh hijau vs merah.

## Contoh

```css
:root {
  --bg: #0b0c14;
  --panel: #10131f;
  --line: #1f3b2f;
  --green: #33ff33;
  --green-dim: #7dff9a;
  --ink: #f4f7fb;
  --danger: #ff6b6b;
  --warn: #ffd166;
  --mono: "Space Mono", ui-monospace, "SFMono-Regular", monospace;
}
body { background: var(--bg); color: var(--green-dim); font: 400 14px/1.5 var(--mono); }
.panel { background: var(--panel); border: 1px solid var(--line); padding: 16px; }
table { border-collapse: collapse; width: 100%; font-size: 14px; }
th, td { height: 34px; padding: 0 12px; border-bottom: 1px solid var(--line); }
td.num { text-align: right; font-variant-numeric: tabular-nums; }
:focus-visible { outline: 2px solid var(--green); outline-offset: 2px; }

@media (prefers-reduced-motion: reduce) {
  .rain, .cursor { animation: none !important; }
}
```

```css
/* hujan dekoratif: hanya transform, tidak menyentuh teks */
.rain { position: fixed; inset: 0; z-index: -1; opacity: .18; pointer-events: none; }
.rain span { animation: fall 8s linear infinite; }
@keyframes fall { to { transform: translateY(110vh); } }
```

## Edge cases

- **Glow di teks kecil**: `text-shadow` hijau membuat huruf 12px kabur; pakai glow hanya pada display
  atau biarkan tanpa glow.
- **Hijau di atas hijau**: teks `#33FF33` di panel `#0F3D2A` bisa turun di bawah 4.5:1; ukur, jangan kira.
- **Buta warna merah-hijau**: error jangan hanya merah; beri ikon, label "GAGAL", dan pola.
- **String panjang**: hash, URL, dan stack trace merusak tabel; `overflow-wrap: anywhere` dan scroll
  horizontal di dalam panel, bukan di halaman.
- **Layar OLED**: hitam murni bisa membuat smearing saat scroll; `#0B0C14` sedikit lebih aman.
- **Font hilang**: Space Mono hanya 400/700; jangan fabrikasi bold dengan `text-shadow`; sediakan
  fallback monospace dan uji metrik.
- **Hujan full-screen**: bisa memakan CPU/GPU di laptop lama; batasi jumlah kolom dan matikan di
  perangkat sentuh jika tidak perlu.

## Guardrail

- Jangan memakai hijau sebagai satu-satunya pembeda status; selalu ada teks/ikon.
- Jangan menutupi teks dengan hujan, scanline, atau noise; kontras teks tidak boleh turun karena dekorasi.
- Jangan membuat animasi berkedip > 3 kali/detik atau kilatan layar penuh.
- Jangan memakai bahasa ini untuk artikel panjang atau formulir yang harus terasa ramah.
- Jangan menambah lebih dari dua warna sinyal (merah, amber) di luar netral hijau.

## Kriteria selesai

- [ ] Semua teks >= 4.5:1; teks besar >= 3:1; status tidak color-only.
- [ ] Angka sejajar (`tabular-nums`), kolom tidak melompat saat data berubah.
- [ ] Baris tabel 32-36px; header tetap; state kosong/loading/error ada.
- [ ] Fokus 2px terlihat di semua kontrol; keyboard mencapai seluruh aksi.
- [ ] Hujan/scanline `aria-hidden`, opacity <= 0.30, mati pada reduced motion.
- [ ] Tidak ada animasi > 3 kedipan/detik; tidak ada scroll listener untuk efek.
- [ ] 1280px dan 360px: data penting tetap terbaca tanpa zoom.

## Sumber

Dibuka 21 Des 2026 (query: "matrix digital rain effect CSS tutorial", "terminal dark UI green on black contrast ratio", "monospace cyberpunk dashboard UI design"):

- Green Phosphor CRT — teks default `#33FF33` 14.2:1 (AAA), 12 dari 12 aksen >= 4.5:1, merah 6.2:1:
  https://gogh.website/green-phosphor-crt
- Digital Rain — hujan karakter murni CSS (`@keyframes fall`, `.stream`, variabel durasi/delay/opacity)
  tanpa JavaScript: https://github.com/FrankJamison/Digital-Rain
- Greenscreen — palet terminal hijau alternatif untuk membandingkan latar dan aksen:
  https://gogh.website/greenscreen
