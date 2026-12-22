---
name: tastegate
description: 'Use when a UI needs taste plus a craft gate.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Tastegate

## When to use

- Setiap build UI: landing page, situs marketing, dashboard, layar aplikasi, komponen — terutama yang harus berhenti terlihat "buatan AI".
- Redesign, polish pass, atau permintaan "bikin lebih bagus"; sebelum menyatakan frontend selesai, sebagai langkah bukti.
- Perlu gerbang otomatis yang merender halaman di lebar ponsel + desktop dan menolak "done" selama ada temuan keras.
- Bukan untuk: memilih arah brand dari nol tanpa halaman (`tastegate` tetap butuh target untuk di-gate), atau audit aksesibilitas manual menyeluruh (`hx-web-audit-aksesibilitas`).

## Alur kerja

1. **Step 1 — Read the room (2 menit, sebelum kode).** Tentukan audiens (buyer B2B, konsumen melek desain, publik sektor) dan tulis satu **direction line** + satu **signature detail** yang akan diingat. Bila brief mengunci font/warna/era, brief menang.
2. **Step 2 — Build on the craft floor.** Penuhi mekanika wajib:
   - **States**: hover, focus-visible, active, disabled, loading, empty, error untuk setiap kontrol yang memilikinya; style juga bagian browser (selection, focus ring, scrollbar, caret).
   - **Motion**: satu momen terarah, eased out, dari default yang sudah terlihat; hormati `prefers-reduced-motion`.
   - **Phone first**: setiap blok multi-kolom mendeklarasikan bentuknya di bawah 768px; tap target ≥44px; tidak ada scroll menyamping.
   - Ikon SVG asli satu ketebalan stroke (bukan emoji); copy memakai kata produk sendiri (tanpa lorem/"Acme"/"John Doe"/"Unlock the power of").
3. **Step 3 — Run the gate.** Render nyata lebar ponsel + desktop; baca `report.json`; perbaiki semua temuan gagal dalam satu batch lalu ulangi gate.
4. **Step 4 — Look at it yourself.** Buka kedua screenshot setelah perubahan terakhir; gate hanya mengecek mekanika, tidak tahu halaman membosankan/off-brand/salah audiens.
5. Laporkan baris terakhir gate + path screenshot bersama hasil.

## Perintah kunci

```bash
python3 scripts/gate.py <path/to/index.html atau http://localhost:3000> --out .tastegate
# opsi: --json (laporan JSON ke stdout), --wait 1500 (ms tunggu motion tenang)
python3 scripts/gate.py . --out .tastegate --json --wait 2000
```

```bash
# prasyarat: Playwright + Chromium headless
python3 -c "import playwright; print('playwright ok')"
python3 -m playwright install chromium
python3 -m http.server 3000 --directory .   # bila perlu URL lokal
```

```bash
# bukti: lihat isi laporan + lokasi screenshot sebelum mengklaim lulus
python3 -c "import json; r=json.load(open('.tastegate/report.json')); print(r.get('summary') or r)"
ls -l .tastegate/*.png
```

## Jebakan

- **Gate memeriksa mekanika, bukan selera.** Halaman bisa lulus semua cek tapi membosankan atau salah audiens — Step 4 wajib.
- **Butuh Playwright + Chromium** dan target yang bisa dijangkau (path berkas atau server lokal); gate gagal bukan berarti halaman bagus.
- **Brief yang mengunci font/warna/era** mengalahkan craft floor; jangan "memperbaiki" ke default.
- **Jangan menyatakan selesai karena build lulus atau sekilas baca markup.**
- **Jangan membiarkan font/palette/card grid default** menentukan halaman; itu tanda mean generatif.
- **Ikon emoji** dan copy placeholder lolos dari mata tetapi melanggar craft floor.
- **Satu signature detail** cukup; menumpuk banyak trik membuat halaman ramai.
- **Perbaikan satu per satu lalu gate berulang** memperlambat; kumpulkan semua fail lalu perbaiki satu batch.
- **Screenshot tidak dibuka** = tidak ada bukti visual; selalu buka setelah perubahan terakhir.
- **Tidak menggantikan** audit aksesibilitas oleh manusia atau uji pengguna nyata.

## Verifikasi

- `scripts/gate.py` exit 0 (atau 0 kegagalan keras di `report.json`), dengan path screenshot tercetak.
- `report.json` menunjukkan kedua viewport dirender; tidak ada temuan "fail" tersisa.
- Buka screenshot ponsel + desktop: tidak ada overflow, teks terpotong, kontrol hilang, atau state yang belum bergaya.
- Uji satu halaman salah (kontras rendah / tap target kecil) — gate harus menandainya gagal, bukan lulus.

## Sumber

- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion
- https://playwright.dev/docs/screenshots
- https://web.dev/articles/cls
