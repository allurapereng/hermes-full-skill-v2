---
name: boring-marketing-first-screen-check
description: 'Use when auditing what an ad click sees first.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Boring marketing first screen check

## When to use

- Klien lokal (tukang, klinik, layanan darurat) menjalankan iklan yang menjanjikan "24/7" atau "same-day" dan perlu dicek apakah halaman yang dibuka iklan benar-benar menyatakannya di layar pertama ponsel.
- Perlu audit tiga halaman sekaligus: URL akhir iklan, tombol website di Google Business Profile, dan halaman yang ranking untuk "<layanan> <kota>".
- Ada kecurigaan rating ulasan bagus tapi tidak ditampilkan, nomor telepon beda antara iklan/situs/structured data, atau halaman kota kembar hasil salin-tempel.
- Bukan untuk: audit SEO teknis penuh, atau menilai brand/estetika (pakai `tastegate` / `design-spatial`).

## Alur kerja

1. Tentukan tiga target: (a) URL akhir iklan (klik berbayar paling mahal), (b) halaman dari tombol website Google Business Profile (sering homepage), (c) halaman ranking "<layanan> <kota>".
2. Ambil screenshot phone-size dan halaman penuh; render JS, bukan hanya HTML.
3. Jalankan `scripts/page_facts.py` dengan `--promise` untuk kata janji iklan, catat bila janji tidak muncul di layar pertama (atau tidak muncul sama sekali).
4. Bandingkan angka: nomor telepon di situs vs iklan vs JSON-LD; rating di JSON-LD vs yang terlihat; harga di FAQ terstruktur vs teks.
5. Klasifikasikan temuan sebagai **pemblokir** (error/redirect, telepon tak bisa ditekan, janji hilang, tak ada cara bertindak selain menelepon pada layanan rutin) atau **penguat** (rating tersembunyi, lisensi/asuransi terkubur, headline tak menyebut layanan+kota, halaman berat).
6. Untuk layanan rutin/terjadwal, cek apakah booking bisa dilakukan tanpa telepon; untuk darurat, telepon adalah aksi utama.
7. Cek kecepatan hanya bila lambat terlihat mata: PageSpeed Insights mode mobile, LCP dan ukuran hero.
8. Laporkan temuan per halaman, urut dari pemblokir; sertakan screenshot dan CP melacak temuan.

## Perintah kunci

```bash
npx playwright install chromium   # sekali per mesin
npx playwright screenshot --viewport-size "390,664" --wait-for-timeout 3000 --timeout 45000 <url> first-screen.png
npx playwright screenshot --viewport-size "390,664" --full-page --timeout 45000 <url> full-page.png
```

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/page_facts.py <url> --promise "24/7" --promise "same-day"
# bandingkan halaman kota kembar: berapa persen teks sama setelah nama kota dibuang
python3 ${CLAUDE_SKILL_DIR}/scripts/page_facts.py https://contoh/layanan-plano \
  --town Plano --town Frisco --compare https://contoh/layanan-frisco
```

Skrip stdlib saja; exit 0 sukses, 1 bila halaman tak terbaca. Keluaran: redirect hops, status, ukuran, title, H1, tap-to-call, nomor di teks, posisi kata janji & rating, form, JSON-LD, gambar pertama + berat, widget penutup layar.

## Jebakan

- **Call tracking menukar nomor.** HTML bisa berisi satu nomor, halaman ter-render nomor lain — cek keduanya.
- **Badge rating dimuat JavaScript.** "Reviews" absen di HTML bukan bukti tidak ada; render dulu.
- **Kecocokan janji itu literal.** Iklan "same-day", halaman "fast" bukan cocok.
- **Rating hanya berguna bila membantu.** 4.8 dari 300 ulasan layak di atas lipatan; rating 4.2 dari 12 tidak.
- **Booking lebih penting untuk pekerjaan rutin**; untuk tukang darurat, telepon adalah aksi.
- **Kecepatan hanya diperbaiki bila lambat hingga terlihat.** Jalankan PageSpeed Insights mobile; desktop score tidak relevan.
- **Harga karangan**: rentang harga di FAQ terstruktur atau teks yang bukan harga sebenarnya.
- **Data ulasan hardcoded**: rating sempurna yang dipanggang di structured data.
- **Link lama 404** dari profil Google, iklan, atau situs lain; iklan yang membuka error mematikan panggilan sebelum terjadi.
- **Gambar hero multi-megabyte**: foto ukuran desktop dikirim ke setiap ponsel.
- **Halaman kota duplikat**: satu halaman dengan nama kota ditukar; gunakan `--compare` untuk membuktikannya.
- **Nomor tidak cocok** antara situs, iklan, dan structured data — tambang kepercayaan terbesar.
- Jangan menyimpulkan "rating tidak ada" tanpa cek render; jangan menyimpulkan "cepat" dari skor desktop.

## Verifikasi

- Jalankan `scripts/page_facts.py` pada satu URL contoh; exit 0 dan keluaran nyata (status, title, H1, tap-to-call).
- Bandingkan screenshot `390x664` dengan keluaran `page_facts`: janji/rating/nomor yang dilaporkan cocok dengan yang terlihat.
- Ulangi dengan `--compare` dua halaman kota: persentase kemiripan >90% menandakan duplikat.
- Uji satu URL yang salah (404) — skrip harus exit 1, bukan melaporkan fakta kosong sebagai sukses.

## Sumber

- https://pagespeed.web.dev/
- https://adstransparency.google.com/
- https://web.dev/articles/lcp
- https://support.google.com/business/answer/3038177
