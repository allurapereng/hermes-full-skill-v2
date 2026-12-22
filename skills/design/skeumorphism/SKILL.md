---
name: skeumorphism
description: 'Use when real-world texture makes UI instantly familiar.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, skeumorphism, realism, texture, affordance, ui]
triggers: ["skeuomorphism", "skeumorphic", "tekstur nyata", "tombol timbul", "ikon realis"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Skeumorphism — benda nyata sebagai bahasa antarmuka

Skeumorphism meminjam benda fisik ke layar: kertas, kulit, kayu, logam, tombol bertekan, dan ikon
yang menyerupai objek aslinya. Kekuatannya **affordance**: pengguna langsung tahu apa yang bisa
ditekan. Kelemahannya biaya visual, tekstur yang menutupi kontras, dan beban gambar.

## When to use

- Aplikasi yang butuh familiaritas instan: catatan, kalender, pemutar musik, kalkulator, buku digital.
- Brief menyebut "skeuomorphism", "realistis", "tekstur", "seperti benda nyata", "retro Apple".
- Ikon/objek nyata memperjelas fungsi (tempat sampah, amplop, kamera).
- Satu komponen kunci boleh terasa fisik, sisanya tetap bersih.

Bukan untuk: UI datar minimal (`flat`/`clean`); sistem desain enterprise (`corporate`); data padat
(`mono`); tema sci-fi (`cosmic`); ketika tekstur hanya jadi hiasan tanpa fungsi.

## Aturan inti (ambang, bukan selera)

1. **Satu metafora per komponen**: kertas untuk catatan, bukan kertas + kayu + logam sekaligus.
2. **Affordance harus terlihat**: bevel/tepi + shadow + highlight; state hover/active berubah
   (turun 1–2px), bukan hanya warna.
3. **Kontras**: teks ≥ 4.5:1, ikon/border/fokus ≥ 3:1. Tekstur tidak boleh menurunkan kontras di
   bawah ambang; uji di atas area paling ramai.
4. **Tekstur**: overlay ≤ 8% opacity, pola 2–4px, `background-repeat`; jangan tekstur polos penuh
   di belakang teks panjang.
5. **Performa**: pakai gradien CSS/SVG, bukan bitmap 2× besar; gambar tekstur ≤ 100KB; jangan
   menumpuk `box-shadow` besar di banyak elemen.
6. **Aksesibilitas**: ikon dekoratif `aria-hidden="true"`, ikon fungsional punya nama; fokus
   `:focus-visible` 2px; target ≥ 24×24 CSS px (WCAG 2.5.8).
7. **Konsistensi**: satu sumber cahaya (atas-kiri), satu radius, satu palet material.

## Langkah kerja

1. Pilih dunia fisik: kertas, logam, atau kulit. Tentukan material per peran (latar, tombol, kartu).
2. Bangun permukaan dengan CSS: `linear-gradient` untuk highlight, `box-shadow` untuk kedalaman,
   `border` 1px untuk tepi.
3. Tambah tekstur halus (opsional) ≤ 8%; uji teks di atasnya.
4. Definisikan state: default, hover (naik 1px), active (in-set 2px), disabled (redup, tanpa
   highlight), focus-visible.
5. Ganti ikon-ikon yang butuh familiaritas (sampah, amplop, kamera) dengan bentuk nyata; sisanya
   tetap ikon datar agar tidak ramai.
6. Uji 360px, zoom 200%, mode gelap, forced-colors, dan pembacaan screen reader.
7. Catat setiap material sebagai token (`--paper`, `--paper-shadow`, `--paper-edge`).

## Contoh

```css
:root {
  --paper: #f6f1e3; --paper-edge: #d9cfb8; --ink: #2b2418;
  --paper-shadow: 0 1px 0 #fff inset, 0 2px 0 var(--paper-edge), 0 6px 14px rgba(0,0,0,.18);
}
.note-paper {
  background: var(--paper); color: var(--ink); /* 13.1:1 */
  border: 1px solid var(--paper-edge); border-radius: 3px;
  box-shadow: var(--paper-shadow);
}
.note-paper::before { /* garis kertas halus, bukan bitmap */
  content: ""; position: absolute; inset: 0; pointer-events: none; opacity: .06;
  background: repeating-linear-gradient(180deg, transparent 0 27px, #6b5b3e 27px 28px);
}
.btn-skeu {
  background: linear-gradient(#fdfdfd, #d9d9d9); color: #1b1b1b;
  border: 1px solid #a8a8a8; border-radius: 8px;
  box-shadow: 0 1px 0 #fff inset, 0 2px 0 #9e9e9e, 0 4px 8px rgba(0,0,0,.2);
}
.btn-skeu:active { transform: translateY(2px); box-shadow: 0 2px 4px rgba(0,0,0,.2) inset; }
.btn-skeu:focus-visible { outline: 2px solid #1a5fb4; outline-offset: 3px; }
```

## Edge cases

- **Teks di atas tekstur**: pola garis/kayu menurunkan kontras; kurangi opacity atau beri panel solid.
- **Ikon fungsional** (tempat sampah): tetap beri label/`aria-label`; bentuk realistis tidak
  menjelaskan operasi destruktif.
- **Dark mode**: kertas krem di tema gelap terlihat seperti kotak lampu; sediakan material gelap
  (kulit hitam, logam) dan hitung ulang shadow.
- **Retina**: tekstur bitmap 1× terlihat kabur; pakai SVG/CSS atau sediakan 2×.
- **Forced-colors**: gradien dan shadow hilang; border/outline harus tetap memberi batas.
- **Zoom 200%**: bevel 2px bisa menutupi teks; pastikan padding cukup.

## Guardrail

- Jangan memakai tekstur sebagai pengganti kontras; teks tetap 4.5:1.
- Jangan mencampur 3 material dan 2 sumber cahaya; hasilnya "template 2010".
- Jangan membuat tombol yang tidak terlihat bisa diklik hanya karena bayangan tipis.
- Jangan menaruh tekstur kayu di belakang tabel data atau form panjang.
- Jangan memakai ikon realistis untuk aksi berbahaya tanpa konfirmasi/label jelas.

## Kriteria selesai

- [ ] Satu material per peran; satu sumber cahaya (atas-kiri).
- [ ] State hover/active/disabled/focus terlihat jelas; active turun 1–2px.
- [ ] Kontras teks ≥ 4.5:1, ikon ≥ 3:1; diuji di area bertekstur.
- [ ] Tekstur ≤ 8%; aset ≤ 100KB; tidak memakai bitmap besar.
- [ ] Ikon dekoratif `aria-hidden`; ikon fungsional berlabel; target ≥ 24px.
- [ ] Uji dark mode, forced-colors, zoom 200%, dan screen reader.

## Sumber

Dibuka 21 Des 2026. Query: "skeuomorphism UI design return", "skeuomorphic design accessibility",
"skeuomorphism vs flat design usability".

- Justinmind — prinsip skeuomorphism: tekstur dan bentuk untuk membuat interaksi terasa alami;
  ikon buku/rak buku yang familiar; https://www.justinmind.com/ui-design/skeuomorphic
- LogRocket — contoh ikon tempat sampah/kamera/amplop, tekstur realistis, dan perpindahan ke flat
  design saat iOS 7 (2013); https://blog.logrocket.com/ux-design/skeuomorphism-ux-design-examples/
- NN/g — flat design dan masalah keterbacaan sinyal (signifier) pada elemen yang bisa diklik;
  relevan sebagai alasan mempertahankan affordance realistis:
  https://www.nngroup.com/articles/flat-design/
