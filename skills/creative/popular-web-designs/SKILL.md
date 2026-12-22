---
name: popular-web-designs
description: "Use when styling HTML/CSS after real brand design systems."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Popular Web Designs

54 real-world design systems ready for use when generating HTML/CSS. Each template captures a
site's complete visual language: color palette, typography hierarchy, component styles, spacing
system, shadows, responsive behavior, and practical agent prompts with exact CSS values.

## When to Use

- A user names a brand or site look ("halaman ala Linear", "landing seperti Stripe", "dashboard
  Vercel") and wants a rendered HTML/CSS artifact, not a moodboard.
- A local HTML page needs a complete visual language (palette, type scale, spacing, shadows,
  responsive rules) instead of a generic Tailwind starter.
- You must show how two to four known brands would style the same screen, then pick one.
- Bukan untuk: memilih arah desain orisinal tanpa acuan merek (pakai `claude-design`);
  menulis spesifikasi token DESIGN.md formal (pakai `design-md`); memakai logo, foto, atau font
  proprietary milik merek — template hanya memberi token visual, bukan lisensi aset.

## Related design skills

- **`claude-design`** — use for the design *process and taste* (scoping a brief,
  producing variants, verifying a local HTML artifact, avoiding AI-design slop).
  Pair it with this skill when the user wants a thoughtfully-designed page styled
  after a known brand: `claude-design` drives the workflow, this skill supplies
  the visual vocabulary.
- **`design-md`** — use when the deliverable is a formal DESIGN.md token spec
  file, not a rendered artifact.

## Alur kerja

1. Tentukan jenis halaman (marketing, docs, dashboard, dark UI) lalu pilih 1–3 kandidat dari
   tabel **Choosing a Design** di bawah.
2. Pastikan file template ada — nama file memakai domain (`linear.app.md`, bukan `linear.md`).
3. Baca 9 bagian template (Visual Theme, Color Palette, Typography, Components, Layout, Depth,
   Do's and Don'ts, Responsive, Agent Prompt Guide).
4. Salin token ke `:root`, lalu tulis HTML utuh dengan `write_file`.
5. Sajikan lewat HTTP lokal dan ambil screenshot; periksa hierarki huruf, kontras teks kecil,
   dan fallback font sebelum menyatakan selesai.

## How to Use

1. Pick a design from the catalog below
2. Load it: `skill_view(name="popular-web-designs", file_path="templates/<site>.md")`
3. Use the design tokens and component specs when generating HTML
4. Pair with the `generative-widgets` skill to serve the result via cloudflared tunnel

Each template includes a **Hermes Implementation Notes** block at the top with:
- CDN font substitute and Google Fonts `<link>` tag (ready to paste)
- CSS font-family stacks for primary and monospace
- Reminders to use `write_file` for HTML creation and `browser_vision` for verification

## HTML Generation Pattern

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Page Title</title>
  <!-- Paste the Google Fonts <link> from the template's Hermes notes -->
  <link href="https://fonts.googleapis.com/css2?family=..." rel="stylesheet">
  <style>
    /* Apply the template's color palette as CSS custom properties */
    :root {
      --color-bg: #ffffff;
      --color-text: #171717;
      --color-accent: #533afd;
      /* ... more from template Section 2 */
    }
    /* Apply typography from template Section 3 */
    body {
      font-family: 'Inter', system-ui, sans-serif;
      color: var(--color-text);
      background: var(--color-bg);
    }
    /* Apply component styles from template Section 4 */
    /* Apply layout from template Section 5 */
    /* Apply shadows from template Section 6 */
  </style>
</head>
<body>
  <!-- Build using component specs from the template -->
</body>
</html>
```

Write the file with `write_file`, serve with the `generative-widgets` workflow (cloudflared tunnel),
and verify the result with `browser_vision` to confirm visual accuracy.

## Perintah nyata

```bash
T=/root/.hermes/skills/creative/popular-web-designs/templates
ls "$T" | wc -l                                   # 54 template
ls "$T" | sed 's/\.md$//' | tr '\n' ' '           # daftar nama, cek ejaan
grep -n '^## ' "$T/linear.app.md"                 # 9 bagian per template
sed -n '36,78p' "$T/linear.app.md"                 # section 2: palette & roles
grep -n 'fonts.googleapis.com' "$T/linear.app.md"  # link font siap tempel
python3 -m http.server 8080 --directory /tmp/out     # serve hasil
curl -sI http://127.0.0.1:8080/index.html | head -1
```

Hermes: `skill_view(name="popular-web-designs", file_path="templates/stripe.md")`.

## Font Substitution Reference

Most sites use proprietary fonts unavailable via CDN. Each template maps to a Google Fonts
substitute that preserves the design's character. Common mappings:

| Proprietary Font | CDN Substitute | Character |
|---|---|---|
| Geist / Geist Sans | Geist (on Google Fonts) | Geometric, compressed tracking |
| Geist Mono | Geist Mono (on Google Fonts) | Clean monospace, ligatures |
| sohne-var (Stripe) | Source Sans 3 | Light weight elegance |
| Berkeley Mono | JetBrains Mono | Technical monospace |
| Airbnb Cereal VF | DM Sans | Rounded, friendly geometric |
| Circular (Spotify) | DM Sans | Geometric, warm |
| figmaSans | Inter | Clean humanist |
| Pin Sans (Pinterest) | DM Sans | Friendly, rounded |
| NVIDIA-EMEA | Inter (or Arial system) | Industrial, clean |
| CoinbaseDisplay/Sans | DM Sans | Geometric, trustworthy |
| UberMove | DM Sans | Bold, tight |
| HashiCorp Sans | Inter | Enterprise, neutral |
| waldenburgNormal (Sanity) | Space Grotesk | Geometric, slightly condensed |
| IBM Plex Sans/Mono | IBM Plex Sans/Mono | Available on Google Fonts |
| Rubik (Sentry) | Rubik | Available on Google Fonts |

When a template's CDN font matches the original (Inter, IBM Plex, Rubik, Geist), no
substitution loss occurs. When a substitute is used (DM Sans for Circular, Source Sans 3
for sohne-var), follow the template's weight, size, and letter-spacing values closely —
those carry more visual identity than the specific font face.

## Choosing a Design

Match the design to the content:

- **Developer tools / dashboards:** Linear, Vercel, Supabase, Raycast, Sentry
- **Documentation / content sites:** Mintlify, Notion, Sanity, MongoDB
- **Marketing / landing pages:** Stripe, Framer, Apple, SpaceX
- **Dark mode UIs:** Linear, Cursor, ElevenLabs, Warp, Superhuman
- **Light / clean UIs:** Vercel, Stripe, Notion, Cal.com, Replicate
- **Playful / friendly:** PostHog, Figma, Lovable, Zapier, Miro
- **Premium / luxury:** Apple, BMW, Stripe, Superhuman, Revolut
- **Data-dense / dashboards:** Sentry, Kraken, Cohere, ClickHouse
- **Monospace / terminal aesthetic:** Ollama, OpenCode, x.ai, VoltAgent

## Jebakan

- **Nama file ≠ nama merek di tabel.** `linear.app.md`, `cal.md`, `replicate.md`; jangan mengarang
  `linear.md`. Cek dengan `ls` sebelum `skill_view`.
- **Font proprietary tidak boleh dipaksakan.** Template menuliskan `font-family: sohne-var` di
  prosa; pasang Google Fonts substitute dari Hermes notes dan selalu sertakan fallback sistem.
- **Section 2 adalah identitas.** Mengganti accent hex ke warna default Tailwind membuat hasil
  kehilangan kemiripan walau layout benar.
- **Tidak ada aset gambar/logo di template.** Hero full-bleed butuh placeholder sendiri; jangan
  mengunduh logo merek dan mengklaim sebagai hasil.
- **Mode gelap harus di `:root`.** Mengganti `--color-bg` hanya di kelas `.dark` menyisakan body
  putih di atas viewport.
- **Kontras teks kecil.** Palet marketing sering lolos untuk headline 64px tetapi gagal untuk
  body 14px; cek rasio sebelum mengklaim aksesibel.

## Sumber

- https://hermes-agent.nousresearch.com/docs/user-guide/skills/bundled/creative/creative-popular-web-designs
- https://github.com/NousResearch/hermes-agent/blob/main/skills/creative/popular-web-designs/SKILL.md
- https://github.com/VoltAgent/awesome-design-md
- https://fonts.google.com

## Verifikasi

- Jalankan `ls "$T" | wc -l` → 54 dan pastikan template yang dipakai ada di daftar.
- Serve hasil lalu buka di browser: screenshot harus menunjukkan palet dan font substitute,
  bukan fallback Times New Roman.
- Uji satu halaman dengan nama template salah (`templates/tidak-ada.md`) — harus gagal, bukan
  diam-diam memakai template lain.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/design-catalog.md` — Design Catalog
