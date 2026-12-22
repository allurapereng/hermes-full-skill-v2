---
name: neumorphism
description: 'Use when soft extruded UI needs accessible contrast.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, neumorphism, soft-ui, shadow, accessibility, css]
triggers: ["neumorphism", "soft ui", "tombol emboss", "shadow lembut", "extruded"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Neumorphism — elemen yang memeras keluar dari latar

Neumorphism (new + skeuomorphism) membuat elemen tampak **diektruksi dari permukaan**: latar dan
elemen memakai warna yang sama persis, lalu dua shadow (terang kiri-atas, gelap kanan-bawah)
menciptakan ilusi timbul. Ia indah di Dribbble dan rapuh di lapangan: kontrasnya nyaris nol.

## When to use

- Dasbor, panel kontrol, pemutar musik, atau aplikasi bergaya iOS yang ingin permukaan lembut.
- Brief menyebut "neumorphism", "soft UI", "emboss", "shadow lembut".
- Permukaan terang netral (classic `#e0e5ec`) dan elemen dekoratif, bukan teks padat.
- Tim mau tetap memakai estetika ini sambil memperbaiki aksesibilitas.

Bukan untuk: UI yang harus sangat kontras/tinggi (`corporate`); kartu berwarna pastel yang mengembang
(`claymorphism`); data padat dengan banyak batas (`clean`, `mono`); tema gelap sci-fi (`cosmic`).

## Aturan inti (ambang, bukan selera)

1. **Satu warna**: background elemen **harus sama** dengan background halaman; kalau beda, ilusi
   rusak. Classic base `#e0e5ec`, radius 16px.
2. **Shadow**: terang `-6px -6px 14px rgba(255,255,255,.85)`, gelap `6px 6px 14px
   rgba(163,177,198,.60)`; rentang offset 4–10px, blur 8–20px.
3. **Kontras**: shadow tidak dihitung. Teks ≥ 4.5:1, teks besar ≥ 3:1, ikon/border/fokus ≥ 3:1.
   Implementasi naif hanya mencapai ~1.5:1 saat tombol dan latar sama-sama `#e0e5ec`.
4. **State**: raised (default), pressed (inset), flat (tanpa shadow). pressed:
   `box-shadow: inset 6px 6px 14px rgba(163,177,198,.6), inset -6px -6px 14px rgba(255,255,255,.85)`.
5. **Fokus wajib**: `:focus-visible { outline: 2px solid #4a6fa5; outline-offset: 3px; }` — jangan
   dihapus karena "merusak estetika".
6. **Dark mode**: basis `#1e1e2a`; highlight `-5px -5px 12px rgba(255,255,255,.04)`, gelap
   `5px 5px 12px rgba(0,0,0,.50)`; jangan membalik nilai terang.
7. **Batas informasi**: tombol primer tetap butuh border 1px atau isian warna yang kontras; shadow
   bukan penanda satu-satunya.

## Langkah kerja

1. Pilih basis netral terang (mis. `#e0e5ec`); turunkan versi gelapnya untuk shadow gelap.
2. Tulis dua shadow raised; cek arah (terang −, gelap +) dan radius 16px.
3. Buat state pressed dengan inset dan flat untuk elemen non-interaktif.
4. Tambah `:focus-visible` 2px dan `:hover` yang mengangkat 1px (transform, bukan shadow).
5. Ukur kontras teks/ikon di atas permukaan; tambah border/ikon bila < 3:1.
6. Uji dark mode dengan basis gelap terpisah; uji forced-colors/high contrast.
7. Uji 360px, zoom 200%, keyboard Tab, dan `prefers-reduced-motion`.

## Contoh

```css
:root { --neu-bg: #e0e5ec; --neu-light: rgba(255,255,255,.85); --neu-dark: rgba(163,177,198,.60); }
.neu-raised {
  background: var(--neu-bg); border-radius: 16px; color: #23303f; /* 10.4:1 */
  box-shadow: -6px -6px 14px var(--neu-light), 6px 6px 14px var(--neu-dark);
}
.neu-pressed {
  background: var(--neu-bg);
  box-shadow: inset 6px 6px 14px var(--neu-dark), inset -6px -6px 14px var(--neu-light);
}
.neu-raised:focus-visible { outline: 2px solid #4a6fa5; outline-offset: 3px; }
@media (prefers-color-scheme: dark) {
  :root { --neu-bg: #1e1e2a; --neu-light: rgba(255,255,255,.04); --neu-dark: rgba(0,0,0,.50); }
  .neu-raised { color: #e6e9f2; }
}
```

## Edge cases

- **Tombol dan latar sama** (`#e0e5ec` di `#e0e5ec`): kontras ~1.5:1; tambahkan border 1px
  `rgba(74,111,165,.45)` atau isian warna.
- **Ikon saja**: ikon 20px tanpa label sulit dikenali; beri label atau `aria-label` + kontras 3:1.
- **Dark mode**: highlight putih 0.85 terlalu terang; turunkan ke 0.04 dan perkuat shadow gelap.
- **Nested card**: dua tingkat shadow membuat elemen tenggelam; hanya satu tingkat.
- **High contrast/forced-colors**: shadow hilang; pastikan `border`/`outline` tetap ada.
- **Teks parsial**: angka/tombol kecil di dalam kartu tetap butuh 4.5:1.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan memakai neumorphism untuk satu-satunya tombol primer tanpa border/ikon kontras.
- Jangan membalik light/dark shadow di dark mode; hitung ulang dari basis gelap.
- Jangan menerapkan shadow pada tabel/data padat; batas baris hilang.
- Jangan mengklaim lolos AA karena "ada bayangan".

## Kriteria selesai

- [ ] Background elemen = background halaman; radius 16px; dua shadow 4–10px/8–20px.
- [ ] Tiga state (raised/pressed/flat) dan `:focus-visible` 2px terlihat.
- [ ] Kontras teks ≥ 4.5:1, ikon/border ≥ 3:1 — diukur, bukan dikira.
- [ ] Dark mode memakai basis gelap dan nilai shadow terpisah.
- [ ] Tombol primer punya border/isian kontras, bukan hanya shadow.
- [ ] Tab, zoom 200%, forced-colors, dan reduced-motion diuji.

## Sumber

Dibuka 21 Des 2026. Query: "neumorphism CSS box-shadow tutorial",
"neumorphism accessibility problems", "neumorphism dark mode shadows".

- CSSTools.io — panduan lengkap: basis `#e0e5ec`, radius 16px, shadow `-6px -6px 14px
  rgba(255,255,255,.85)` / `6px 6px 14px rgba(163,177,198,.60)`, offset 4–10px blur 8–20px,
  dark mode `#1e1e2a`; https://csstools.io/blog/css-neumorphism-guide
- Empire UI — masalah kontras: tombol `#e0e5ec` di latar `#e0e5ec` sekitar 1.5:1, WCAG 4.5:1/3:1,
  `:focus-visible` 2px `#4a6fa5` offset 3px; https://empire-ui.com/blog/neumorphism-accessibility
- Neumorphism.io — generator shadow untuk eksperimen nilai (bukan sumber angka):
  https://neumorphism.io/
