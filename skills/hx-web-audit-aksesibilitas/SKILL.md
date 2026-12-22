---
name: hx-web-audit-aksesibilitas
description: 'Use when mengaudit aksesibilitas halaman (WCAG 2.2).'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: web-development
tags: [accessibility, wcag22, axe-core, keyboard, contrast]
triggers: [audit aksesibilitas halaman, keluhan keyboard, cek wcag 2.2]
dependencies: [python3, playwright, chrome, node]
metadata:
  hermes:
    category: web-development
    tags: [accessibility, wcag22, axe-core, keyboard, contrast]
    related_skills: [hx-webapp-uji-playwright]
---

# Audit aksesibilitas halaman (WCAG 2.2) — laporan dulu, perbaikan kemudian

Audit dipisah dua mode: **lapor** (tidak mengubah apa pun, hasil = daftar berperingkat) dan **perbaiki**
(ubah → ukur ulang → buktikan). Menggabungkan keduanya membuat temuan hilang jejak.

## When to use

- Halaman/komponen harus diperiksa terhadap WCAG 2.2 sebelum rilis.
- Ada keluhan keyboard, pembaca layar, atau kontras.
- Perbaikan aksesibilitas harus dibuktikan tidak merusak tampilan.

Bukan untuk: audit performa/SEO, pemilihan palet warna brand tanpa bukti kontras, atau uji kompatibilitas browser.

## Prasyarat

- URL lokal atau berkas HTML target. Playwright Python ada di `/root/hermes3d/venv`; browsernya memakai Chrome sistem `/opt/google/chrome/chrome` (browser bawaan Playwright tidak terunduh di VPS ini — selalu set `executable_path`).
- Mode ditetapkan lebih dulu: `lapor` atau `perbaiki`. Tanpa itu, anggap `lapor`.

## Prosedur

1. Tetapkan target dan mode, catat satu baris di laporan:
```bash
echo "target=$URL mode=lapor"
```
2. Ukur baseline otomatis (kontras, nama aksesibel, urutan fokus) lewat DOM hidup:
```bash
export URL="https://contoh.local"
/root/hermes3d/venv/bin/python -c "
import os,json
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/opt/google/chrome/chrome"); p=b.new_page(); p.goto(os.environ['URL'])
    print(json.dumps(p.evaluate(\"\"\"[...document.querySelectorAll('[role=button],button,a,input,img')].map(e=>({t:e.tagName,n:(e.getAttribute('aria-label')||e.textContent||'').trim().slice(0,40),alt:e.getAttribute('alt')}))\"\"\")))
    b.close()
"
```
2b. Opsional, pelengkap otomatis: `npx @axe-core/cli "$URL"` (butuh chromedriver). Hasil axe hanya menutup sebagian
   aturan — 2.4.11 (fokus tertutup sticky footer) dan 2.5.8 (target sentuh 24 px) tetap harus diuji manual.

3. Uji keyboard saja (tanpa mouse): Tab berurutan, pastikan fokus terlihat dan urutannya logis.
```bash
for i in $(seq 1 12); do
  /root/hermes3d/venv/bin/python -c "
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path="/opt/google/chrome/chrome"); p=b.new_page(); p.goto(os.environ['URL']); p.keyboard.press('Tab')
    print(p.evaluate(\"document.activeElement&&document.activeElement.tagName+':'+(document.activeElement.getAttribute('aria-label')||document.activeElement.textContent||'').trim().slice(0,30)\"), end=' ')
    b.close()
"
done; echo
```
4. Periksa kontras tiap pasangan teks/latar yang dilaporkan; ambang WCAG AA = 4,5:1 (teks besar 3:1).
5. Tulis temuan berperingkat: **kritis** (tak bisa dipakai), **serius** (menghalangi), **ringan** (menjengkelkan). Tiap temuan wajib: kriteria WCAG, elemen, bukti, usul perbaikan satu baris.
6. Mode `perbaiki`: ubah satu temuan → ukur ulang langkah 2–3 → baru lanjut temuan berikut.
7. Simpan laporan ke `laporan-aksesibilitas.md`, sebutkan jumlah temuan per tingkat di baris pertama.

## Kriteria selesai

- Setiap elemen interaktif punya nama aksesibel (label/aria-label/teks) — daftar elemen tanpa nama = kosong.
- Urutan Tab mengikuti urutan visual; tidak ada jebakan fokus.
- Semua pasangan teks/latar lulus 4,5:1 (atau 3:1 untuk teks ≥24 px / tebal ≥18,66 px).
- Gambar informatif punya `alt`; gambar dekoratif `alt=""`.
- Mode `perbaiki`: temuan yang sama tidak muncul lagi saat diukur ulang.

## Jebakan

- Menilai hanya dari HTML statis: komponen yang dirender JS akan lolos palsu — pakai DOM hidup.
- Kontras diukur pada warna teks induk, padahal warna efektif datang dari elemen anak.
- WCAG 2.2 menghapus 4.1.1 Parsing: `id` ganda bukan lagi kegagalan WCAG, jangan dilaporkan sebagai temuan A.
- Ada 9 kriteria baru di 2.2; yang paling sering terlewat: 2.4.11 Focus Not Obscured (Minimum, AA), 2.5.8 Target Size (Minimum, 24 px, AA), 3.3.8 Accessible Authentication (AA).
- `tabindex` positif mengacak urutan; perbaiki ke `0` sebelum menambah `tabindex`.
- Fokus yang dihapus (`outline:none`) tanpa pengganti = temuan kritis, bukan ringan.
- Mode `perbaiki` tanpa pengukuran ulang = klaim tanpa bukti.

## Guardrail

- Mode `lapor` tidak mengubah berkas; mode `perbaiki` hanya menyentuh satu temuan per iterasi dan selalu diukur ulang.
- Pengujian memakai URL lokal/salinan; tidak memuat halaman produksi tanpa izin.
- Tidak mengubah warna brand atau tata letak secara global untuk mengejar kontras; usul perbaikan ditulis satu baris.
- Klaim kelulusan hanya untuk kriteria yang benar-benar diukur; yang tidak diuji ditandai "tidak diuji".

## Verifikasi

- Jalankan langkah 2 dua kali; daftar elemen tanpa nama harus sama (stabil), bukan berubah tiap jalan.
- Uji kasus sengaja salah: hapus satu `aria-label` pada salinan, skrip harus menandainya.
- Cocokkan jumlah temuan di laporan dengan hasil ukur ulang terakhir; selisih tanpa penjelasan = belum sah.
- Catat perintah, URL, dan keluaran nyata (3 baris) sebelum menyebut selesai.

## Rujukan

- `references/daftar-periksa-wcag.md` — daftar periksa per kriteria yang paling sering gagal.
- `provenance.md` — sumber (accesslint-audit) beserta SHA dan perubahan.

## Sumber diperiksa

- `https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/` — 9 kriteria baru WCAG 2.2 dan penghapusan 4.1.1 Parsing; 2.4.11 Focus Not Obscured (Minimum) (dibuka 2026-12-21).
- `https://w3.org/TR/2024/REC-WCAG22-20241212` — rekomendasi WCAG 2.2 (12 Desember 2024) sebagai acuan kriteria (dibuka 2026-12-21).
- `https://www.npmjs.com/package/@axe-core/cli` — axe-core CLI 4.14.1: pemasangan dan pemakaian `axe <url>` (dibuka 2026-12-21).
