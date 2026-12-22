---
name: web-visual-elite
description: "Use when a reference image must become a better site."
version: 2.0.0
author: Hermes Agent
license: MIT
tags: [web-design, visual, landing-page, screenshot, wcag]
triggers:
  - "ada gambar referensi yang harus diubah menjadi situs lebih baik"
  - "butuh halaman produk yang terasa mahal, bukan template generik"
  - "ingin menaikkan kualitas visual halaman dari screenshot pembanding"
  - "perlu audit kontras/overflow sebelum menyerahkan halaman"
dependencies: [python3, playwright]
metadata:
  hermes:
    category: web-development
    tags: [web-design, visual, audit]
    related_skills: [hx-web-audit-aksesibilitas, web-build-ship, hx-m-taste-arah]
---

# Web Visual Elite — dari gambar referensi ke situs yang lebih baik

## When to use

Pakai saat sebuah gambar referensi harus diubah menjadi situs yang lebih baik, bukan tiruan.

- Ada screenshot/referensi dan brief "bikin seperti ini tapi lebih bagus".
- Halaman terasa seperti template; perlu resep visual yang terbukti.
- Sebelum menyerahkan halaman: cek kontras, overflow 1440/390, error konsol.

**Bukan untuk:** menyalin bulat-bulat merek/aset pihak lain; membangun aplikasi web fungsional penuh (pakai `web-build-ship`); audit aksesibilitas menyeluruh WCAG (pakai `hx-web-audit-aksesibilitas`); memilih arah gaya dari nol tanpa referensi (pakai `hx-m-taste-arah`).

## Alur kerja

1. **Bedah referensi dulu** (vision_analyze, bukan tebakan): layout per pita + proporsi %, palet HEX per zona,
   hierarki tipografi (3 tingkat), komponen (kartu/tag/pill), efek, dan "kenapa terlihat mahal".
2. **Tulis DNA ke tabel** sebelum menulis kode — kalau tidak, hasilnya jadi template generik.
3. **Blueprint upgrade**: 3–5 tambahan yang referensi TIDAK punya (filter hidup, pencarian, dark mode,
   sumber+waktu, peta bernomor). Upgrade harus menambah fungsi, bukan menambah hiasan.
4. **Bangun statis**: `index.html` (semantic) + `style.css` (token CSS vars + grid + clamp) + `script.js`
   (data inline, tanpa fetch). Tanpa dependensi = siap deploy di Netlify/Cloudflare/GitHub Pages.
   Isi halaman diambil dari **dataset nyata yang sudah ada di repo** (mis. `gen/edisiNN.json`), bukan dikarang —
   dan tiap metrik hanya ditampilkan **satu angka** (tanpa angka kembar dengan skala berbeda).
5. **Uji headless** lalu **ukur**, jangan mengklaim: jumlah kartu, overflow di 1440 & 390, error konsol,
   kontras minimum semua node teks.
6. **Simpan** ke `/brain/hermes/web_projects/<nama>/{index.html,style.css,script.js,data.json,notes.md}`
   dan naikkan `/brain/hermes/version.txt`.

## Resep visual — pilih keluarga gaya LEBIH DULU

Ada dua keluarga yang sudah terbukti, dan memilih yang salah = pekerjaan diulang:

- **Editorial/berita** → kertas krem + serif (resep juara news di bawah).
- **Produk/brand/agen AI** (brief berbunyi "keren modern robotik", "jangan kuno", "seperti hidup", "banyak warna") →
  **gelap neon**: aurora beranimasi, judul gradien, robot SVG hidup, kartu kaca, palet cyan/violet/pink/lime.
  Resep lengkap + token + jebakan kliping lapisan dekoratif: `references/gaya-robot-ai-neon.md`.

Operator menyebut krem/serif/kolom koran **"kuno"** untuk halaman produk — jangan menawarkan gaya editorial saat
briefnya minta modern, dan jangan mengubah tata letak yang sudah ia setujui (hanya rapikan/percepat).

## Resep editorial yang terbukti (dari juara news 98,74)
```
kertas krem #F9F7F1 · kartu PUTIH #FFFFFF (kartu harus "pop" dari kertas)
tinta navy #16233D · aksen judul merah marun #9B2C2C
pills region: #2B6CB0 #C53030 #2F855A #B7791F #6B46C1 #2C7A7B (hanya untuk data/status)
serif Didone untuk tanggal (clamp 38–76px, letter-spacing -0.02em), sans untuk isi, mono tabular untuk angka
border 1px #E2E5EC, radius 10, TANPA shadow berat; pita navy penuh untuk timeline & sidebar
```

## Skala fluida dan gerak

- Ukuran huruf/spacing fluida: `clamp(min, 5cqi, max)` di dalam `container-type: inline-size`; jendela clamp
  maksimal 2,5× minimum agar teks tetap bisa di-zoom sampai 200% (WCAG 1.4.4). Fallback `vw` + `@supports`.
- Semua animasi reveal wajib punya varian `@media (prefers-reduced-motion: reduce)` yang mematikan gerakan.

## Jebakan yang sudah menggigit
- **`[object Object]`**: nilai data yang berupa objek jangan ditempel langsung ke innerHTML — pakai formatter
  (`v.n ?? Object.keys(v).length`).
- **Port uji bentrok**: server lain bisa sudah memakai port; `python -m http.server` gagal senyap.
  Cek `ss -lptn "sport = :<port>"` atau `curl <title>` sebelum menyatakan halaman siap.
- **Kontras tag/pill**: teks putih di atas emas `#B7791F` = 3,6:1 (gagal AA). Gelapkan aksen (`#8A5A06`)
  atau balik teks jadi navy.
- **`height="auto"` pada SVG** = error konsol; pakai `style="height:auto"`.
- **Ilustrasi clip-art** langsung menurunkan kesan premium: minimal dua nada (objek + bayangan blok),
  garis horizon, dan satu aksen per kartu; jangan outline tebal.
- **Efek reveal** wajib dimatikan pada `prefers-reduced-motion`, kalau tidak kartu bisa tak terlihat saat screenshot.
- **Lapisan dekoratif `position:fixed` dengan inset negatif memperlebar dokumen** dan hanya ketahuan lewat ukuran:
  klip di wadah `fixed;inset:0;overflow:hidden;contain:paint`, pindahkan `filter:blur()` ke tiap blob, tambah
  `html{overflow-x:clip}`. `body{overflow-x:hidden}` tidak menolong.
- **Halaman yang dirender dari data (`fetch` JSON) tidak boleh diklaim selesai sebelum dibuka di browser**: satu
  galat di render bisa membuat kartu nol tanpa galat server (mis. menyaring nilai `undefined`). Buka, hitung jumlah
  kartu di DOM, dan bandingkan dengan jumlah item di JSON.

## Edge case

- **Referensi gelap, brief terang (atau sebaliknya)**: tanya satu kali, lalu pilih keluarga gaya dan catat asumsi di `notes.md`.
- **Font tidak tersedia offline**: sediakan fallback stack; jangan andalkan font yang hanya ada di mesin lokal.
- **Gambar referensi buram/kecil**: ekstrak proporsi dan palet, jangan menebak detail tipografi.
- **Data JSON kosong/berubah bentuk**: render keadaan kosong yang jujur; jangan mengarang angka.
- **Viewport 390 px**: tabel lebar harus scroll horizontal, bukan mendorong layout.
- **Mode gelap sistem**: bila halaman hanya terang, set `color-scheme: light` agar kontrol form konsisten.

## Guardrail

- Semua angka dan teks berasal dari dataset nyata; jangan mengarang sumber, tanggal, atau metrik.
- Jangan mengklaim selesai bila `scripts/audit_page.py` belum exit 0 atau jumlah kartu DOM ≠ jumlah item JSON.
- Jangan mengubah tata letak yang sudah disetujui operator tanpa diminta; hanya rapikan/percepat.
- Jangan menyalin aset berhak cipta dari referensi; buat ulang dengan resep, bukan copy berkas.
- Periksa kontras setelah mengganti warna aksen; jangan hanya melihat screenshot.

## Kriteria selesai

- [ ] DNA referensi tertulis (pita, palet, tipografi, komponen) sebelum kode.
- [ ] Halaman statis tanpa dependensi; data dari dataset repo.
- [ ] `audit_page.py` exit 0: jumlah kartu cocok, tanpa overflow 1440/390, tanpa error konsol, kontras ≥4,5:1.
- [ ] Animasi mati pada `prefers-reduced-motion`.
- [ ] Tersimpan di direktori proyek dengan `notes.md` dan versi naik.

## Skrip uji siap pakai
`scripts/audit_page.py` (di dalam skill ini) — jalankan `python3 scripts/audit_page.py <url>`: cetak JSON berisi
jumlah kartu/brief/angka/pin, overflow desktop 1440 & mobile 390, error konsol, **kontras minimum** semua node
teks + 8 pelanggaran terburuk, dan dua screenshot. Exit code 1 bila ada pelanggaran → pakai sebagai gerbang,
bukan dibaca manual. Versi lain (menyertakan assert per selektor): `/root/leonardo/uji_web.py`.

## Verifikasi

- Jalankan `scripts/audit_page.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- `https://developer.chrome.com/docs/modern-web-guidance/guides/css/fluid-scaling` — `container-type: inline-size`, satuan `cqi`, `clamp()` maks ≤2,5× min, fallback `vw` + `@supports`, WCAG 1.4.4 (dibuka 2026-12-21).
- `https://web.dev/articles/prefers-reduced-motion` — varian gerak-minim dan alasan aksesibilitas (dibuka 2026-12-21).
- `https://w3.org/WAI/WCAG22/Techniques/css/C39` — teknik C39 untuk `prefers-reduced-motion` (dibuka 2026-12-21).
- `https://uxdesign.cc/visual-hierarchy-be332b615c06` — prinsip hierarki visual untuk membedah referensi (dibuka 2026-12-21).
