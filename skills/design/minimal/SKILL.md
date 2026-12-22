---
name: minimal
description: 'Use when a minimal UI needs restraint, not emptiness.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, minimal, whitespace, typography, tokens]
triggers: ["desain minimal", "minimalist landing page", "terlalu ramai UI", "rapikan spacing"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Minimal — ruang kosong yang disengaja

Minimal bukan "kosong lalu tak ada yang bisa dipakai". Aturannya: satu aksi utama per layar,
hierarki dari ukuran dan jarak (bukan dari hiasan), dan kontras tetap lolos WCAG.

## When to use

- Landing, dashboard, atau halaman harga yang harus tenang dan jelas aksinya.
- Merapikan UI lama yang penuh border + shadow + lima aksen warna sekaligus.
- Brief klien menyebut "clean", "airy", "banyak white space", atau "Apple-ish tapi terang".

Bukan untuk: halaman yang memang harus terasa seperti majalah (`editorial`), UI yang butuh
kedalaman kaca (`glassmorphism`), atau gaya berbingkai tebal dan bayangan keras (`neobrutalism`).

## Aturan inti (ambang, bukan selera)

1. **Kontras**: teks badan >= 4.5:1; teks besar (>=24px atau >=18.66px bold) >= 3:1; ikon, border
   field, dan komponen UI aktif >= 3:1 (WCAG 2.2 AA). Abu-abu `#9CA3AF` di atas putih = 2.3:1,
   gagal — pakai `#4B5563` (7.5:1) untuk teks sekunder.
2. **Spasi** kelipatan 4/8: 4, 8, 12, 16, 24, 32, 48, 64, 96. Padding kartu 24, gap grid 24,
   jarak antar-section 96 (desktop) / 64 (mobile).
3. **Tipe**: satu keluarga sans + opsional satu mono. Skala rasio ~1.25: 14/16/20/25/31/39.
   Line-height 1.5 (badan), 1.1 (display). Panjang baris 45-75ch, target 66ch.
4. **Warna**: 3 langkah netral (bg, surface, border) + 1 aksen. Status (sukses/warning/danger)
   dihitung terpisah dan boleh ada, tapi jangan jadi dekorasi.
5. **Bayangan**: maksimal 1 tingkat (`0 1px 2px rgb(0 0 0 / .06)`), atau nol. Kalau border sudah
   ada, jangan tambah shadow dan background berbeda di kartu yang sama.
6. **Label**: placeholder bukan label. Ikon tanpa teks wajib `aria-label`. Fokus keyboard
   `outline: 2px solid; outline-offset: 2px`, target sentuh >= 44px.
7. **Satu ide per section**; tiap elemen harus menjawab "apa yang user lakukan setelah ini".

## Langkah kerja

1. Tulis 1 kalimat tujuan layar + 1 aksi utama. Kalau ada dua aksi utama, ini bukan halaman minimal.
2. Definisikan token lebih dulu: `--color-*`, `--space-*`, `--font-*`, `--shadow-*`
   (layer primitive -> semantic; jangan raw hex di komponen).
3. Susun 3 blok: hero (klaim + CTA), bukti (angka/testimoni), penutup (CTA ulang). Buang blok lain.
4. Terapkan aturan; hitung kontras tiap pasangan teks/bg dengan skrip (contoh di bawah).
5. Uji 360px, 768px, 1280px; tambahkan state kosong/loading/error sebelum dianggap selesai.
6. Audit angka: jumlah warna unik, jumlah shadow, jumlah ukuran font, jumlah font-family.

## Contoh

```css
:root {
  --bg: #ffffff; --surface: #f8fafc; --border: #e5e7eb;
  --text: #111827; --text-2: #4b5563; --accent: #2563eb;
  --space-4: 1rem; --space-6: 1.5rem; --space-24: 6rem;
  --shadow-1: 0 1px 2px rgb(0 0 0 / .06);
}
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: var(--space-6);
  /* tanpa shadow: border sudah memisahkan */
}
.btn:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
```

```python
# cek kontras cepat: python3 contrast.py "#4B5563" "#FFFFFF"
import sys
def lum(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126*c[0] + .7152*c[1] + .0722*c[2]
a, b = lum(sys.argv[1]), lum(sys.argv[2])
r = (max(a, b) + .05) / (min(a, b) + .05)
print(f"{r:.2f}:1", "PASS" if r >= 4.5 else "FAIL")
```

## Edge cases

- **Brand color terlalu terang** untuk teks: pakai versi gelap untuk teks, warna asli hanya untuk
  fill/ikon besar; jangan turunkan opasitas teks.
- **Tabel padat data**: minimal mengatur chrome, bukan menghapus data. Pertahankan zebra halus atau
  1px pemisah; jangan hapus header kolom.
- **Dark mode**: bayangan hampir tak terlihat; pakai 3 langkah surface (`#0b0d12`, `#141821`,
  `#1e2430`) untuk elevasi, dan cek ulang kontras teks sekunder.
- **Focus ring hilang** di latar terang karena `outline: none`; itu bug, bukan minimal.
- **Klien minta "lebih mewah"**: jangan tambah gradient/glass; arahkan ke `premium`.

## Guardrail

- Jangan pakai `opacity: .6` atau abu-abu muda untuk "menghaluskan" teks sekunder — hitung dulu.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan klaim "minimal" bila masih ada >1 font-family, >1 aksen, atau >2 level bayangan.
- Jangan mengarang token brand; baca dari file token/design source proyek bila ada.

## Kriteria selesai

- [ ] Semua pasangan teks >= 4.5:1 (besar >= 3:1); ikon/border field >= 3:1.
- [ ] Semua spasi kelipatan 4; maks 1 aksen; maks 1 tingkat bayangan; 1 font-family utama.
- [ ] Satu aksi utama per viewport; fokus keyboard terlihat; target sentuh >= 44px.
- [ ] 360px tanpa scroll horizontal; state kosong/loading/error ada dan terbaca.

## Sumber

Dibuka 21 Des 2026 (query dork: "minimal web design principles whitespace typography",
"web accessibility contrast requirements WCAG 2.2 text", "css design tokens spacing scale"):

- MDN — Color contrast (rasio 4.5:1 / 3:1):
  https://developer.mozilla.org/en-US/docs/Web/Accessibility/Guides/Understanding_WCAG/Perceivable/Color_contrast
- Design tokens beyond color (arsitektur primitive/semantic):
  https://alexmayhew.dev/blog/design-tokens-comprehensive
- Referensi pendukung: https://www.embercode.me/learn/frontend/design-systems/design-tokens-colour-type-and-spacing
