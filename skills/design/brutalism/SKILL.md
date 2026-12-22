---
name: brutalism
description: 'Use when raw structure should beat polish on purpose.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, brutalism, typography, raw, css, web]
triggers: ["brutalist web", "raw html aesthetic", "anti-design", "halaman sengaja kasar"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Brutalism — struktur terbuka, tanpa polesan

Brutalism menampilkan cara halaman dibuat: grid terlihat, tipe default/monospace, border hitam
tebal, radius 0, bayangan nol, tautan biru bergaris bawah. Ini sikap "content first", bukan izin
mengabaikan keterbacaan.

## When to use

- Situs studio, arsip, dokumentasi teknis, manifesto, atau brand yang ingin terlihat jujur/independen.
- Brief minta "raw", "tanpa dekorasi", "seperti wireframe yang jadi", atau "neo-brutalist tanpa mainan".
- Prototipe cepat yang harus lolos pemeriksaan struktur dan performa, bukan galeri.

Bukan untuk: UI aplikasi yang butuh keadaan hover lembut dan kartu berbayangan (`material`,
`flat`); brand tenang/premium (`minimal`, `premium`); neo-brutalism warna cerah dengan bayangan
offset keras (`neobrutalism`).

## Aturan inti (ambang, bukan selera)

1. **Border**: `2px solid` hitam/ink untuk kontrol, kartu, tabel; `border-radius: 0`; `box-shadow: none`.
2. **Tipe**: monospace atau `system-ui, Arial`; ukuran body >= 16px (mono terbaca lebih lambat di
   bawah itu); `line-height: 1.45`; heading uppercase, `letter-spacing: -0.02em`, bobot 700.
3. **Link**: biru default `#0000ee` + `text-decoration: underline`; jangan hapus garis bawah.
4. **Hover**: inversi keras (latar ink, teks bg), tanpa transisi/easing. Fokus: `outline: 3px solid`
   + `outline-offset: 2px` — tetap terlihat di atas inversi.
5. **Ritme**: margin body `8px` (jangan reset ke 0); jarak heading 1.5rem atas / 0.5rem bawah;
   grid terlihat boleh, tapi baris teks tetap <= 75ch.
6. **Kontras**: teks >= 4.5:1, border/ikon >= 3:1; jangan pakai abu-abu tipis untuk "tekstur".
7. **Struktur**: urutan heading benar, tabel pakai `<th>`/`<caption>`, tombol `<button>` bukan `<div>`.

## Langkah kerja

1. Tulis isi dan hierarkinya dulu; brutalism tidak menutupi konten yang kosong.
2. Pasang token: `--bg`, `--ink`, `--link`, `--rule`; tanpa token warna dekoratif.
3. Terapkan border 2px, radius 0, shadow none pada semua kontrol dan wadah.
4. Set font body minimal 16px, line-height 1.45, lebar baris 70ch; heading uppercase.
5. Tambahkan hover inversi + focus-visible 3px; uji Tab dari awal sampai akhir.
6. Uji 360px: tabel lebar pakai `overflow-x: auto` pada pembungkus, bukan font mengecil.

## Contoh

```css
:root { --bg:#fff; --ink:#000; --link:#0000ee; --rule:2px solid var(--ink); }
body {
  background: var(--bg); color: var(--ink);
  font-family: ui-monospace, "SF Mono", "Courier New", monospace;
  font-size: 1rem; line-height: 1.45; margin: 8px;
}
h1,h2,h3 { text-transform: uppercase; font-weight: 700; letter-spacing: -.02em; margin: 1.5rem 0 .5rem; }
a { color: var(--link); text-decoration: underline; }
button, input, select, textarea, .card, table {
  border: var(--rule); border-radius: 0; box-shadow: none;
  background: var(--bg); color: var(--ink); font: inherit;
}
button:hover, a:hover { background: var(--ink); color: var(--bg); }
:focus-visible { outline: 3px solid var(--ink); outline-offset: 2px; }
table { border-collapse: collapse; width: 100%; }
th, td { border: 1px solid var(--ink); padding: .5rem .75rem; text-align: left; }
```

## Edge cases

- **Tabel lebar di ponsel**: bungkus `div[role=region][tabindex=0]` + `overflow-x:auto`; beri nama
  aksesibel, jangan sekadar menyembunyikan kolom.
- **Tombol di atas latar hitam**: inversi hover membuat tombol menyatu; pakai outline 2px atau ubah
  arah inversi di section gelap.
- **Brand punya warna aksen**: boleh 1 warna untuk link/peringatan, sisanya tetap ink/bg.
- **Cetak**: border 2px dan uppercase aman untuk print; pastikan `print-color-adjust: exact` tidak
  dipakai untuk latar besar (boros tinta).
- **Klien minta "agak rapi"**: jangan tambah radius/shadow setengah-setengah; pindah ke `neobrutalism`
  atau `flat` agar bahasanya konsisten.

## Guardrail

- Jangan memakai brutalism untuk aplikasi transaksional padat (form panjang, tabel keuangan) tanpa
  pengujian keterbacaan.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan reset margin body ke 0 lalu memanggilnya minimal.
- Jangan menambah animasi; kalau ada, hormati `prefers-reduced-motion`.

## Kriteria selesai

- [ ] Semua kontrol border 2px, radius 0, shadow none; link biru bergaris bawah.
- [ ] Body >= 16px, line-height >= 1.45, baris <= 75ch.
- [ ] Hover inversi dan focus 3px terlihat; Tab mengikuti urutan visual.
- [ ] 360px tanpa teks mengecil; tabel lebar punya region scroll.
- [ ] Kontras teks >= 4.5:1; tidak ada abu-abu dekoratif di teks.

## Sumber

Dibuka 21 Des 2026 (query: "web brutalism design principles", "brutalist website css typography",
"brutalism website usability accessibility critique"):

- Brutalist design: raw layouts and how to use them — asal béton brut, struktur terbuka, neobrutalism:
  https://gradiently.design/guide/brutalist-design
- Brutalist Web Design: CSS Recipe — token, border 2px, radius 0, link `#0000ee`, focus 3px:
  https://superdesign.dev/styles/brutalism
- Manifes yang dirujuk sumber di atas (tidak dibuka): https://brutalist-web.design
