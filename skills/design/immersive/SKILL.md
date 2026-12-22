---
name: immersive
description: 'Use when a single canvas must tell a story by scroll.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, immersive, scrollytelling, canvas, exhibit, motion]
triggers: ["scrollytelling", "immersive exhibit", "satu kanvas penuh", "scroll-driven story"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Immersive — satu kanvas, cerita bergerak

Immersive adalah halaman pameran: satu kanvas berwarna penuh, kartu putih berbingkai tebal, dan
cerita yang maju mengikuti scroll. Kekuatannya ada pada alur dan kejutan; risikonya scroll-jacking,
konten yang hanya hidup saat animasi jalan, dan pengguna keyboard yang kehilangan setengah cerita.

## When to use

- Halaman peluncuran, laporan interaktif, museum digital, atau portofolio yang punya 3-5 beat cerita.
- Brief menyebut "scrollytelling", "exhibit", "satu kanvas", atau "halaman yang terasa seperti bermain".
- Visual dan gerak adalah bagian dari pesan, bukan hiasan; anggaran animasi dan timeline disepakati.

Bukan untuk: katalog produk dengan banyak tabel dan filter (`levels`, `professional`); artikel panjang
  yang dibaca berurutan (`editorial`); merek yang harus tenang dan tanpa gerak (`clean`, `minimal`);
  dashboard operasional yang butuh data selalu terlihat (`enterprise`).

## Aturan inti (ambang, bukan selera)

1. **Satu kanvas**: jangan ganti warna latar antar-section. Kedalaman dibuat dengan kartu, bidang
   dekoratif, dan bayangan keras (0 blur), bukan dengan selang-seling latar gelap/terang.
2. **Kartu**: permukaan `#FFFFFF`, teks `#111827`, border 2-3px `#000000`, bayangan `6px 6px 0 #000`.
   Jangan pakai bayangan lembut; bahasa visualnya poster, bukan SaaS.
3. **Tipe**: Oswald untuk display dan teks (condensed), JetBrains Mono untuk label, nomor, dan status.
   Display `clamp(2.5rem, 6vw, 5rem)` dengan line-height 1.05; body 16-18px, line-height 1.5.
4. **Cerita**: tiap beat hanya satu ide; total 3-5 beat. Teks yang menjelaskan harus ada di DOM dan
   terbaca tanpa animasi; animasi hanya memperkuat, tidak pernah menjadi satu-satunya pembawa info.
5. **Scroll**: pakai `animation-timeline: view()` / `scroll()` dengan `@supports`; tanpa implementasi
   itu halaman harus tetap tampil statis dan lengkap. Jangan `scroll` listener + `requestAnimationFrame`.
6. **Gerak dikurangi**: `@media (prefers-reduced-motion: reduce)` mematikan animasi, transisi, dan
   smooth scroll; tampilkan keyframe akhir (bukan frame awal yang kosong).
7. **Keyboard & pembaca layar**: setiap region yang bisa di-scroll (`overflow:auto/scroll`) wajib
   `tabindex="0"`, `role="region"`, dan `aria-label`; kalau tidak, itu kegagalan WCAG 2.1.1 level A.
8. **Kontras**: teks body >= 4.5:1 dan teks besar >= 3:1; jangan menaruh teks putih di atas bidang
   cobalt/pink dekoratif tanpa pengecekan; bidang dekoratif diberi `aria-hidden="true"`.

## Langkah kerja

1. Tulis cerita sebagai 3-5 beat: masing-masing satu kalimat + satu bukti visual. Buang beat yang
   hanya mengulang.
2. Bangun DOM semantik lebih dulu: heading, paragraf, gambar dengan alt, urutan baca linear.
3. Pasang token warna/tipe di `:root`; pastikan kartu dan kanvas sudah kontras sebelum animasi.
4. Tambahkan animasi scroll per beat di dalam `@supports (animation-timeline: view())`; tetapkan
   `animation-range` yang jelas dan biarkan konten tetap terlihat di luar rentang.
5. Tambahkan lapisan akses: `prefers-reduced-motion`, `tabindex` untuk scroller, tombol navigasi
   beat, dan `aria-hidden` untuk dekorasi.
6. Uji 360px, 768px, 1280px, zoom 200%, navigasi Tab, serta scroll bertahap (Space/PageDown) seperti
   pengguna keyboard; pastikan tidak ada teks yang hilang.

## Contoh

```css
:root {
  --canvas: #00592b;
  --ink: #111827;
  --card: #ffffff;
  --cobalt: #0023d1;
  --pink: #ff4fa3;
  --font-display: "Oswald", "Arial Narrow", sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, monospace;
}
body { background: var(--canvas); color: #fff; font-family: var(--font-display); }
.card {
  background: var(--card); color: var(--ink);
  border: 3px solid #000; border-radius: 8px;
  box-shadow: 6px 6px 0 #000; padding: 24px;
}
.beat { min-height: 150vh; display: grid; place-items: center; }

@supports (animation-timeline: view()) {
  @media (prefers-reduced-motion: no-preference) {
    .beat__card {
      animation: rise linear both;
      animation-timeline: view();
      animation-range: entry 10% cover 45%;
    }
  }
}
@keyframes rise { from { opacity: .2; transform: translateY(48px) rotate(-1deg); }
                  to   { opacity: 1;  transform: translateY(0) rotate(0); } }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: .01ms !important; animation-iteration-count: 1 !important;
    transition-duration: .01ms !important; scroll-behavior: auto !important;
  }
}
```

```html
<div class="beat" tabindex="0" role="region" aria-label="Bagian 2: malam di gedung">
  <div class="beat__card">…</div>
</div>
```

## Edge cases

- **Scroll bertahap**: pengguna Space, PageDown, atau navigasi landmark bisa melompati rentang animasi.
  Karena itu jangan pernah menyembunyikan konten dengan `opacity: 0` di luar animasi.
- **Region scroll tak terjangkau**: container `overflow:auto` tanpa `tabindex` tidak bisa disentuh
  keyboard; beri `tabindex="0"` dan label, atau biarkan halaman yang scroll.
- **Browser tanpa scroll timeline**: cek `@supports`; di browser lama semua kartu harus tetap muncul
  dengan posisi akhir, bukan menunggu event scroll.
- **Perangkat lemah**: scroll-driven animation berjalan off-main-thread, tetapi gambar besar dan
  efek blur tetap mahal; batasi gambar per beat dan hindari `filter: blur()` di area luas.
- **Teks panjang / zoom 200%**: kartu bisa meluap; pakai `min-height` bukan `height`, dan
  `overflow-wrap: anywhere` untuk kata panjang.
- **Safari/iOS**: `animation-timeline` dan `100svh` punya dukungan berbeda; beri fallback tinggi
  `min-height: 100vh` dan uji perangkat nyata.

## Guardrail

- Jangan mengambil alih scroll (scroll-jacking), mengubah kecepatan wheel, atau menyembunyikan scrollbar.
- Jangan menjadikan animasi syarat untuk membaca konten, harga, atau CTA.
- Jangan memakai lebih dari 2 bidang dekoratif warna vivid dalam satu viewport; poster yang ramai
  kehilangan hierarki.
- Jangan menaruh teks di atas pola atau gambar tanpa plat solid yang menjamin 4.5:1.
- Jangan memulai animasi otomatis bervolume atau berkedip; hormati `prefers-reduced-motion`.

## Kriteria selesai

- [ ] 360/768/1280px: tidak ada scroll horizontal; tidak ada teks terpotong atau hilang.
- [ ] Semua beat terbaca penuh dengan JavaScript mati dan dengan `prefers-reduced-motion: reduce`.
- [ ] Navigasi Tab mencapai setiap kontrol; region scroll punya `tabindex="0"` dan label.
- [ ] Kontras teks >= 4.5:1; teks besar >= 3:1; dekorasi `aria-hidden`.
- [ ] Animasi hanya `transform`/`opacity`; tidak ada `scroll` listener yang menggerakkan layout.
- [ ] `@supports (animation-timeline: view())` punya fallback statis yang lengkap.

## Sumber

Dibuka 21 Des 2026 (query: "immersive web design scrollytelling best practices", "scroll storytelling website accessibility prefers-reduced-motion", "immersive exhibit website design single canvas"):

- How NRK uses scroll-driven animations to bring stories to life — animasi berbasis scroll berjalan
  off-main-thread, dan pengguna yang scroll bertahap bisa melewatkan animasi:
  https://developer.chrome.com/blog/nrk-casestudy
- Accessible scroll animation with prefers-reduced-motion — reset `animation-duration: .01ms`,
  `animation-iteration-count: 1`, `scroll-behavior: auto`, dan tampilkan keyframe akhir:
  https://motion.edokstudio.com/guides/reduced-motion-scroll-animation
- Making scroll storytelling work with a keyboard and a screen reader — container `overflow:auto`
  tanpa `tabindex` adalah kegagalan WCAG 2.1.1 Keyboard level A:
  https://emit-solution.com/blog/accessible-scroll-storytelling
