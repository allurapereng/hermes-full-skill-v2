---
name: ant
description: 'Use when Ant-style data-dense admin tables and forms.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, ant, enterprise, table, form, css]
triggers: ["Ant Design", "admin dashboard", "data table", "form validation", "empty state"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Ant — tabel dan formulir padat untuk kerja delapan jam

Ant adalah bahasa visual aplikasi kerja: kanvas abu terang, panel putih, satu aksi utama biru
(`#1677ff`), dan tabel yang bisa dibaca berjam-jam. Kepadatannya disengaja; yang membuatnya tetap
terbaca adalah aturan yang konsisten, bukan ruang kosong.

## When to use

- Dashboard admin, back-office, atau tool internal dengan tabel, filter, dan formulir panjang.
- Brief menyebut "seperti Ant Design", "admin panel", "data padat", "CRUD", atau "sistem internal".
- Pengguna menghabiskan satu shift penuh di layar itu dan butuh membandingkan banyak baris.
- Daftar punya status kosong, loading, error, dan pagination yang harus konsisten di semua halaman.

Bukan untuk: landing page pemasaran dengan headline raksasa (`bold`, `dramatic`); dashboard konsumen
yang mengutamakan whitespace (`clean`, `minimal`); konsol gelap bergaya awan (`enterprise`); antarmuka
bercerita atau bergambar karakter (`fiction`, `friendly`).

## Aturan inti (ambang, bukan selera)

1. **Grid 4/8/12/16/24/32** dan skala tipe **12/14/16/20/24/32**; semua padding, gap, dan tinggi kontrol
   memakai salah satu nilai itu. Jangan angka di antaranya.
2. **Satu tinggi kontrol**: input, select, tombol, dan date picker dalam satu baris tingginya sama
   (default 32px, kecil 24px, besar 40px).
3. **Densitas tabel tiga tingkat**: `large` 48px, `medium` 40px (default), `small` 32px hanya di
   dalam modal atau panel samping. Header, toolbar, dan pagination harus setinggi baris yang sama.
4. **Perilaku tabel wajib**: klik header mengurutkan naik/turun; checkbox untuk pilih banyak,
   radio untuk pilih satu; pagination di bawah; kontrol "baris per halaman" muncul saat > 50 baris
   dan kembali ke halaman 1 setelah filter berubah. Untuk ribuan baris pakai virtual scroll.
5. **Sel kosong pakai `-`**, bukan kosong atau "N/A". Teks kolom waktu, status, dan aksi harus
   satu baris (jangan membungkus).
6. **Empty state menyebut alasan spesifik** dan menyediakan satu tombol aksi; untuk proses panjang
   tambahkan modul panduan langkah. "Tidak ada data" saja tidak cukup.
7. **Kontras**: teks body ≥ 4.5:1, teks besar ≥ 3:1, border input ≥ 3:1 terhadap latar.
8. **Satu aksi primer biru** per layar; aksi sekunder memakai outline atau teks, bahaya memakai merah.

## Langkah kerja

1. Tetapkan token dulu: warna (`primary #1677ff`, netral, success, warning, danger), radius 4/8,
   spacing 4–32, dan tinggi kontrol.
2. Susun kerangka: header + sider navigasi, area konten dengan toolbar di atas tabel.
3. Bangun tabel: kolom angka rata kanan, teks rata kiri, status memakai badge, aksi ≤ 3 sebagai
   ikon atau menu overflow.
4. Tambahkan state: loading skeleton, empty dengan alasan + CTA, error dengan cara pulih.
5. Pasang formulir: label di atas, tanda wajib berupa bintang merah, pesan validasi di bawah field
   dan di ringkasan atas bila > 3 error, tombol submit di kanan bawah.
6. Uji: keyboard Tab menyentuh semua kontrol, fokus terlihat, zoom 200%, lebar 1280 dan 1440.

## Contoh

```css
:root {
  --ant-primary: #1677ff;
  --ant-text: #111827;        /* di atas #fff: 17.7:1 */
  --ant-text-2: #4b5563;      /* di atas #fff: 7.6:1 */
  --ant-border: #d9d9d9;
  --ant-bg: #f5f5f5;          /* kanvas abu, panel putih */
  --row-h: 40px;
  --radius: 6px;
}
.toolbar { display: flex; gap: 8px; height: var(--row-h); align-items: center; }
table.ant { width: 100%; border-collapse: collapse; font-size: 14px; line-height: 22px; }
table.ant th { height: 40px; text-align: left; font-weight: 600; border-bottom: 1px solid var(--ant-border); }
table.ant td { height: var(--row-h); padding: 0 12px; border-bottom: 1px solid #f0f0f0; }
table.ant td.num, table.ant th.num { text-align: right; font-variant-numeric: tabular-nums; }
table.ant tbody tr:hover { background: #fafafa; }
:where(button, input, select, a):focus-visible { outline: 2px solid var(--ant-primary); outline-offset: 2px; }
```

```html
<!-- Empty state: alasan + satu aksi -->
<div class="empty" role="status">
  <p><strong>Belum ada invoice</strong> — filter "Lunas" tidak cocok dengan data bulan ini.</p>
  <button type="button">Hapus filter</button>
</div>
```

## Edge cases

- **Tabel 20 kolom**: jangan mengecilkan font di bawah 12px; pakai `position: sticky` untuk kolom
  pertama dan header, sisanya scroll horizontal dengan `overflow-x: auto`.
- **Label panjang**: potong dengan ellipsis dan sediakan `title` atau tooltip; jangan membungkus
  kolom status/aksi.
- **Baris kosong pada data campuran**: tampilkan `-` di sel, bukan menyembunyikan baris.
- **Filter mengubah hasil**: reset ke halaman 1; jika 0 hasil, tampilkan empty state dengan tombol
  "Hapus filter", bukan spinner.
- **Modal berisi tabel**: pakai densitas `small` 32px dan batasi 5 baris terlihat.
- **Dark mode**: turunkan primary ke `#4096ff` agar tetap ≥ 4.5:1 di atas `#141414`; jangan pakai
  bayangan untuk memisahkan lapisan, pakai border.

## Guardrail

- Jangan memakai lebih dari satu warna aksi primer; merah hanya untuk bahaya.
- Jangan membungkus teks kolom status/waktu/aksi menjadi dua baris.
- Jangan menyembunyikan kontrol pagination saat data > 50 baris.
- Jangan memakai placeholder sebagai pengganti label; label harus tetap terlihat.
- Jangan menaruh lebih dari 4 baris teks di dalam card; potong atau pindahkan ke halaman detail.
- Jangan mengandalkan warna status saja; sertakan ikon atau teks.

## Kriteria selesai

- [ ] Spacing dan tipe hanya memakai skala 4/8/12/16/24/32 dan 12/14/16/20/24/32.
- [ ] Tinggi kontrol, header tabel, toolbar, dan pagination konsisten.
- [ ] Tabel: sort, seleksi, pagination, dan virtual scroll (bila > 1000 baris) berfungsi.
- [ ] Sel kosong `-`; teks status/waktu/aksi satu baris.
- [ ] Empty state menyebut alasan + satu CTA; error state menyebut cara pulih.
- [ ] Kontras ≥ 4.5:1 dan fokus keyboard terlihat di semua kontrol.

## Sumber

Dibuka 21 Des 2026. Query: "Ant Design design system enterprise data-dense table guidelines";
"site:ant.design docs spec table empty state"; "\"Ant Design\" accessibility WCAG keyboard focus
states enterprise".

- Ant Design — Data Display (susun berdasarkan kepentingan, frekuensi, keterkaitan; tabel untuk
  perbandingan; sel kosong `-`; card maks 4 baris; carousel 3–5): https://ant.design/docs/spec/data-display
- Kraftbase — aturan tabel dari Carbon, Primer, Atlassian, Ant Design (density large/medium/small,
  baris 40px, sort toggle, pagination di bawah, >50 baris kontrol rows-per-page):
  https://www.kraftbase.com/blog/data-table-design
- Ant Design — Empty Status (sebutkan alasan spesifik, ilustrasi, modul panduan proses):
  https://ant.design/docs/spec/research-empty
