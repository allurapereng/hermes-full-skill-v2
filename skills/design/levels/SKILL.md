---
name: levels
description: 'Use when a signup or checkout leaks users before the ask.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, conversion, funnel, form, checkout, cro]
triggers: ["conversion friction", "checkout drop-off", "form field audit", "signup conversion"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Levels — buang gesekan, jangan tambah dekorasi

Levels adalah desain yang diukur dari berapa orang sampai ke langkah berikutnya. Fokusnya bukan
"lebih cantik", tetapi mengurangi beban: satu aksi per layar, field yang benar-benar dipakai, harga
yang jelas, dan kecepatan yang tidak membuat orang menyerah.

## When to use

- Halaman signup, checkout, trial, atau lead form yang conversion-nya datar atau turun.
- Brief menyebut "friction", "drop-off", "CRO", "form terlalu panjang", atau "progressive disclosure".
- Ada baseline dan event konversi yang bisa diukur per perangkat dan sumber trafik.

Bukan untuk: halaman brand yang tujuannya membangun cerita (`immersive`, `editorial`); katalog
  dengan ratusan SKU (`professional` atau `enterprise`); kampanye tanpa aksi tunggal yang jelas;
  produk yang belum punya definisi "konversi" dan metrik — selesaikan itu dulu.

## Aturan inti (ambang, bukan selera)

1. **Satu halaman, satu aksi**. CTA utama berulang setelah nilai dan setelah keberatan, tetapi hanya
   satu gaya primer yang dominan. Label menyebut hasil ("Mulai trial 14 hari"), bukan "Submit".
2. **Field minimum**: lead capture 3 field; checkout hanya yang dibutuhkan prosesor pembayaran.
   Setiap field harus punya tim yang benar-benar memakai datanya; buang yang hanya "enak disimpan".
3. **LCP <= 2.5 dtk dan INP <= 200 ms** di halaman jalur konversi, diukur dari data lapangan dan
   dipisah per perangkat. Ini ambang tindakan, bukan target aspiratif.
4. **Form yang menjaga diri**: `autocomplete` untuk email/nama/tel/alamat, `inputmode` untuk angka,
   pesan error inline di bawah field, fokus pindah ke field yang gagal, isian tidak hilang.
5. **Progressive disclosure**: pertanyaan mahal (ukuran perusahaan, telepon, anggaran) ditanyakan
   setelah komitmen atau setelah hasil pertama. Jangan menyembunyikan biaya, pajak, atau syarat.
6. **Kepercayaan di dekat aksi**: harga, batas percobaan, pembatalan, dan kontak manusia berada dalam
   satu layar dengan CTA; satu bukti spesifik lebih baik daripada lima logo tanpa konteks.
7. **Ukur per field, bukan per halaman**: catat `focused`, `completed`, `errored`, `abandoned` untuk
   setiap field; satu atau dua field biasanya penyebab drop-off.
8. **Kontras**: teks body >= 4.5:1, border field >= 3:1 terhadap latar; error tidak boleh hanya
   dibedakan dengan warna merah — beri ikon dan teks.

## Langkah kerja

1. Tetapkan event konversi dan penyebutnya; ukur baseline per perangkat dan sumber trafik.
2. Petakan friksi di 4 lapis: performa, form/interaksi, kejelasan informasi, biaya psikologis.
3. Perbaiki cacat yang jelas lebih dulu: field wajib yang tidak perlu, error yang menghapus isian,
   layout shift, script pihak ketiga yang menahan input.
4. Instrumentasi per field dengan 4 event di atas; cari field dengan `abandoned` tinggi.
5. Tulis ulang halaman: nilai di atas fold, CTA tunggal, harga/syarat terlihat, bukti spesifik.
6. A/B test hanya untuk trade-off nyata (menghapus field yang dipakai tim, mengubah urutan harga);
   jangan A/B test perbaikan cacat.

## Contoh

```html
<form action="/trial" method="post" novalidate>
  <label for="email">Email kerja</label>
  <input id="email" name="email" type="email" autocomplete="email"
         inputmode="email" aria-describedby="email-err" required>
  <p id="email-err" role="alert" hidden>Gunakan format nama@perusahaan.com</p>

  <button type="submit">Mulai trial 14 hari</button>
  <p class="terms">Kartu tidak ditagih sekarang. Batalkan kapan saja di pengaturan.</p>
</form>
```

```css
:root { --ink: #27272a; --violet: #8b5cf6; --line: #a1a1aa; }
.field input { min-height: 44px; border: 1px solid var(--line); font-size: 16px; }
.field input:focus-visible { outline: 3px solid var(--violet); outline-offset: 2px; }
.cta { background: var(--ink); color: #fff; min-height: 48px; font-size: 16px; }
.cta:hover { background: #3f3f46; }
.error { color: #b91c1c; } /* selalu bersama ikon + teks, bukan warna saja */
```

## Edge cases

- **Validasi telepon ketat**: format lokal yang tidak cocok adalah penyebab klasik; longgarkan dan
  biarkan `tel` + `inputmode="tel"`.
- **Dropdown ukuran perusahaan**: puluhan opsi memaksa pengguna memindai; pecah jadi 3-4 rentang atau
  pindahkan setelah komitmen.
- **Alamat tanpa autocomplete**: tambah `autocomplete="address-line1"` / `postal-code` dan uji keyboard.
- **Aturan password muncul setelah gagal**: tampilkan syarat sejak awal, jangan setelah submit pertama.
- **Harga baru muncul di checkout**: cantumkan biaya sejak awal; kejutan biaya adalah friksi, bukan upsell.
- **Layout shift dari banner**: beri `min-height`/`aspect-ratio` pada slot iklan atau embed.
- **Mobile keyboard**: `type="email"` membuka keyboard yang benar; hindari `type="number"` untuk kode OTP.

## Guardrail

- Jangan memakai dark pattern: pre-checked consent, biaya tersembunyi, tombol menolak yang samar,
  atau hitung mundur palsu.
- Jangan menghapus field yang wajib secara hukum/operasional demi angka; cari cara menjelaskannya.
- Jangan mengorbankan aksesibilitas (label, error, fokus) untuk "kelihatan lebih bersih".
- Jangan menyimpan data yang tidak dipakai; setiap field adalah utang privasi dan friksi.
- Jangan mengklaim kenaikan conversion tanpa baseline dan sumber data yang jelas.

## Kriteria selesai

- [ ] Satu CTA primer yang terlihat tanpa scroll dan berulang setelah keberatan utama.
- [ ] Form lead <= 3 field; checkout tidak meminta data di luar kebutuhan pembayaran.
- [ ] LCP <= 2.5 dtk dan INP <= 200 ms pada perangkat mobile nyata, bukan hanya lab.
- [ ] Semua field punya label, autocomplete, error inline, dan isian bertahan saat gagal.
- [ ] Harga, syarat pembatalan, dan kontak/manusia terlihat sebelum komitmen.
- [ ] Event per field `focused/completed/errored/abandoned` tercatat dan bisa dibaca per segmen.
- [ ] Kontras teks 4.5:1, border 3:1, error tidak color-only.

## Sumber

Dibuka 21 Des 2026 (query: "conversion centered design friction audit", "conversion rate optimization landing page friction research", "progressive disclosure checkout conversion design"):

- Conversion Friction Audit Guide — audit 4 lapis; LCP > 2.5 dtk dan INP > 200 ms sebagai ambang;
  event per field `focused/completed/errored/abandoned`; lead 3 field, checkout hanya kebutuhan
  prosesor pembayaran: https://contentmation.com/conversion/conversion-friction-audit
- Landing Page Optimization: Process, Checklist and Benchmarks — tetapkan baseline dan ukur per
  sumber trafik serta perangkat sebelum mengubah desain: https://cxl.com/blog/landing-page-optimization
- Improving Conversion by 162%: How to Overcome Value Inhibitors — friksi dan kecemasan sebagai dua
  penghambat nilai pada landing page: https://marketingexperiments.com/value-proposition/overcoming-value-inhibitors
