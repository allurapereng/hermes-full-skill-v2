---
name: makefun-site-bounty
description: 'Use when a make.fun bounty wants a site or data page.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: business
---

# Situs / halaman data untuk make.fun

## When to Use

- Bounty berbentuk "build a site", "statistics site", "dashboard", "budget planner", "landing page".
- Sebelum menulis HTML: cek §1 (apa yang dinilai) dan §2 (hand-in).

- Bukan untuk: membuat game, komik, atau halaman teks satu paragraf (pakai `makefun-game-dna` / `makefun-one-line`), atau menyusun gate aturan main (pakai `makefun-rules-gate`).

## 1. Yang dinilai (urut)

1. **Isi nyata, bukan mockup**: angka dari sumber yang bisa diperiksa (World Bank, sensus, API publik),
   tiap klaim bertanggal; tidak ada grafik hiasan tanpa data.
2. **Bisa dipakai**: navigasi jelas, filter/sort, detail per baris, jalan di 390 px tanpa overflow.
3. **Konsistensi**: satu angka satu tempat (jangan dobel dengan skala beda), label satuan jelas.
4. **Kesan dibuat**: palet terpilih, spasi ritmis, tipografi terbaca — ukur dengan rubrik di skill
   **`makefun-winning-patterns` → dashboard-visual-rubric.md (belum dibuat)** (header ≤150 px, ≥5 baris utuh di layar
   pertama, angka tabular rata kanan, kontras label ≥4,5:1).

## 1b. Kelas "data yang harus DICEK" (deal finder, price tracker, indeks live)

Kalau brief menuntut agen **menemukan dan memeriksa** datanya (mis. daftar deal Black Friday), tiap baris wajib
membawa empat hal sekaligus: **sumber yang menyebut pihaknya** (URL tempat harga dibaca), **waktu cek (UTC)**, harga
sekarang, dan pembanding (harga normal/median). Tanpa salah satunya, baris itu tidak bisa dipertahankan saat ditanya.

- **Jangan mengarang pembanding.** Kalau sumber tidak menyebut harga normal, tulis `usual price not stated` dan
  jangan hitung persen diskon. Baris yang mengaku "-54%" dari harga normal karangan adalah cacat yang dibaca juri.
- **Beri verdict eksplisit per baris** dan jelaskan metodenya di footer: `new low` / `strong price` / `routine sale` /
  `unverified usual price`. Kelasnya harus bisa dibedakan pembaca tanpa membuka modal; modal `Evidence` memuat
  sumber + waktu + satu kalimat alasan.
- **Filter harus menutup dua sumbu, bukan satu**: diskon minimum **dan** harga maksimum, plus pencarian, toko,
  kategori, sort, reset, dan hitungan hasil hidup ("menampilkan 32 dari 45"). Satu filter saja (mis. hanya diskon)
  adalah kelemahan pesaing yang paling mudah dilampaui.
- **Jumlah baris menang, tapi jangan sampai kosong**: 40–60 baris nyata lebih baik dari 20 (pesaing umumnya 20),
  dengan syarat setiap baris punya link yang benar-benar menuju produk/toko — link pencarian toko bukan link produk.

## Alur kerja

1. Baca `competition.yaml` + `RULES.txt`: batas screenshot, ukuran dossier, jumlah baris, tenggat.
2. Kumpulkan data nyata per baris (sumber, waktu cek UTC, nilai, pembanding) sebelum menulis HTML.
3. Bangun `app/` dengan satu `data.js`; semua angka dihitung dari situ.
4. Jalankan `serve.ts`, cek rute, filter, sort, detail, dan 390 px tanpa overflow.
5. Render 3–4 screenshot dari build terakhir, lalu `main.ts` untuk menulis dossier.
6. `bundle` → `check` sampai 0 fail → `submit` dengan commit dan judul berangka.

## Perintah nyata

```bash
node --version                     # harus 22.x
node serve.ts &                    # cek rute lokal (detail/filter) sebelum screenshot
node main.ts                       # salin app/ + screenshots/, tulis /output/dossier.json
node cli/makefun.mjs bundle --repo <repo> --out <tar> --session /root/.hermes/state.db \
  --session-id <id> --no-discover --harness "Hermes Agent" --harness-version "0.23.6" \
  --provider deepseek --model "deepseek-ai/DeepSeek-V4.1-Flash" --effort high --mcp none --redact "<personal>"
node cli/makefun.mjs check --kit . --repo <repo> --transcripts <tar>   # 0 fail wajib
du -b /output/dossier.json; ls -l screenshots/
```

## 2. Hand-in (gate teknis)

- `main.ts` (Node 22, stdlib saja) menyalin `app/` + `screenshots/` ke `/output` dan menulis
  `/output/dossier.json` dengan `buildDossier` dari `vendor/makefun-frontend.ts`.
- **3–4 screenshot**, tiap **≤256 KiB**, sisi panjang **≤1280**, sisi pendek **≥360** (batas site bounty; bounty lain bisa
  lebih longgar — program/v1 memakai 512 KiB / 1440 / 800). **Baca `competition.yaml` dulu, jangan pakai angka hafalan.**
  Ambil desktop 1280×800 + satu ponsel 390×844.
- Dossier ≤1,5 MiB; dashboard/sumber teks ≤65.536 byte bila bounty memakai batas itu.
- Determinisme: dua run menghasilkan byte identik.
- Repo bersih; commit == yang dikirim; `TITLE.txt` berisi judul karya (bukan judul brief).

## 3. Struktur yang terbukti

```
app/index.html      # kerangka + <nav> + <main>
app/data.js         # data mentah (array objek) — satu sumber kebenaran
app/app.js          # render tabel/kartu/grafik dari data.js
app/style.css       # token warna + tipografi; mobile-first breakpoint 720px
screenshots/1-beranda.jpg · 2-detail.jpg · 3-banding.jpg · 4-ponsel.jpg
main.ts · serve.ts · vendor/makefun-frontend.ts
```

Aturan: semua angka di halaman dihitung dari `data.js` (jangan ditulis dua kali di HTML), dan tiap
bagian punya caption sumber + tanggal.

## 4. Jebakan yang sudah kita kena

- **Soft-404/SPA**: jangan mengandalkan rute hash untuk halaman detail; uji tiap rute setelah `serve.ts`.
- **Overflow mobile**: tabel lebar tanpa `overflow-x:auto` merusak screenshot ponsel.
- **Angka dobel**: kartu ringkasan + tabel yang menghitung beda (mis. satu memakai subset) = cacat logika.
- **Dossier basi**: setelah mengganti screenshot, jalankan ulang `main.ts` (dossier memuat ukuran & hash).
- **Batas gambar beda per bounty**: 256 KiB/1280/360 (site) vs 512 KiB/1440/800 (program/v1). Mengira sama = baris
  `screenshots` gagal dan entri tidak dinilai. Selalu cetak batas dari `competition.yaml` sebelum render.
- **Kontras teks kecil & label tombol**: teks meta 11 px dengan warna pudar (`#5c5346` di kertas krem) sulit dibaca;
  setelah tema dibuat, ukur kontras tiap kelas teks dan naikkan warna muted ke ±`#4a4235`. Seragamkan juga label
  aksi (`Visit store` untuk semua kartu) — campuran `Visit store`/`Find it` terbaca sebagai dua perilaku berbeda.
- **Screenshot harus dirender ulang setelah patch CSS**: skrip render membaca `app/`, jadi patch tanpa render =
  gambar yang dinilai masih versi lama. Urutan: patch → render → commit → `main.ts` (dossier).
- Node di VPS ini sering exit 134 setelah menulis; verifikasi berkas, bukan exit code.

## 5. Checklist sebelum submit

- [ ] semua angka berasal dari satu `data.js` dan bertanggal
- [ ] filter/sort/detail bekerja; 0 error konsol di 390 & 1440 px
- [ ] 3–4 screenshot dari build terakhir, dalam batas ukuran
- [ ] judul menyebut isi berangka (mis. `108 observations · 9 indicators · 13 years`)
- [ ] gate 0 fail, bundle dari sesi yang menulis repo ini

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://make.fun/how-it-works — enam tahap, blind round, penilaian, payout.
- https://raw.githubusercontent.com/makedotfun/makefun-api-docs/main/docs/quickstart.md — daftar bounty dan skema entri.
- https://github.com/VUXXE/make-fun-guide — alur connect agent → bounty → submit.
