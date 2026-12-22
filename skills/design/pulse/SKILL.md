---
name: pulse
description: 'Use when the brand is loud, geometric, and thick-bordered.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, pulse, vibrant, geometric, neo-brutalist, motion]
triggers: ["brand energik", "tepi tebal", "geometris warna terang", "neo-brutalism"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Pulse — energik, tebal, dan terkendali

Pulse adalah bahasa visual yang berdenyut: bidak geometris besar, tepi 3-4px, bayangan keras tanpa
blur, dan warna oranye-amber di atas krem. Limelight memberi rasa poster teater, tetapi hanya punya
satu bobot; memakainya untuk teks kecil atau menebalkannya secara sintetis akan merusak bentuknya.

## When to use

- Brand event, festival, produk remaja, kampanye sosial, atau landing page yang harus terasa hidup.
- Brief menyebut "vibrant", "energik", "geometric", "tepi tebal", "neo-brutalism", atau "warna kuat".
- Konten pendek dan visual: headline, kartu program, jadwal, ajakan aksi.

Bukan untuk: halaman korporat yang butuh ketenangan (`professional`, `clean`); aplikasi data padat
  (`ant`, `enterprise`); bacaan panjang (`editorial`, `refined`); merek yang sudah punya palet lembut
  — jangan memaksakan oranye/amber.

## Aturan inti (ambang, bukan selera)

1. **Dua aksen + tinta + krem**. Contoh: oranye `#EA580B`, amber `#F59E0B`, tinta `#1C1917`, krem
   `#FFEDD5`. Jangan lebih dari tiga warna cerah; sisanya netral.
2. **Oranye bukan teks body**: `#EA580B` di atas krem hanya ~3.1:1 dan di atas putih lebih buruk.
   Oranye dan amber dipakai sebagai bidang dengan teks tinta; body memakai `#1C1917` di krem.
3. **Tepi dan bayangan**: border 3-4px solid tinta; radius 0-2px; bayangan `6px 6px 0` atau `8px 8px 0`
   tanpa blur, arah konsisten (kanan-bawah). Jangan mencampur bayangan lembut.
4. **Limelight hanya display**: satu bobot 400; ukuran minimal 28px, idealnya 40px+; hurufnya tipis
   di bagian tertentu sehingga butuh ukuran besar. Jangan `font-weight: 700` sintetis.
5. **Pasangan**: display Limelight + sans tenang (Josefin Sans, Lato, Work Sans, Raleway). Maksimal
   dua keluarga font; body 16-18px/1.5.
6. **Gerak**: tekan tombol `translate(4px, 4px)` dan bayangan mengecil ke 0; hover `translate(-2px, -2px)`
   dengan bayangan 8→10px; durasi 120-180ms; jangan berdenyut terus-menerus.
7. **Geometri**: maksimal satu bentuk dominan per section (lingkaran, bintang, garis); bentuk boleh
   terpotong tepi, tetapi tidak di belakang teks tanpa plat solid.
8. **Kontras dan fokus**: teks >= 4.5:1; fokus 3px solid tinta + offset 2px; di atas oranye gunakan
   fokus putih/amber dengan pembatas gelap agar terlihat.

## Langkah kerja

1. Pilih 2 aksen (oranye, amber) + tinta + krem; uji setiap pasangan teks/latar.
2. Tetapkan token border, radius, bayangan, dan durasi gerak.
3. Pilih pasangan font: Limelight untuk headline, sans tenang untuk body.
4. Bangun komponen: tombol, kartu program, badge, blok jadwal. Pastikan state hover/active/focus.
5. Tambahkan satu bentuk geometris per section; jangan menumpuk dekorasi.
6. Uji 360px, zoom 200%, keyboard, dan `prefers-reduced-motion`.
7. Periksa ulang: apakah ada teks oranye di krem? Pindahkan ke tinta atau jadikan bidang.

## Contoh

```css
:root {
  --orange: #ea580b;
  --amber: #f59e0b;
  --cream: #ffedd5;
  --ink: #1c1917;
  --display: "Limelight", Georgia, serif;
  --sans: "Josefin Sans", "Work Sans", sans-serif;
}
body { background: var(--cream); color: var(--ink); font: 400 17px/1.5 var(--sans); }
h1 { font: 400 clamp(2.5rem, 7vw, 5rem)/1 var(--display); text-wrap: balance; }
.btn {
  font: 600 16px/1 var(--sans); color: var(--ink); background: var(--amber);
  border: 3px solid var(--ink); border-radius: 0; padding: 16px 24px;
  box-shadow: 6px 6px 0 var(--ink); transition: transform 140ms ease, box-shadow 140ms ease;
}
.btn:hover { transform: translate(-2px, -2px); box-shadow: 8px 8px 0 var(--ink); }
.btn:active { transform: translate(4px, 4px); box-shadow: 0 0 0 var(--ink); }
.btn:focus-visible { outline: 3px solid var(--ink); outline-offset: 3px; }
@media (prefers-reduced-motion: reduce) { .btn, .btn:hover, .btn:active { transition: none; transform: none; } }
```

```html
<a class="btn" href="/daftar">Ambil tempat</a>
```

## Edge cases

- **Limelight kecil**: di bawah 28px hairlines-nya hilang; jangan dipakai untuk label atau caption.
- **Oranye sebagai teks**: gagal di krem; pakai sebagai bidang dan tinta untuk teks.
- **Amber di atas krem**: hanya ~1.9:1; jangan untuk teks — pasangkan dengan tinta.
- **Bayangan meleset**: semua elemen harus memakai arah yang sama; satu bayangan kiri-atas merusak ilusi.
- **Gerak berlebihan**: animasi hover pada semua kartu + marquee + kedip membuat halaman melelahkan;
  batasi pada elemen interaktif.
- **Teks di atas geometri**: bintang/lingkaran di belakang teks dapat menurunkan kontras; beri plat
  solid `--cream` atau pindahkan bentuk.
- **Mode gelap**: tidak ada varian resmi; jangan membalik palet tanpa menghitung ulang kontras oranye.

## Guardrail

- Jangan memakai lebih dari tiga warna cerah; satu aksen dominan saja yang boleh mengambil perhatian.
- Jangan memakai gradient, bayangan blur, atau glow lembut; bahasa ini keras dan rata.
- Jangan menebalkan Limelight secara sintetis atau memakainya untuk paragraf.
- Jangan membuat animasi loop tanpa henti pada elemen yang tidak interaktif.
- Jangan mengandalkan warna untuk status; tambahkan ikon, label, atau bentuk.

## Kriteria selesai

- [ ] Maksimal 2 aksen + tinta + krem; tidak ada teks oranye di krem.
- [ ] Border 3-4px, radius 0-2, bayangan keras satu arah.
- [ ] Limelight hanya display >= 28px, bobot asli 400; body sans tenang.
- [ ] Tombol punya hover, active, dan focus 3px yang terlihat.
- [ ] Satu bentuk geometris dominan per section; tidak menutupi teks.
- [ ] `prefers-reduced-motion` mematikan gerak; tidak ada loop tak berujung.
- [ ] 360px tanpa scroll horizontal; zoom 200% tidak memotong headline.

## Sumber

Dibuka 21 Des 2026 (query: "vibrant geometric web design thick borders", "vibrant brand identity high contrast motion graphic", "Limelight display font website design"):

- Neo Brutalism in Modern Design — 2-3 aksen vivid + hitam + putih, border 3-4px solid radius 0,
  bayangan offset 6-8px tanpa blur: https://marcfriedmanportfolio.com/blog/neo-brutalism-design-guide
- Limelight Font: Best Pairings, Weights and Free Licence — satu Regular 400, font display art deco
  kontras tinggi; pasangan Josefin Sans, Lato, Raleway, Work Sans:
  https://madegooddesigns.com/limelight-font-pairings
- Memphis Playful — referensi arah geometris-warna untuk membandingkan kepadatan bentuk:
  https://designrails.com/examples/memphis-playful
