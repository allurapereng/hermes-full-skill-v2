---
name: lingo
description: 'Use when a learning app needs bright tactile rounded UI.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, lingo, playful, learning, tactile, rounded]
triggers: ["desain ala Duolingo", "aplikasi belajar playful", "tombol tactile 3D", "UI ramah anak"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Lingo — hijau ceria, tombol yang bisa "ditekan"

Lingo adalah bahasa visual aplikasi belajar: hijau jenuh, sudut membulat, garis bawah tebal pada
tombol yang terasa bisa ditekan, dan ilustrasi karakter. Ceria bukan berarti bebas — hijau yang
dipakai sebagai teks di atas putih gagal kontras, dan tombol yang "lucu" tetap harus bisa ditemukan
dan dioperasikan.

## When to use

- Aplikasi belajar, kuis, onboarding, atau gamifikasi ringan yang perlu terasa ramah dan mudah.
- Brief menyebut "ala Duolingo", "playful", "rounded", "tombol 3D", atau "untuk anak/pemula".
- Tim punya ilustrasi/karakter dan menginginkan satu bahasa visual yang konsisten di banyak layar.

Bukan untuk: dashboard data padat (`ant`, `enterprise`); situs korporat/procurement (`professional`);
  halaman yang menuntut ketenangan (`clean`, `minimal`); aplikasi anak yang harus bebas karakter karena
  alasan merek — pilih `friendly` atau `fiction` sebagai gantinya.

## Aturan inti (ambang, bukan selera)

1. **Hijau sebagai bidang, bukan teks**. `#58CC02` hanya untuk isi tombol, band, atau highlight.
   Di atas putih ia hanya 2.09:1 — gagal 4.5:1. Teks di atas hijau pakai `#111113` (9.03:1).
2. **Biru langit juga bukan teks**. `#1CB0F6` di atas putih 2.44:1. Untuk tautan pakai `#007EB4`
   (4.52:1) atau garis bawah pada warna yang lebih gelap.
3. **Tombol tactile, bukan bayangan lembut**: radius 12px, tinggi minimal 50px, border bawah 2px
   warna hijau lebih gelap (mis. `#46A302`), lalu `:active { transform: translateY(2px); border-bottom-width: 0 }`.
4. **Satu bahasa bentuk**: sebagian besar sudut 12px, garis tepi 2px. Jangan menambah blob 32px,
   kartu kaca, atau bayangan blur; itu bahasa lain.
5. **Tipe**: Nunito, display 800-900, body 500. Body 17px/1.4, tombol 15px 700 uppercase dengan
   tracking 0.8px — hanya untuk tombol/label pendek, bukan paragraf.
6. **Warna sebagai umpan balik** selalu berpasangan dengan ikon/teks: salah = ikon silang + "Coba lagi",
   benar = ikon centang + "Benar". Jangan hanya merah/hijau.
7. **Satu angka utama per layar**: progres, streak, atau skor — pilih satu; angka lain jadi sekunder.
8. **Kontras**: body >= 4.5:1, ikon/garis >= 3:1; di dark mode (`#0D110C`) hijau `#58CC02` 9.12:1,
   tetapi jangan membalik kartu putih menjadi abu-abu tanpa cek ulang.

## Langkah kerja

1. Pilih 1 warna aksi (hijau) + 1 aksen (biru) + 1 warna peringatan (kuning/amber); sisanya netral.
2. Definisikan token: radius 12px, border 2px, edge 2px, tinggi kontrol 50px, target sentuh 44px.
3. Bangun komponen inti: tombol primer/sekunder, kartu latihan, bilah progres, umpan balik benar/salah.
4. Pilih satu set ilustrasi/karakter; tandai dekorasi `aria-hidden` dan beri alt yang bermakna bila
   ilustrasi membawa informasi.
5. Cek setiap pasangan warna dengan kalkulator kontras; perbaiki pasangan yang < 4.5:1 untuk teks.
6. Uji keyboard (Tab + Enter/Space), screen reader untuk umpan balik, dan 320px tanpa scroll horizontal.
7. Uji `prefers-reduced-motion`: matikan animasi lompatan/konfeti; tampilkan state akhir.

## Contoh

```css
:root {
  --green: #58cc02;
  --green-edge: #46a302;
  --green-ink: #111113;
  --sky: #1cb0f6;
  --sky-link: #007eb4;
  --ink: #3c3c3c;
  --radius: 12px;
}
.btn {
  font: 700 15px/1 Nunito, sans-serif; letter-spacing: .8px; text-transform: uppercase;
  min-height: 50px; padding: 0 24px; border: 0; border-radius: var(--radius);
  background: var(--green); color: var(--green-ink); border-bottom: 2px solid var(--green-edge);
}
.btn:active { transform: translateY(2px); border-bottom-width: 0; }
.btn:focus-visible { outline: 3px solid #1cb0f6; outline-offset: 2px; }
a { color: var(--sky-link); text-decoration: underline; text-underline-offset: 2px; }
```

```html
<button class="btn" type="button">Periksa jawaban</button>
```

## Edge cases

- **Kuning di atas putih**: `#FFC800` hanya 1.55:1; jangan dipakai untuk teks atau ikon tipis — pakai
  sebagai isi badge dengan teks gelap.
- **Teks putih di atas hijau**: 2.09:1; selalu teks gelap di atas hijau terang.
- **Label panjang**: tombol uppercase dengan tracking bisa meluber; batasi 2-3 kata atau turunkan
  ukuran tanpa menghapus uppercase hanya untuk kalimat panjang.
- **Ilustrasi menutupi teks**: di layar 320px, susun ulang jadi tumpukan vertikal; jangan `position:absolute`
  pada karakter dekoratif yang bisa menimpa pertanyaan.
- **Umpan balik warna buta**: tambahkan ikon, pola, dan teks; merah/hijau saja tidak cukup.
- **Mode gelap**: permukaan `#0D110C`, teks `#F5F5F7` 17.49:1; jaga tombol hijau tetap dengan teks gelap.
- **Animasi berulang**: konfeti/streak dibatasi 2-3 putaran dan mati saat `prefers-reduced-motion`.

## Guardrail

- Jangan memakai lebih dari 2 aksen terang; warna ketiga membuat hierarki hilang.
- Jangan memakai bayangan blur atau gradien sebagai pengganti border bawah 2px.
- Jangan menandai jawaban salah hanya dengan warna; selalu ada ikon + teks + kesempatan memperbaiki.
- Jangan memakai bahasa kekanak-kanakan berlebihan pada audiens dewasa; "ceria" bukan "merendahkan".
- Jangan mengorbankan target sentuh 44px atau label yang jelas demi bentuk lucu.

## Kriteria selesai

- [ ] Semua teks >= 4.5:1 dan ikon/tepi >= 3:1; tidak ada hijau sebagai teks di atas putih.
- [ ] Tombol punya state hover, active (turun 2px), focus terlihat, disabled yang terbaca.
- [ ] Radius 12px, border 2px, dan edge 2px konsisten di semua komponen.
- [ ] Umpan balik benar/salah punya ikon + teks, bukan hanya warna.
- [ ] Keyboard dan screen reader membaca umpan balik; target sentuh >= 44px.
- [ ] 320px/768px/1280px tanpa overflow; `prefers-reduced-motion` mematikan animasi.
- [ ] Hanya satu angka utama yang menonjol per layar.

## Sumber

Dibuka 21 Des 2026 (query: "Duolingo design system colors typography", "playful learning app UI tactile 3D button border", "Duolingo accessibility contrast colorblind palette"):

- Duolingo DESIGN.md — hijau `#58CC02`, biru `#1CB0F6`, sudut 12px, edge 2px, tombol uppercase 15px
  dengan tracking 0.8px dan tinggi 50px: https://getappdesign.md/designs/duolingo
- Duolingo SEO & WCAG audit — 4 dari 9 pasangan warna lolos AA; `#58CC02` di atas putih 2.09:1,
  `#1CB0F6` di atas putih 2.44:1, `#111113` di atas `#58CC02` 9.03:1:
  https://suiteanvil.com/audit/duolingo.com
- Duolingo colors: hex codes and palette — verifikasi hex dan pasangan permukaan/teks:
  https://getcolors.so/brand-colors/duolingo
