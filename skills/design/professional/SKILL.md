---
name: professional
description: 'Use when a B2B page must pass procurement trust checks.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, professional, b2b, enterprise, trust, typography]
triggers: ["halaman B2B", "situs perusahaan", "trust signals", "procurement"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Professional — halaman yang lolos audit pembeli

Professional adalah halaman bisnis yang harus menjawab tiga pertanyaan pembeli dalam hitungan detik:
apakah ini sah, aman dipakai, dan akan berfungsi di organisasi kami? Estetika penting, tetapi bukti,
kejelasan harga, dan konsistensi tata letak lebih menentukan.

## When to use

- Situs perusahaan, landing B2B, halaman solusi, atau halaman harga untuk pembeli enterprise.
- Brief menyebut "professional", "corporate", "B2B", "trust", "procurement", atau "audit vendor".
- Ada pembeli yang membandingkan vendor dan butuh bukti, keamanan, serta kejelasan kontrak.

Bukan untuk: produk konsumen yang mengandalkan emosi/merek (`power`, `lingo`); katalog dengan
  ratusan SKU yang butuh filter (`enterprise` hanya jika konsol operasional); startup pre-product
  yang belum punya bukti — jangan mengarang logo atau angka.

## Aturan inti (ambang, bukan selera)

1. **Layar pertama menjawab tiga hal**: apa yang dilakukan, untuk siapa, dan bedanya. Tanpa jargon
   ("solusi inovatif") dan tanpa hero kosong.
2. **Kuning sebagai aksi, hitam sebagai tinta**: `#FECE14` hanya untuk isi CTA/highlight dengan teks
   hitam; jangan kuning sebagai teks di atas putih. CTA primer hitam-di-kuning atau kuning-di-hitam.
3. **Tipografi dua kecepatan**: halaman memakai base 16px (expressive); tabel/dense product memakai
   base 14px (productive). Heading di halaman fluid, heading di tabel fixed. Body line-height 1.5.
4. **Trust stack**: minimal 4 dari 6 lapis terlihat — kredibilitas permukaan, bukti spesifik,
   transparansi, pengurangan risiko (trial/pembatalan), keamanan/kepatuhan, akuntabilitas (SLA/kontak).
5. **Bukti spesifik**: nama pelanggan + hasil + rentang waktu; logo saja tidak cukup. Satu studi kasus
   bertaut lebih baik daripada enam logo.
6. **Transparansi harga**: cantumkan model harga, mulai dari, atau alasan "hubungi kami"; jangan
   menyembunyikan biaya sampai panggilan penjualan.
7. **Layout**: grid 12 kolom, lebar maks 1280px, skala spasi 4/8px, satu CTA primer per layar; navigasi
   prediktif dan label yang sama di seluruh situs.
8. **Kontras**: body `#111827` di putih (~17:1), muted `#4B5563` (~7.6:1), border >= 3:1; kuning
   `#FECE14` di atas putih hanya ~1.5:1 — hanya sebagai bidang.

## Langkah kerja

1. Tulis tiga pertanyaan pembeli dan jawab masing-masing dalam satu kalimat.
2. Susun layar pertama: headline, subhead, satu bukti, satu CTA. Uji "15 detik" dengan orang lain.
3. Bangun trust stack: pilih minimal 4 lapis dan letakkan bukti di dekat klaim.
4. Tetapkan token tipe dan spasi; pilih mode productive (14px) atau expressive (16px) per halaman.
5. Bangun komponen: kartu solusi, tabel perbandingan, blok harga, form 3-5 field, footer legal.
6. Periksa semua klaim: sumber, tanggal, izin pelanggan. Buang yang tidak bisa diverifikasi.
7. Uji aksesibilitas (kontras, fokus, zoom 200%), lalu uji dengan pembeli nyata atau tim sales.

## Contoh

```html
<header class="hero">
  <p class="eyebrow">Untuk tim keuangan 200-2.000 karyawan</p>
  <h1>Tutup buku bulanan 3 hari lebih cepat.</h1>
  <p class="lede">Rekonsiliasi otomatis untuk SAP dan bank Anda. SOC 2 Type II, data di EU.</p>
  <a class="cta" href="/trial">Mulai trial 14 hari</a>
  <p class="fine">Tanpa kartu. Batalkan kapan saja.</p>
</header>
<ul class="proof">
  <li><strong>4.2 jam</strong> rata-rata waktu tutup buku — PT Contoh, 2025</li>
  <li><strong>SOC 2 Type II</strong> · ISO 27001 · data residency EU</li>
</ul>
```

```css
:root { --ink: #111827; --muted: #4b5563; --yellow: #fece14; --surface: #fff; --line: #d1d5db; }
body { color: var(--ink); background: var(--surface); font: 400 16px/1.5 Poppins, sans-serif; }
h1 { font: 600 clamp(2rem, 4vw, 3.5rem)/1.1 Poppins, sans-serif; }
.eyebrow { font: 500 12px/1 "IBM Plex Mono", monospace; letter-spacing: .08em; text-transform: uppercase; }
.cta {
  display: inline-flex; align-items: center; min-height: 48px; padding: 0 24px;
  background: var(--yellow); color: #000; border: 2px solid #000; border-radius: 4px;
  font-weight: 600; text-decoration: none;
}
.cta:focus-visible { outline: 3px solid #000; outline-offset: 2px; }
.fine { color: var(--muted); font-size: 14px; }
table.dense { font-size: 14px; } /* productive set */
```

## Edge cases

- **Kuning sebagai teks**: `#FECE14` di atas putih hampir tidak terlihat; selalu teks hitam di atas
  kuning.
- **Logo dinding**: enam logo tanpa nama/konteks dilewati pembeli; ganti dengan 2-3 bukti bertaut.
- **Klaim tanpa angka**: "meningkatkan efisiensi" tidak lolos audit; tulis metrik, baseline, dan periode.
- **Harga "hubungi kami"**: beri alasan yang jujur (mis. harga per seat/volume) atau mulai dari;
  jangan pakai sebagai penghalang.
- **Tabel vs halaman**: heading fluid di tabel membuat baris melompat; pakai heading fixed dan base 14px.
- **Form enterprise**: 3-5 field cukup untuk kualifikasi awal; jangan minta ukuran anggaran di form pertama.
- **Konten hukum**: kebijakan privasi, DPA, sub-processor, dan status keamanan harus dapat ditemukan
  dalam dua klik; jangan hanya di footer abu-abu kecil.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan mengklaim kepatuhan (SOC 2, ISO, GDPR) tanpa sertifikat/tautan bukti yang berlaku.
- Jangan memakai dark pattern pada form, pricing, atau pembatalan.
- Jangan menukar kejelasan dengan "kesan inovatif"; jargon menurunkan kepercayaan.
- Jangan memakai kuning untuk teks atau latar teks panjang; itu aksen, bukan permukaan baca.

## Kriteria selesai

- [ ] Layar pertama menjawab apa/untuk siapa/beda dalam < 15 detik.
- [ ] Minimal 4 lapis trust stack terlihat; bukti spesifik bertaut.
- [ ] Harga/model harga dan batas trial jelas; tidak ada biaya kejutan.
- [ ] CTA primer kuning/hitam dengan kontras >= 4.5:1; teks kuning tidak dipakai di putih.
- [ ] Halaman 16px; tabel padat 14px dengan heading fixed; line-height 1.5.
- [ ] Form kualifikasi 3-5 field; error inline; consent jelas dan tidak pre-checked.
- [ ] Fokus 3px terlihat; zoom 200% tidak memotong konten; tautan legal ditemukan <= 2 klik.

## Sumber

Dibuka 21 Des 2026 (query: "professional business website design system typography", "B2B SaaS design trust credibility visual", "yellow black brand design system website"):

- Carbon Design System — Typography type sets — set productive 14px vs expressive 16px, heading fixed
  untuk halaman padat dan fluid untuk halaman web: https://carbondesignsystem.com/building-blocks/foundations/typography/type-sets
- Trust Architecture for B2B in 2026 — enam lapis trust stack dan tiga pertanyaan pembeli:
  https://dardesign.io/blog/trust-architecture-b2b-2026
- Designing for Enterprise Buyers: The Trust Signals Every SaaS Page Needs — pembeli enterprise
  mengaudit halaman dan memutuskan dalam 15 detik pertama:
  https://dgitl.co.uk/blog/designing-for-enterprise-buyers-trust-signals
