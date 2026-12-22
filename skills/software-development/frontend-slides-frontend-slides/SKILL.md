---
name: frontend-slides-frontend-slides
description: "Use when building zero-dependency HTML slide decks."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [slides, presentation, html, 1920x1080, pptx, pdf]
metadata:
  hermes:
    category: software-development
---

# Frontend slides frontend slides

Presentasi HTML satu berkas, tanpa dependensi build, dengan panggung tetap 1920×1080 yang diskalakan ke viewport.

## When to use

- Membuat deck presentasi/pitch deck dalam HTML, atau mengonversi `.pptx` menjadi slide web.
- Memperbaiki/meningkatkan presentasi HTML yang sudah ada (Mode C) tanpa merusak stage 1920×1080.
- Butuh deck satu berkas (inline CSS/JS, tanpa npm/build) yang bisa diekspor ke PDF untuk lampiran/print.
- **Bukan untuk:** membuat `.pptx` asli dengan python-pptx (pakai `powerpoint`/`pptx-author`); video/motion
  graphics (pakai `video-motion-arsenal`); situs marketing multi-halaman (pakai `web-build-ship`).

## Aturan desain (tidak bisa dinegosiasi)

- **Zero Dependencies** — satu berkas HTML, CSS/JS inline. Tanpa npm, tanpa build tools.
- **Show, Don't Tell** — hasilkan pratinjau visual, bukan pilihan abstrak; orang menemukan yang diinginkan dengan melihat.
- **Distinctive Design** — tanpa "AI slop"; tiap presentasi terasa dibuat khusus.
- Latar: gradien CSS berlapis, pola geometris, atau efek kontekstual — bukan warna solid datar.
- Hindari font generik (Inter, Roboto, Arial, system), skema warna klise (gradien ungu di atas putih),
  layout/komponen yang mudah ditebak, dan desain cookie-cutter tanpa karakter.
- Setiap deck punya viewport wrapper yang memenuhi jendela browser. Setiap slide ditulis di dalam
  **stage tetap 1920×1080**. Stage diskalakan seragam; boleh letterbox/pillarbox, **tidak boleh re-layout**.
- Jangan memakai breakpoint responsif untuk menata ulang isi slide untuk ponsel. Pakai ukuran internal tetap
  pada desain 1920×1080. `clamp()` hanya untuk UI non-slide di luar stage, atau pratinjau fallback kecil.
- Sertakan dukungan `prefers-reduced-motion`.

## Alur kerja

Tiga mode: **Mode A: New Presentation** (dari nol, Phase 1) · **Mode B: PPT Conversion** (Phase 4) ·
**Mode C: Enhancement** (baca, pahami, tingkatkan; ikuti aturan modifikasi Mode C).

1. **Konten & aset** — untuk konversi: ekstrak teks, judul, dan gambar dari `.pptx`; untuk deck baru:
   tetapkan pesan/tujuan, audiens, dan jumlah slide.
2. **Scan gambar** — daftar semua `.png/.jpg/.svg/.webp`; nilai tiap berkas: isi, USABLE atau NOT USABLE
   (dengan alasan), konsep yang diwakili, warna dominan.
3. **Pilih gaya** — Phase 2: tunjukkan pratinjau visual (bukan pertanyaan abstrak), pilih tipografi dan palet.
4. **Bangun slide** — satu slide per bagian; hormati batas kepadatan di bawah.
5. **Verifikasi & ekspor** — cek stage 1920×1080, tidak ada overflow, lalu ekspor PDF bila diminta.
6. **Konfirmasi** — untuk konversi, sajikan judul slide, ringkasan isi, dan jumlah gambar sebelum lanjut.

Batas kepadatan sebelum menambah konten: hitung elemen yang ada dan cek batas. **Teks:** maks 4–6 bullet per
slide; lebih dari itu = pecah ke slide lanjutan. **Gambar:** harus muat di kanvas 1920×1080; bila slide sudah
penuh, pecah dua. Reorganisasi proaktif: bila perubahan akan overflow, pecah otomatis dan beri tahu user,
jangan menunggu diminta.

## Perintah nyata

```bash
# ekstrak konten .pptx (butuh python-pptx; tidak di-install otomatis)
python3 -c "import pptx" || python3 -m pip install python-pptx
python3 scripts/extract-pptx.py deck.pptx extracted-deck

# pratinjau lokal
python3 -m http.server 8000 --directory ./my-deck

# ekspor PDF (Playwright + Chromium harus sudah ada di proyek deck)
bash scripts/export-pdf.sh ./my-deck/index.html
bash scripts/export-pdf.sh ./presentation.html ./presentation.pdf --compact

# cek cepat tidak ada label internal di slide
grep -niE 'preview|generated from|template|style option|option [abc]|\.md|/root/' my-deck/index.html
```

## Jebakan

- Ekspor PDF **tidak** memasang dependensi: Playwright + Chromium harus sudah ada; bila tidak, skrip
  mencetak perintah instalasi dan keluar. Jangan mengklaim PDF jadi sebelum berkas ada dan `pdfinfo` jalan.
- Helper deploy upstream (`<support-root>/scripts/deploy.sh`) tidak dibundel; yang ada hanya ekspor PDF dengan
  server terbatas. Jangan mencari/menjalankannya.
- `extract-pptx.py` juga bisa dipanggil `python scripts/extract-pptx.py <input.pptx> <output_dir>`.
- `export-pdf.sh` menjalankan server loopback terbatas (hanya GET/HEAD, path terindeks); jangan mengubahnya
  menjadi server publik.
- Jangan membalik fungsi CSS secara langsung (`-clamp()`, `-min()`, `-max()` diabaikan diam-diam) — pakai
  `calc(-1 * clamp(...))`.
- Jangan pernah merender label "custom", "wildcard", "AI-generated", atau label proses desain di slide.
- Jangan merender teks alur kerja internal di slide: `preview`, `generated from`, `preview.md`, `template`,
  `preset`, `style option`, `Option A/B/C`, nama berkas, path, atau label dokumen sumber.
- Jangan merender nama template/slug di slide; nama itu hanya untuk pesan ke user.
- Animasi tidak ikut ke PDF (hanya warna, font, layout); sebut ini ke user.
- Slide 16:9 memakai ukuran piksel internal tetap; jangan mengganti dengan `rem`/`vw` yang mengubah layout.
- `extract-pptx.py` membuat direktori output baru (`exist_ok=False`); jangan menunjuk direktori yang sudah ada.
- Jangan mengklaim "sudah kulihat" pratinjau tanpa `vision_analyze` pada screenshot.

## Verifikasi

- `bash scripts/export-pdf.sh <html>` keluar 0; `pdfinfo output.pdf` menunjukkan jumlah halaman = jumlah slide.
- `grep -c '1920' index.html` menunjukkan stage 1080 ada; viewport 1280×720 hanya letterbox, tidak re-layout.
- `grep -n 'prefers-reduced-motion' index.html` menemukan aturan; `grep -n 'clamp(-\\|-min(\\|-max('` kosong.
- `grep -niE` label internal (lihat perintah) tidak menghasilkan temuan di dalam slide.
- Uji satu kasus salah: berkas dengan 8 bullet harus dipecah menjadi dua slide, bukan di-overflow.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/zarazhangrui/frontend-slides
- https://www.skills.sh/zarazhangrui/frontend-slides/frontend-slides
- https://developer.mozilla.org/en-US/docs/Web/CSS/clamp
- https://playwright.dev/docs/intro

## Rujukan

- references/asli.md
- scripts/export-pdf.sh
- scripts/extract-pptx.py
- scripts/lib
