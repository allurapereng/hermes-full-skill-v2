---
name: web-performance-optimization
description: "Use when tuning LCP, INP, CLS and bundles."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [web-performance, core-web-vitals, lighthouse, bundles, caching]
triggers:
  - "site or app loads slowly"
  - "optimize Core Web Vitals LCP INP CLS"
  - "reduce JavaScript bundle or main-thread work"
dependencies: [node]
metadata:
  hermes:
    category: software-development
---

# Web performance optimization

## When to use

- Situs/aplikasi lambat, atau target Core Web Vitals (LCP, INP, CLS) gagal di data lapangan.
- Bundle JavaScript besar, main thread blocking, interaksi lambat, atau gambar/aset tidak teroptimasi.
- Menyiapkan audit performa sebelum rilis atau setelah perubahan besar.

**Bukan untuk:** memperbaiki bug fungsional, SEO konten, atau tuning backend/infra tanpa kaitan render.

## Langkah kerja

1. Ukur baseline dengan kondisi tetap: Lighthouse lab (`npx lighthouse <url> --preset=desktop --output=json --output-path=./lh.json`) dan, bila ada, data lapangan Chrome UX Report (persentil 75).
2. Petakan metrik ke penyebab:
   - LCP > 2,5 dtk: hero image/background besar, preload salah prioritas, TTFB tinggi.
   - INP > 200 ms: task panjang, hydration mahal, listener berat, bundle besar.
   - CLS > 0,1: gambar/iframe tanpa dimensi, iklan/embeds disisipkan, font swap.
3. Perbaiki LCP: kompres (<200 KB), pakai AVIF/WebP, `width`/`height` atau `aspect-ratio`, CDN, dan `<link rel="preload" as="image" fetchpriority="high">` untuk 1–2 gambar kritis saja.
4. Perbaiki INP: code splitting/dynamic import rute, defer skrip non-kritis, hapus dependensi tak terpakai, pecah task panjang.
5. Perbaiki CLS: reserve space untuk media/iklan, `font-display: optional/swap` dengan metrik fallback, hindari menyisipkan konten di atas lipatan.
6. Cache: hash nama aset + `Cache-Control: immutable`, preconnect hanya ke origin yang benar-benar dipakai, service worker bila perlu.
7. Ukur ulang dengan alat dan kondisi sama; bandingkan angka, bukan kesan.

## Contoh

```html
<!-- LCP image: statis ditemukan, dimensi eksplisit, prioritas tinggi -->
<link rel="preload" href="/hero.avif" as="image" fetchpriority="high">
<img src="/hero.avif" alt="Produk" width="1200" height="630" fetchpriority="high">

<!-- skrip non-kritis -->
<script src="/analytics.js" defer></script>
```

```js
// code splitting rute
const Editor = () => import('./Editor.js');
```

## Edge case

- LCP bisa berupa teks atau gambar latar CSS; cek elemen LCP di Lighthouse/DevTools sebelum menebak.
- Preload berlebihan membuat kontensi bandwidth — batasi ≤2 gambar dan 2–3 font penting.
- `fetchpriority="high"` jangan diberikan ke banyak resource sekaligus.
- Font sudah berprioritas tinggi secara default; jangan preload semua weight.
- Data lab tidak sama dengan lapangan: gunakan p75 pengguna nyata untuk klaim lolos CWV.
- Pada koneksi 3G, ukur ulang setelah kompresi; jangan mengandalkan angka desktop.

## Guardrail

- Selalu bandingkan sebelum/sesudah pada perangkat, jaringan, dan mode yang sama.
- Jangan menghapus fitur atau menunda skrip kritis hanya demi skor.
- Jangan mengklaim perbaikan dari skor lab saja bila target adalah metrik lapangan.

## Kriteria selesai

- LCP ≤ 2,5 dtk, INP ≤ 200 ms, CLS ≤ 0,1 pada p75 (atau baseline lab membaik dengan bukti sebelum/sesudah).
- Bundle dan gambar kritis tervalidasi ukurannya; jumlah preload dalam batas.
- Perubahan dan angka dampaknya tercatat.

## Sumber

- https://web.dev/articles/defining-core-web-vitals-thresholds — ambang LCP ≤2500 ms / >4000 ms, INP ≤200 / >500 ms, CLS ≤0,1 / >0,25, persentil 75.
- https://web.dev/articles/vitals — definisi dan tujuan tiap metrik.
- https://developer.chrome.com/docs/modern-web-guidance/guides/performance/optimize-preload-priority — `fetchpriority`, batas preload (≤2 gambar, 2–3 font).
