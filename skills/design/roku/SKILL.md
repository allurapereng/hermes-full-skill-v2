---
name: roku
description: 'Use when a TV dashboard needs 10-foot focus and margins.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, roku, tv, 10-foot-ui, dashboard, focus]
triggers: ["aplikasi TV", "10-foot UI", "dashboard Roku", "fokus remote"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Roku — dashboard TV yang terbaca dari sofa

Roku adalah antarmuka sepuluh kaki: dilihat dari jauh, dinavigasi dengan remote, dan sering berjalan
di perangkat lemah. Tombol kecil, hover, dan efek kaca tidak berlaku. Yang menentukan adalah ukuran
teks, margin 5%, urutan fokus, dan satu state fokus yang tidak mungkin terlewat.

## When to use

- Aplikasi TV, dashboard dinding, layar pameran, atau antarmuka yang dipakai dengan remote/D-pad.
- Brief menyebut "Roku", "Android TV", "tvOS", "10-foot UI", "TV dashboard", atau "navigasi remote".
- Ada jarak tonton 2-3 meter dan interaksi utama berupa empat tombol arah + OK/Back.

Bukan untuk: aplikasi ponsel/desktop dengan pointer (`clean`, `material`); halaman web publik
  yang di-scroll (`editorial`); kontrol berbasis hover atau drag; layar sentuh publik tanpa remote
  (`lingo` untuk kiosk ramah anak).

## Aturan inti (ambang, bukan selera)

1. **Teks 10 kaki**: body minimal 24px, sekunder 20px, label 16px; judul 32-40px. Jangan ada teks
   fungsional di bawah 16px. Bandingkan: web memakai 16-18px, TV mulai dari 24px.
2. **Margin 5%**: konten penting berada dalam inset 5% dari tepi; tvOS memakai 60pt atas-bawah dan
   80pt kiri-kanan. Kartu boleh "mengintip" keluar margin, tetapi teks dan fokus tidak.
3. **Rasio 16:9 tetap**: susun 3 kolom atau rak horizontal; 4-6 kartu per baris; satu baris fokus
   pada satu waktu. Untuk 21:9, kelompokkan elemen ke sudut, bukan merentangkan teks.
4. **Fokus adalah segalanya**: satu state fokus yang jelas — outline 3px terang + skala 1.05 +
   perubahan isi gelap/terang; jangan hanya mengandalkan warna. Default fokus harus terlihat saat
   halaman dibuka.
5. **Ungu sebagai aksen**: `#9333EA` untuk tab/aktif (5.4:1 di putih); `#A855F7` hanya untuk
   highlight besar (3.9:1) — jangan untuk teks kecil di putih.
6. **Perangkat lemah**: Roku adalah platform paling terjangkau dengan hardware terbatas; batasi DOM,
   virtualisasi daftar panjang, gambar berukuran pas, tanpa blur/glass berat, animasi transform 200ms.
7. **Navigasi remote**: urutan fokus mengikuti grid (kiri/kanan/atas/bawah), Back selalu kembali ke
   layar sebelumnya, tidak ada jebakan fokus, dan tidak ada aksi hover-only.
8. **Kontras**: teks >= 4.5:1, idealnya 7:1 untuk teks kecil; state fokus kontras >= 3:1 terhadap
   latar dan terhadap kartu di sebelahnya.

## Langkah kerja

1. Tetapkan bingkai 16:9 dan margin 5%; gambar safe area sebelum menaruh konten.
2. Daftar aksi yang bisa dilakukan dengan remote; buang yang butuh pointer/drag.
3. Pilih skala tipe TV (24/20/16) dan uji dari jarak 2-3 meter di layar sebenarnya.
4. Susun rak: tab atas, satu baris kartu fokus, detail di bawah/kanan; maksimal 6 kartu per baris.
5. Rancang state fokus, pressed, disabled, dan loading; pastikan fokus awal masuk akal.
6. Uji hanya dengan remote/D-pad: kelilingi semua elemen, cek Back, cek tidak ada fokus tersembunyi.
7. Uji performa di perangkat target (Roku kelas bawah), ukur waktu buka dan kelancaran animasi.

## Contoh

```css
:root {
  --bg: #0b0b12;
  --surface: #16161f;
  --ink: #f5f5f7;
  --muted: #b4b4c0;
  --purple: #9333ea;
  --purple-2: #a855f7;
  --focus: #ffffff;
}
body { background: var(--bg); color: var(--ink); font: 500 24px/1.35 Inter, sans-serif; }
.screen { aspect-ratio: 16 / 9; padding: 5%; display: grid; grid-template-rows: auto 1fr; gap: 24px; }
.shelf { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(220px, 1fr); gap: 20px; }
.card { background: var(--surface); border-radius: 12px; padding: 20px; border: 3px solid transparent; }
.card:focus-visible, .card.is-focused {
  outline: 3px solid var(--focus); outline-offset: 4px;
  transform: scale(1.05); border-color: var(--purple-2);
}
.tab[aria-selected="true"] { background: var(--purple); color: #fff; }
@media (prefers-reduced-motion: reduce) { .card { transition: none; } .card:focus-visible { transform: none; } }
```

```html
<nav role="tablist" aria-label="Bagian">
  <button role="tab" aria-selected="true" class="tab">Beranda</button>
</nav>
```

## Edge cases

- **Overscan lama**: panel modern tidak butuh title-safe, tetapi margin 5% tetap menyelamatkan konten;
  jangan menaruh teks di 2% tepi.
- **21:9 / 16:10**: rasio berubah; jangkar grup ke sudut dan biarkan tengah kosong, jangan meregangkan
  teks atau kartu.
- **Fokus tersembunyi**: header sticky atau rak horizontal bisa menutup kartu fokus; gunakan
  `scroll-padding-block`/posisikan ulang.
- **Judul panjang**: batasi 2 baris dengan ellipsis; jangan mengecilkan font di bawah 24px agar muat.
- **Subtitle**: butuh latar/scrim dan ukuran >= 24px; jangan menimpa HUD atau tombol fokus.
- **Hardware lambat**: gambar 4K di kartu kecil membuang memori; sediakan ukuran tepat dan lazy load.
- **Ungu di putih**: `#A855F7` hanya 3.9:1; pakai `#9333EA` untuk teks kecil atau tebalkan ukuran.

## Guardrail

- Jangan mengandalkan hover, drag, scroll wheel, atau kursor.
- Jangan memakai teks fungsional di bawah 16px; jangan mengecilkan teks untuk memaksa muat.
- Jangan membuat fokus tidak terlihat atau hanya berupa perubahan warna halus.
- Jangan memakai blur/glass, bayangan besar, atau animasi berat di perangkat Roku kelas bawah.
- Jangan menaruh konten penting di luar margin 5% atau di area yang bisa terpotong overscan.

## Kriteria selesai

- [ ] Body >= 24px, label >= 16px, judul 32-40px; teks terbaca dari 2-3 meter.
- [ ] Konten penting dalam margin 5%; aman di 16:9, 21:9, dan 16:10.
- [ ] State fokus 3px + skala/isi, terlihat di semua kartu, termasuk fokus awal.
- [ ] Navigasi D-pad mengelilingi semua elemen; Back berfungsi; tidak ada jebakan fokus.
- [ ] Tidak ada interaksi hover-only; semua aksi bisa dengan remote.
- [ ] Animasi hanya transform/opacity, <= 200ms, mati saat reduced motion.
- [ ] Uji di perangkat target: buka layar < 2 detik dan scroll rak tanpa patah.

## Sumber

Dibuka 21 Des 2026 (query: "Roku UI design guidelines purple", "10-foot UI TV design focus states", "TV app design safe area overscan"):

- Designing For TV: Principles, Patterns And Practical Guidance (Part 2) — margin 5%, tvOS 60pt
  atas-bawah/80pt samping, baseline TV 24px vs web 16-18px, fokus sebagai inti interaksi, Roku
  berhardware lemah: https://www.smashingmagazine.com/2025/09/designing-tv-principles-patterns-practical-guidance/
- Layouts — Android TV — rasio tetap 16:9, optimasi sumbu horizontal/vertikal, dan grid layout:
  https://developer.android.com/design/ui/tv/guides/styles/layouts
- Roku DESIGN.md — palet ungu `#9333EA`/`#A855F7` dan tipografi Inter untuk membandingkan token:
  https://brands.nickharty.com/roku
