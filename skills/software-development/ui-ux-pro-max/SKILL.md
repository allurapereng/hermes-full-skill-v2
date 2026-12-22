---
name: ui-ux-pro-max
description: "Use when picking UI style, palette and stack guidance."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# UI UX Pro Max

Mesin pencari panduan desain lokal (BM25) di atas CSV: style, warna, tipografi,
landing, produk, chart, UX guideline, ikon, dan aturan per stack. Sumber utama:
repo `nextlevelbuilder/ui-ux-pro-max-skill` (MIT).

## When to Use

- Designing new UI components or pages: butuh style, palet, pasangan font, pola landing.
- Choosing color palettes and typography, atau memilih chart untuk tipe data.
- Reviewing code/design for UX issues (focus states, z-index, error feedback, touch target).
- Building landing pages or dashboards; implementing accessibility requirements.
- Bukan untuk: menulis aplikasi penuh dari nol tanpa referensi desain; bukan untuk
  menjalankan audit WCAG formal (pakai `hx-web-audit-aksesibilitas`); bukan untuk
  aset 3D/ilustrasi (pakai skill creative terkait).

## Alur kerja

1. **Jalankan pencarian per domain** — 5 domain berurutan: product, style, color,
   landing, typography. Query spesifik: "healthcare SaaS dashboard" > "app".
2. **Pakai `--design-system`** untuk satu rekomendasi sistem lengkap (pattern,
   style, warna, tipografi, efek, anti-pattern).
3. **Terapkan reasoning** — `data/ui-reasoning.csv` memilih kecocokan terbaik;
   baca bagian "Advisory keyword matches ... remain unverified" sebagai peringatan.
4. **Gabungkan domain** — Style + Typography + Color = sistem desain; jangan
   menyalin satu baris tanpa cek kontras.
5. **Cek UX** — cari "animation", "z-index", "accessibility", "loading states",
   "focus states" untuk masalah umum.
6. **Gunakan `--stack`** untuk praktik implementasi (`react`, `nextjs`, `vue`,
   `svelte`, `shadcn`, `tailwind`, `flutter`, `swiftui`, `react-native`, dll).
7. **Iterasi** — bila hasil pertama tidak cocok, ganti kata kunci; `--max-results`.

## Perintah nyata

```bash
cd ~/.hermes/skills/software-development/ui-ux-pro-max

# sistem desain lengkap (markdown, siap ditempel ke brief)
python3 scripts/search.py "healthcare SaaS dashboard" --design-system \
  -p "Patient Portal" -f markdown

# per domain
python3 scripts/search.py "fintech mobile app" --domain style -n 5
python3 scripts/search.py "dashboard status colors" --domain color
python3 scripts/search.py "pricing page" --domain landing
python3 scripts/search.py "data table" --domain typography
python3 scripts/search.py "time series" --domain chart
python3 scripts/search.py "focus states" --domain ux -n 2

# aturan khusus stack
python3 scripts/search.py "forms and validation" --stack react
python3 scripts/search.py "image optimization" --stack nextjs

# keluaran JSON untuk diproses skrip
python3 scripts/search.py "onboarding" --domain ux --json
```

Cek instalasi Python: `python3 --version || python --version`.

## Domain yang tersedia

- `style` (styles.csv) — kategori gaya, warna primer, efek, performa, aksesibilitas.
- `prompt` (prompts.csv) — kata kunci prompt AI + CSS/technical keywords.
- `color` (colors.csv) — palet per tipe produk (primary/secondary/CTA/bg/text/border).
- `chart` (charts.csv) — tipe chart terbaik per jenis data + catatan aksesibilitas.
- `landing` (landing.csv) — pola, urutan section, penempatan CTA.
- `product` (products.csv) — rekomendasi gaya per tipe produk.
- `ux` (ux-guidelines.csv) — issue, do/don't, contoh kode, severity.
- `typography` (typography.csv) — pasangan font, mood, Google Fonts URL, Tailwind config.
- `icons`, `web-interface`, `react-performance`.

## Aturan kerja (aksesibilitas & UX)

- `color-contrast` — minimum 4.5:1 untuk teks normal.
- `focus-states` — focus ring terlihat pada elemen interaktif.
- `alt-text` — alt deskriptif untuk gambar bermakna.
- `aria-labels` — aria-label untuk tombol ikon-saja.
- `keyboard-nav` — urutan Tab cocok dengan urutan visual.
- `form-labels` — `<label for>` terhubung ke input.
- `touch-target-size` — minimum 44x44px.
- `hover-vs-tap` — gunakan click/tap untuk interaksi utama.
- `loading-buttons` — tombol disabled saat operasi async.
- `error-feedback` — pesan error jelas di dekat masalah.
- `cursor-pointer` — pointer pada elemen yang bisa diklik.
- Prioritas rule: 1. Accessibility (CRITICAL), lalu Interaction, Performance, Layout.

## Jebakan

- **Query terlalu umum** ("app") memberi hasil generik; sebut industri + layar.
- **Menyalin palet tanpa cek kontras** — style seperti neumorphism/gradient sering
  "low contrast"; hitung rasio sebelum dipakai.
- **`--design-system` bukan vonis**: ia mencetak peringatan bahwa domain yang
  hilang memakai default dan aksesibilitas belum diverifikasi.
- **Domain salah** — `--domain ux` tidak menerima flag stack; gunakan `--stack`.
- **Tidak ada `--category`**; argumen posisi adalah query.
- **Data CSV hanya referensi**; cek versi stack (Tailwind v4, React 19) di dokumen resmi.
- **Hover state yang menggeser layout** — cek daftar checklist sebelum rilis.

## Verifikasi

- `python3 scripts/search.py "..." --domain ux` mengembalikan `Found: N results`
  dan tiap hasil punya Severity.
- Output `--design-system` memuat Pattern, Style, Colors, Typography.
- Query dua kali dengan kata kunci sama menghasilkan baris identik.
- Uji domain tanpa hasil; harus lapor 0, bukan mengarang baris.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Rujukan

- references/asli.md
- scripts/core.py
- scripts/design_system.py
- scripts/search.py
- data/ui-reasoning.csv

## Sumber

- https://github.com/nextlevelbuilder/ui-ux-pro-max-skill — repo, data CSV, dan skrip asal.
- https://www.w3.org/WAI/WCAG22/quickref/ — kriteria WCAG 2.2 yang dirujuk aturan aksesibilitas.
- https://www.uupm.cc/ — situs resmi proyek UI UX Pro Max.
