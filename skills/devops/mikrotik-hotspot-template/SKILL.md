---
name: mikrotik-hotspot-template
description: 'Use when modernizing a MikroTik hotspot HTML template.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [mikrotik, hotspot, html, template, bootstrap, mobile, novnc]
triggers:
  - "zip template hotspot RouterOS minta versi mobile lebih ringan"
  - "template masih memuat Bootstrap + jQuery + font ikon"
  - "perlu memangkas bobot halaman login hotspot"
dependencies:
  - python3 (render_template_uji.py, purge_bootstrap_css.py)
  - zip/unzip
  - browser headless untuk ukur (CDP/Playwright)
  - templates/anaz-mini.js
metadata:
  hermes:
    category: devops
---

# Template Hotspot MikroTik — mobile modern, ringan, tombol cerah

## When to Use

- Operator mengirim **zip template hotspot** (login.html, alogin, status, logout, error/ex*,
  paket, rumah, faq, support, aktivasi, redirect, rlogin, radvert) dan minta tampilan **versi mobile**
  yang lebih responsif, lebih ringan, lebih berwarna/keren, tombol lebih modern.
- Perlu memangkas template yang masih memuat Bootstrap + jQuery + font ikon.
- **Deliverable-nya ZIP** yang dikirim ke chat, siap diunggah ke folder hotspot router — bukan
  tempelan kode di chat dan bukan tarball kerja.

Untuk panel monitoring operator (bukan halaman pelanggan) pakai `mikrotik-monitoring-panel`.

Bukan untuk: panel monitoring operator (`mikrotik-monitoring-panel`), operasi PPPoE/hotspot di router (`mikrotik-netops`), atau mengubah profil QoS (`mikrotik-isp-tuning`).

## Langkah kerja

1. Ekstrak zip ke dua folder: `_asli/` (sumber) dan `_kerja/`. Hitung bobot per halaman sebelum disentuh.
2. Render penanda `$(if/else/endif)` + variabel MikroTik dengan `scripts/render_template_uji.py` ke `_uji/`.
3. Ganti Bootstrap/jQuery dengan `scripts/purge_bootstrap_css.py` + `templates/anaz-mini.js` (salin ke `js/`).
4. Perbaiki referensi rusak (`js/md5.js` CHAP, font glyphicons) di `_kerja/`.
5. Sajikan `_asli/` dan `_kerja/` di dua port (8131/8132) lalu ukur 390 px: overflow, tinggi tombol, warna.
6. Zip hasil + `_asli/` + README unggah; laporkan angka hemat bobot.

## Perintah

```bash
python3 scripts/render_template_uji.py _kerja _uji
python3 -m http.server 8131 --bind 127.0.0.1
python3 -m http.server 8132 --bind 127.0.0.1
# router:
# /ip/hotspot/profile/set hsprof1 html-directory-override=flash/hs-custom
# /ip/hotspot/reset-html hotspot1
```

## Membuktikan "tampilan tidak berubah" (bukan klaim)

- Sajikan **dua** folder bersamaan — asli (`_uji` dari zip asli) dan versi ringan — di dua port
  (`python3 -m http.server 8131/8132 --bind 127.0.0.1`, `background=true`), lalu bandingkan
  `getBoundingClientRect()` + `getComputedStyle` elemen kunci (navbar, brand, well, panel, panel-heading,
  btn, form-control, table, the-price, container) di viewport 390 px. Bukti yang dilaporkan: Δx/Δy/Δw/Δh
  per elemen + `warna_sama` (backgroundColor & backgroundImage). Hasil acuan: hampir semua Δ = 0 px,
  warna identik, hanya Δh beberapa piksel pada `well`/`btn` akibat tabel yang kini bisa digeser.
- Pastikan juga `document.fonts.check('16px "Glyphicons Halflings"')` bernilai true **dan** Δw elemen
  bertombol-ikon = 0 (kalau font gagal, lebar pasti berubah — itulah deteksi "ikon jadi kotak").

## Jebakan tambahan (mode ringan)

- **`@font-face` glyphicons ASLI wajib dibuang** dari CSS hasil purge. Kalau tidak, ia menimpa font subset
  (berkas aslinya sudah tidak disertakan) → ikon berisiko tampil sebagai kotak, walau `fontDimuat` masih
  bisa true. Saring baris aturan yang memuat `glyphicons-halflings-regular`.
- **Minify aman**: buang komentar, indentasi/baris, spasi di sekitar `{ }`, dan `;}`. **JANGAN** menghapus
  spasi di sekitar `:` — `@media screen and (min-width:…)` bisa berubah jadi `and(` yang tidak valid.
  Verifikasi: jumlah `{` = `}` dan `grep -c "and("` = 0.
- **Referensi rusak di template asli**: `login.html` memanggil `js/md5.js` padahal `md5.js` ada di akar —
  artinya login CHAP bisa gagal 404. Salin `md5.js` ke `js/md5.js` (tidak mengubah HTML sama sekali).
- **Kredit tersamar bisa menyisipkan `<script src=jquery>` lagi** setelah didekode → jalankan pembersihan
  `<script src>` SEKALI LAGI sesudah dekode, dan pastikan `anaz-mini.js` tetap tepat satu.
- **`_asli/` di zip**: pangkas duplikat sebelum zip (buang `bootstrap.css` bila `bootstrap.min.css` ada;
  buang font `svg/woff/eot`) — tanpa itu zip bisa naik dari 411 KB ke 501 KB hanya karena cadangan.

## Preferensi operator yang sudah dipastikan

- **Mobile-first**: nyaman di 390 px, tidak ada geser mendatar di halaman mana pun.
- **Ringan & cepat**: framework dan font ikon dibuang; target < 100 KB per halaman termasuk gambar.
- **Warna & keren, tombol modern**: gradien, sudut membulat, tinggi ≥ 46 px (nyaman dijempol), ada efek tekan.
- **Jangan lebay**: "cerah" berlaku untuk tombol/latar kartu; teks yang sudah berwarna status (hijau/merah)
  tetap warna biasa — teks neon + glow pernah ditegur "terlalu terang".
- Laporkan **angka hemat bobot** (sebelum vs sesudah per halaman) — operator menilai dari angka.
- Sertakan cadangan versi lama di dalam paket + README cara unggah ke MikroTik.

## Cara unggah ke router (dari manual RouterOS)

1. Unduh folder `hotspot` dari router (WinBox/SFTP/FTP) sebagai cadangan; jangan edit di router.
2. Unggah folder baru dengan nama lain (mis. `hs-custom`); bila router punya folder `flash`, taruh di
   `flash/hs-custom` — file di luar `flash` hilang saat reboot.
3. Set profil: `/ip/hotspot/profile/set hsprof1 html-directory-override=hs-custom` (atau `flash/hs-custom`).
4. Cek `https://hotspot.lan/login`; bila direktori salah, hotspot memakai `html-directory` lama.
5. Kembalikan halaman bawaan bila rusak: `/ip/hotspot/reset-html hotspot1`.
6. `login.html` menerima parameter `username`, `password`, `dst`, `popup`; login CHAP mengirim
   `password` sebagai MD5 dari `chap-id` + password + challenge — itulah kenapa `md5.js` wajib ada.

## Verifikasi (wajib, bukan "kelihatan benar")

- Sajikan salinan uji: `python3 -m http.server <port> --bind 127.0.0.1` dijalankan `background=true`, buka
  `http://127.0.0.1:<port>/…` — **`file://` dan `http://localhost:<port>` gagal memuat**. Sesudah regenerasi
  folder uji, **matikan dan start ulang servernya** (proses memegang inode lama → halaman kosong walau `curl` 200).
- Viewport HP: `Emulation.setDeviceMetricsOverride(width=390, height=844, mobile=True)` lalu baca balik
  `window.innerWidth` (harus 390).
- Ambil bukti terukur: `document.documentElement.scrollWidth - window.innerWidth ≤ 0` (tanpa overflow) di
  SEMUA halaman; `getComputedStyle` untuk warna/tinggi tombol; klik nyata untuk menu ☰ (`none → flex`),
  modal (`none → flex`, tombol tutup ≥ 46 px), accordion (`none → block`).
- Hitung bobot halaman SEBELUM vs SESUDAH dari **zip asli operator** (html + css/js/gambar yang benar-benar
  dirujuk) dan tulis angkanya di laporan — itu bukti "lebih ringan" yang bisa dia periksa sendiri.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- Catat masukan, perintah, dan keluaran nyata (3 baris cukup) sebelum menyebut selesai.

## Pitfalls

- **`@font-face` glyphicons asli** menimpa subset → ikon kotak; saring `glyphicons-halflings-regular`.
- **Minify menghapus spasi di sekitar `:`** merusak `@media … and (…`; cek `grep -c "and("` = 0.
- **`js/md5.js` hilang** → login CHAP 404; salin dari akar.
- **`file://` tidak memuat** halaman uji; pakai HTTP server dan restart setelah regenerasi.
- **Server http.server memegang inode lama** → halaman kosong walau `curl` 200; restart.
- **`_asli/` menggandakan bobot zip**; pangkas duplikat sebelum zip.
- **Template MikroTik memakai variabel `$(…)`**; editor HTML bisa menghapusnya — edit dengan editor teks.
- **`flash/`**: file di luar folder flash hilang saat reboot router.

## Guardrail

- Jangan mengubah markup yang memuat variabel `$(…)` atau parameter form (`username`, `password`, `dst`, `popup`) — itu fungsional, bukan kosmetik.
- Jangan mengirim ZIP tanpa `_asli/` + README unggah; operator butuh jalan kembali.
- Jangan menyatakan "tampilan sama" tanpa Δx/Δy/Δw/Δh dan `warna_sama` terukur.
- Jangan mengecilkan teks status berwarna menjadi neon/glow; operator pernah menolak itu.

## Detail references

- `references/penanda-mikrotik-per-halaman.md` — penanda `$(…)`, form login/CHAP, dan fungsi JS per halaman
  yang wajib dipertahankan saat merombak tampilan.
- `references/prosedur.md` — Prosedur
- `references/dua-mode-yang-mungkin-diminta-tanyakan-lewat.md` — Dua mode yang mungkin diminta (tanyakan lewat hasil kerja, bukan lewat pertanyaan)
- `references/jebakan-yang-sudah-memakan-waktu.md` — Jebakan yang sudah memakan waktu
- `scripts/render_template_uji.py` — render penanda `$(if/else/endif)` + variabel MikroTik dengan nilai contoh
  ke folder `_uji` (parser tumpukan) supaya halaman bisa diperiksa di browser biasa tanpa router.
- `scripts/purge_bootstrap_css.py` — bikin `css/bootstrap-lite.css` dari `bootstrap.css` ASLI (purge aturan +
  subset font ikon + blok perilaku mobile). Ini inti mode RINGAN: tampilan/warna tidak berubah, bobot turun ~80%.
- `templates/anaz-mini.js` — pengganti jQuery+Bootstrap (~6 KB): collapse (navbar + accordion), modal + backdrop,
  carousel, tooltip/popover. Salin apa adanya ke `js/`; markup HTML tidak perlu disentuh sama sekali.

## Kriteria selesai

- [ ] `scrollWidth - innerWidth ≤ 0` di semua halaman pada 390 px.
- [ ] `{` = `}`, `grep -c "and("` = 0, `anaz-mini.js` tepat satu.
- [ ] Δx/Δy/Δw/Δh + `warna_sama` dilaporkan; font glyphicons true dan Δw ikon 0.
- [ ] Zip berisi `_kerja/`, `_asli/`, README unggah, dan angka hemat bobot per halaman.
- [ ] README menyebut `html-directory-override` / `flash/` dan `reset-html` untuk rollback.

## Sumber

- https://manual.mikrotik.com/docs/authentication-authorization-accounting/hotspot-captive-portal/hotspot-customisation — `html-directory-override`, `flash/hotspot`, `/ip/hotspot/reset-html`, parameter `login.html`, CHAP MD5.
- https://raw.githubusercontent.com/tikoci/routeros-skills/main/routeros-hotspot/references/template-variables.md — daftar variabel `$(…)` per halaman.
- https://github.com/twbs/bootstrap-sass/blob/master/assets/stylesheets/bootstrap/_glyphicons.scss — definisi `@font-face` Glyphicons Halflings yang harus disaring.
