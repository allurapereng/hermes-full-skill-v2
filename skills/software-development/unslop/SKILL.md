---
name: unslop
description: "Use when a vibecoded UI needs real design direction."
vendor: ok-skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Unslop
## Pemicu (When to Use)

- Ada UI yang terlihat "vibecoded": gradasi ungu, emoji sebagai ikon, font default, kartu seragam, motion pulse tanpa alasan.
- User memberi URL, screenshot, atau kode halaman dan minta dirapikan jadi desain yang punya arah.
- Perlu audit tanda slop sebelum rilis, atau redesign terbatas (polish) pada layar yang sudah hampir bagus.

**Bukan untuk:** perbaikan bug fungsional atau backend -> `bug-hunter`/`debugging-code`; produk baru dari nol tanpa layar yang ada -> `web-visual-elite`; mengganti nama produk atau fitur -> di luar cakupan (lihat "Do not").

## Alur kerja

1. Lihat layarnya: kalau hanya URL, `node scripts/snapshot.mjs <url> original.html --dark` lalu bandingkan `original.live.png`; kalau screenshot, susun ulang jadi satu HTML statis.
2. Audit dengan `references/signs.md`: catat tiap tanda + lokasinya; baca `rtl.md`/`cjk.md` dulu bila layar RTL atau CJK.
3. Tentukan bobot: heavy slop (proses penuh), light slop (polish saja, ikuti merek yang ada), atau no slop (bilang terus terang, usul 2-3 perbaikan kecil).
4. Tulis arah 5 baris dan BERHENTI — tunjukkan audit + arah ke user, tunggu jawaban sebelum mengedit.
5. Kerjakan 9 pass berurutan (spacing -> copy -> ... -> type -> visuals -> motion); selesaikan satu pass di seluruh layar sebelum lanjut.
6. Render ulang, bandingkan dengan daftar audit, perbaiki sisa; laporkan arah + perubahan per pass.

## Perintah nyata

```bash
node scripts/snapshot.mjs https://example.com original.html --dark
node scripts/snapshot.mjs original.html render-1.html "pass 1 spacing"
node scripts/snapshot.mjs render-1.html render-2.html "pass 2 copy" --width 1440 --height 810
ls -1 original.live.png original.html render-1.html
# cari tanda slop cepat di kode
rg -n 'animate-(pulse|ping)|transition-all|hover:scale|bg-gradient' src | head -20
rg -n 'font-family' src | head
```

## Jebakan

- Langsung mengedit sebelum arah disetujui -> ganti arah berarti ulang semua; tunggu jawaban user.
- Mengganti dekorasi dengan dekorasi lain (glass/grain/noise/neon/bento) -> masih slop; hapus, jangan tukar tren.
- Mengubah nama produk, logo asli, fitur, atau urutan bagian -> dilarang; logo slop digambar ulang datar, bukan diganti nama.
- Mengarang fitur, klaim, atau data untuk mengisi halaman -> dilarang; konten placeholder boleh diganti yang bermakna.
- Motion yang muncul tanpa menjelaskan apa pun (`animate-pulse` pada hal statis, shimmer, parallax) -> hapus; animasi lebar/tinggi/top/left bikin stutter.
- Render lebih dari 3 kali dalam satu run -> boros; snapshot secukupnya.
- Memakai satu arah visual yang sama untuk semua produk -> arah yang menentukan palet/tipe, bukan kebiasaan.


## 3. Icons

- Every emoji used as an icon or as decoration in a label becomes a line icon from one set. Use the set the project already has, otherwise lucide.
- One size and one stroke everywhere, 16 or 18px with a 1.5 stroke.
- Icons take the color of their text role, usually secondary or muted. They never get their own colors.
- The icon box has the same width in every row and the gap to the label is fixed, 8 or 10, so labels align.
- Drop icons that add nothing, like an emoji in every card title or before every section label. Categories that need color get a small status dot.

## 5. Type

- Choose type for the character in the direction, from the families in the tokens. Keep the project's font when it is part of a real brand. A default like Inter that nobody chose may be swapped when another family fits the character better. One family for the interface, plus at most one partner from any row of the tokens, a mono for figures and meta or a display face for large headlines.
- A few sizes from a scale and two weights, 400 and 500, with 600 at most for rare emphasis. No 700 to 900 headings, no gradient text.
- Hierarchy comes from size and color, not from weight.
- Sentence case everywhere. Labels like `NAVIGATION` or `PAID THIS MONTH` with wide tracking become `Navigation` and `Paid this month`.
- Small text never gets negative letter spacing. Readability on small text means bigger, a bit bolder or slightly looser. Tight tracking is only for large display text.
- Numbers use `tabular-nums` and one format across the screen. If one figure is `$48,210`, the next is not `$124,860.40`.
- No italic for emphasis.

## 9. Motion

- Remove motion that loops for no reason, like `animate-pulse` or `animate-ping` on things that are not live, shimmer on headings, breathing glows, floating elements and parallax.
- Remove `transition-all`, bouncy springs, `hover:scale` on cards and anything that moves more than a few pixels on hover.
- Keep motion that explains something. A hover is a quick color or surface change, a press is a tiny scale down, a menu fades and rises a few pixels from where it opens, a changed number tweens.
- Transition color, background, border, opacity and transform, and name them, like `transition-colors` or `transition-[transform,opacity]` in Tailwind, instead of a catch all. Never animate width, height, top, left, margins or large blurs, they stutter on weak devices.
- One easing curve and a few durations across the screen, from the tokens. Short for feedback, a little longer for things that enter.
- At most one entrance on load, a short fade and rise for the main content with a small stagger. Not every card flying in from a different side.

## Do not

- Do not rename the product, even when the name has AI in it. Keep a real logo as it is. When the logo itself is slop, like an emoji or a sparkle in a gradient tile, redraw it flat: the wordmark alone in the new type, or a simple glyph from the product's idea in one solid color. Never a glossy or gradient ball, a glow or a gradient tile, those read as AI at first sight.
- Do not change what the product is. Keep its features, content and the order of sections unless the user asks for more. Placeholder content that means nothing may be replaced with content that does.
- Do not replace removed decoration with new decoration, and do not swap one trend for another like glass, grain, noise, neon or bento grids.
- Do not invent features, claims or data.
- Do not fall back to the same look for every product. The direction decides the palette tint, type and visual, not habit.

## Verifikasi

- Jalankan `scripts/snapshot.mjs` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/story-video.md` — Story video
- `references/run-it.md` — Run it
- `references/6-layout.md` — 6. Layout
- `references/7-details.md` — 7. Details
- `references/2-color.md` — 2. Color
- `references/8-visuals.md` — 8. Visuals
- `references/checklist.md` — Checklist
- `references/direction.md` — Direction

## Rujukan lanjutan

- `references/1-spacing.md`
- `references/when-to-use.md`
- `references/4-copy.md`
- `references/what-good-looks-like.md`

## Sumber

- https://lucide.dev/icons/ — set ikon garis yang dipakai menggantikan emoji
- https://m3.material.io/styles/motion/overview — prinsip motion yang menjelaskan perubahan
- https://github.com/anthropics/skills — pola bundel skill dan struktur referensi
