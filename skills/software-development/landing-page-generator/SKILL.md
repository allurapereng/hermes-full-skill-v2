---
name: landing-page-generator
description: 'Use when generating a Next.js/Tailwind landing page.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [landing-page, nextjs, tailwind, copywriting, seo, conversion]
triggers:
  - "buat landing page marketing dari deskripsi produk"
  - "butuh hero, pricing, FAQ, testimonial, CTA lengkap dalam TSX"
  - "pilih gaya desain dan framework copy (PAS/AIDA/BAB)"
  - "audit struktur dan SEO landing page yang sudah ada"
dependencies:
  - Node.js + Next.js/React + Tailwind untuk build
  - scripts/landing_page_scaffolder.py (python3)
metadata:
  hermes:
    category: software-development
---

# Landing page generator

Membuat landing page Next.js/React + Tailwind dari brief produk: struktur section
berurutan, copy framework, meta SEO, JSON-LD, dan target Core Web Vitals.

## When to Use

- Butuh landing page marketing lengkap (hero → features → pricing → FAQ → testimonial → CTA → footer) dalam TSX.
- Ingin memilih gaya desain dan framework copy secara eksplisit sebelum menulis komponen.
- Mengubah satu deskripsi produk menjadi halaman siap tempel, bukan potongan UI.
- Menganalisis ulang landing page yang konversinya rendah: urutan section, janji di hero, CTA.

- Bukan untuk: halaman aplikasi/dashboard (pakai `frontend-patterns`), blog/docs, atau klaim hasil konversi yang butuh data A/B nyata — skill ini tidak menjamin conversion rate.

## Alur

1. Kumpulkan input dulu: produk, tagline, audiens, pain point, benefit utama, tier harga,
   gaya desain, framework copy. Tanya hanya field yang kosong.
2. Petakan gaya dari voice brand:
   formal + profesional → `enterprise` + AIDA;
   santai + friendly → `bold-startup` + BAB;
   profesional + otoritatif → `dark-saas` + PAS;
   santai + conversational → `clean-minimal` + BAB.
3. Tulis semua copy dengan framework terpilih **sebelum** membuat komponen.
4. Susun section berurutan: Hero → Features → Pricing → FAQ → Testimonials → CTA → Footer;
   lewati section yang tidak relevan.
5. Jalankan scaffolder untuk kerangka, lalu lengkapi manual bagian yang belum dihasilkan
   (FAQ schema, toggle billing, integrasi).
6. Periksa checklist SEO dan aksesibilitas; perbaiki inline.
7. Ukur nyata di browser setelah build: LCP/INP/CLS, tidak cukup dari inspeksi kode.

## Perintah nyata

```bash
cat > config.json <<'JSON'
{
  "brand": "Acme",
  "design_style": "dark-saas",
  "nav_cta": {"text": "Start free", "url": "#pricing"},
  "hero": {
    "headline": "Ship invoices without the spreadsheet",
    "subheadline": "Close the month in one afternoon.",
    "primary_cta": {"text": "Start free", "url": "#pricing"}
  },
  "features": {"items": [
    {"icon": "%", "title": "Auto-reconcile", "description": "Match payments to invoices."}
  ]},
  "pricing": {"plans": [
    {"name": "Starter", "price": "0", "features": ["1 user"], "cta_text": "Start", "cta_url": "#"}
  ]},
  "cta": {"headline": "Close the month faster", "text": "Start free", "url": "#pricing"}
}
JSON

python3 scripts/landing_page_scaffolder.py config.json --format tsx --output LandingPage.tsx
python3 scripts/landing_page_scaffolder.py config.json --format html --output index.html
python3 scripts/landing_page_scaffolder.py config.json --format json

npm run build
npx lighthouse http://localhost:3000 --only-categories=performance,accessibility,seo --view
```

## Checklist SEO dan konten

- Satu `H1`, `title` ≤60 karakter, meta description 150–160 karakter, canonical, OG/Twitter tags.
- JSON-LD: `Organization`/`SoftwareApplication`, dan `FAQPage` hanya jika FAQ benar-benar tampil di halaman.
- Alt text informatif di gambar; anchor deskriptif; tidak ada lorem ipsum atau klaim fiktif.
- Harga, garansi, logo, testimonial hanya yang sudah diizinkan/dibuktikan; tidak mengarang metrik.
- CTA utama konsisten dan terlihat di layar pertama mobile; form lead ≤3 field.

## Target performa

- Target internal: LCP <1s, CLS <0,1, INP <200ms.
- Ambang "good" Core Web Vitals: LCP ≤2,5s, INP ≤200ms, CLS ≤0,1; angka "good" bukan jaminan
  — ukur dengan Lighthouse/field data dan catat tanggal pengukuran.

## Jebakan

- **Klaim tanpa bukti.** Testimonial, jumlah pelanggan, "10x faster", logo perusahaan yang
  belum memberi izin — hapus atau ganti dengan bukti nyata.
- **Hero menjejalkan semuanya.** Satu janji, satu benefit, satu CTA utama; detail di section bawah.
- **Section pricing tidak sinkron dengan CTA.** Tombol "Start free" di hero harus mengarah ke
  harga/trial yang benar, bukan `#`.
- **Scaffolder bukan produk akhir.** Ia menghasilkan kerangka; FAQ schema, toggle billing,
  integrasi, dan audit performa tetap harus dikerjakan. Jangan klaim CWV lulus dari source.
- **Font/JS memblokir render.** Hindari font eksternal tanpa `display=swap`; komponen berat
  dimuat lazy; `next/image` untuk gambar hero agar LCP tidak memburuk.
- **Schema tidak cocok konten.** `FAQPage` yang tidak tampil di halaman dibuang; duplikat
  schema dari layout bisa membuat dua entitas Organization.
- **CTA tanpa tujuan.** Setiap tombol punya URL nyata dan diuji; link `#` di produksi = bug.
- **Script analytics ditaruh di hero.** Script pihak ketiga memperburuk INP; muat setelah
  interaksi atau lazy.

## Verifikasi

- `npm run build` sukses; halaman tampil di 390px dan 1440px tanpa overflow horizontal.
- Lighthouse/field data: catat LCP, INP, CLS beserta perangkat dan tanggal.
- Validator schema (Rich Results Test) tidak melaporkan error untuk JSON-LD yang dipasang.
- Kasus sah: config lengkap menghasilkan halaman utuh; kasus salah: config tanpa hero memberi error.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md
- references/conversion-patterns.md
- references/frameworks.md
- references/landing-page-patterns.md
- references/seo-checklist.md
- scripts/landing_page_scaffolder.py

## Sumber

- https://web.dev/articles/vitals — ambang Core Web Vitals (LCP, INP, CLS).
- https://nextjs.org/docs/app/api-reference/functions/generate-metadata — `generateMetadata` untuk title, description, OG.
- https://schema.org/FAQPage — tipe schema FAQ yang sah dan strukturnya.
- https://tailwindcss.com/docs — utilitas Tailwind untuk kelas komponen.
