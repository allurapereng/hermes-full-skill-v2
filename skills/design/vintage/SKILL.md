---
name: vintage
description: 'Use when skeuomorphic, aged textures fit the story.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, vintage, skeuomorphism, texture, 90s-web, nostalgia]
triggers: ["vintage ui", "skeuomorphic", "gaya 90an", "tekstur lawas", "badge vintage"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Vintage — objek lama yang dibuat ulang dengan jujur

Vintage memakai skeuomorphism (elemen digital meniru objek nyata) dan tekstur aus: kertas tua,
label, badge, tombol yang terasa ditekan. Sejarah 90an menunjukkan risiko: tabel padat, latar
ubin, GIF, dan teks berkedip. Ambil rasanya, tinggalkan hambatan aksesibilitasnya.

## When to use

- Brand kerajinan, toko buku, kafe, penginapan, arsip, atau kampanye nostalgia.
- Butuh badge, stempel, label, atau tombol bergaya fisik; bukan sekadar palet era (`retro`).
- Brief minta "vintage", "skeuomorphic", "seperti kemasan lama", "90s web".

Bukan untuk: UI modern datar (`flat`, `clean`); palet dekade tanpa tekstur objek (`retro`);
tampilan cetak bersih (`paper`); aplikasi keamanan yang tidak boleh terlihat "buatan tangan".

## Aturan inti (ambang, bukan selera)

1. **Satu objek metafora**: pilih satu (label kertas, stempel, kartu indeks, tombol logam); jangan
   mencampur logam + kertas + plastik dalam satu layar.
2. **Tekstur**: aus/halftone opacity 4-8%, tidak lebih; tekstur tidak boleh menurunkan kontras teks
   di bawah 4.5:1.
3. **Kontras**: teks >= 4.5:1 setelah tekstur/overlay; jangan memakai krem di atas krem muda.
4. **Kedalaman**: bayangan offset keras 2-4px atau inner shadow 1px untuk pressed; tanpa blur besar.
   State pressed harus terlihat jelas (translasi 1-2px + inset).
5. **Tipe**: 1 display era (serif/brushed/rounded) + 1 body netral 16px+; maks 2 keluarga.
   Jangan memakai font pixel/hias untuk isi atau label form.
6. **Gerak**: tanpa GIF berulang, blink, marquee, atau cursor trail; jika ada efek, durasi <= 300ms
   dan mati pada `prefers-reduced-motion`.
7. **Aksesibilitas**: section 508/WCAG 2.2 AA — fokus 2px solid, target >= 44px, heading urut,
   gambar objek bermakna punya alt.

## Langkah kerja

1. Pilih 1 objek + 1 era (mis. label toko 1950, kartu 90an).
2. Tentukan ground kertas tua dan tinta; uji kontras teks utama dan sekunder.
3. Buat/ pilih tekstur aus halus; terapkan sebagai overlay 4-8% dan matikan di belakang form.
4. Gaya tombol: default terangkat, hover lebih terang, active pressed (inset), disabled jelas.
5. Tambahkan badge/stempel hanya untuk penanda, bukan untuk setiap section.
6. Uji keyboard, teks 200%, reduced motion, kontras; potong semua GIF/marquee.

## Contoh

```css
:root {
  --paper:#efe4cf; --ink:#2b2118; --ink-2:#5a4a3a; --accent:#8a2f1f;
  --aged: url("grain-512.webp");
}
body { background: var(--paper); color: var(--ink); font: 1rem/1.6 "Georgia", serif; }
.stamp {
  display:inline-block; padding:.35rem .75rem; border:2px solid var(--accent);
  color:var(--accent); border-radius:4px; transform:rotate(-2deg);
  letter-spacing:.08em; text-transform:uppercase; font-weight:700;
}
.btn {
  border:1px solid #8a6d4a; border-radius:6px;
  background:linear-gradient(#f7efdf,#e6d6bb);
  box-shadow:0 3px 0 #b79b74, inset 0 1px 0 #fff8ec;
}
.btn:active { transform:translateY(2px); box-shadow:inset 0 2px 4px rgba(0,0,0,.25); }
.btn:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
.aged::after { content:""; position:absolute; inset:0; pointer-events:none;
  background-image:var(--aged); background-size:512px; opacity:.06; mix-blend-mode:multiply; }
@media (prefers-reduced-motion: reduce) { * { animation:none !important; transition:none !important; } }
```

## Edge cases

- **Badge miring di teks**: rotasi > 3 derajat dan posisi absolut bisa menabrak paragraf; tempatkan
  di sel terpisah dan jangan biarkan menutupi teks.
- **Tombol pressed tanpa inset**: pengguna keyboard tidak melihat perubahan; sediakan `:active`,
  `aria-pressed`, dan focus ring yang tidak hilang saat pressed.
- **Tekstur di layar AMOLED**: kertas tua terlihat kuning pekat; uji di beberapa layar atau beri
  sedikit lebih terang.
- **Logo warna kontras rendah**: jangan dipakai untuk teks; letakkan di atas bidang netral.
- **Klien minta semua elemen bertekstur**: batasi ke section hero dan footer; sisanya flat.

## Guardrail

- Jangan menghidupkan kembali GIF berulang, marquee, blink, atau cursor trail.
- Jangan memakai tekstur berat/PNG besar; satu tile halus <= ~100 KiB.
- Jangan meniru chrome OS atau kontrol sistem secara membingungkan.
- Jangan mengorbankan kontras, focus ring, atau ukuran target demi "rasa lama".

## Kriteria selesai

- [ ] Satu objek metafora; tekstur <= 8%; teks >= 4.5:1.
- [ ] Tombol punya default/hover/active/disabled yang terlihat; focus 2px.
- [ ] Maks 2 font; body >= 16px; tidak ada font hias di form.
- [ ] Tidak ada GIF/marquee/blink; reduced motion aman.
- [ ] 360px rapi; badge tidak menutupi teks.

## Sumber

Dibuka 21 Des 2026 (query: "vintage skeuomorphic ui design 1950s 1990s",
"vintage web design nostalgia textures badges", "skeuomorphism history apple usability"):

- What is skeuomorphism? (BBC) — definisi, contoh ikon objek nyata, sejarah Apple:
  https://www.bbc.com/news/magazine-22840833
- What defines 90s website design? (LogRocket) — skeuomorphism, palet, tabel, latar ubin, animasi:
  https://blog.logrocket.com/ux-design/defining-90s-web-ux
