---
name: design-md
description: "Use when authoring or linting Google DESIGN.md tokens."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# DESIGN.md Skill

DESIGN.md is Google's open spec (Apache-2.0, `google-labs-code/design.md`) for
describing a visual identity to coding agents. One file combines:

- **YAML front matter** — machine-readable design tokens (normative values)
- **Markdown body** — human-readable rationale, organized into canonical sections

Tokens give exact values. Prose tells agents *why* those values exist and how to
apply them. The CLI (`npx @google/design.md`) lints structure + WCAG contrast,
diffs versions for regressions, and exports to Tailwind or W3C DTCG JSON.

## Pemicu

- Pengguna minta file DESIGN.md, design token, atau spesifikasi design system.
- Perlu UI/brand konsisten lintas proyek/alat, atau mem-port style guide ke format yang dibaca agen.
- Pengguna menempel DESIGN.md dan minta lint, diff, export, atau extend.
- Butuh validasi kontras/WCAG pada palet warna.

**Bukan untuk:** inspirasi visual/contoh layout (`popular-web-designs`); proses dan rasa untuk artefak HTML sekali pakai (`claude-design`); setup token Tailwind murni tanpa spec (`ui-setup`).

## When to use this skill

- User asks for a DESIGN.md file, design tokens, or a design system spec
- User wants consistent UI/brand across multiple projects or tools
- User pastes an existing DESIGN.md and asks to lint, diff, export, or extend it
- User asks to port a style guide into a format agents can consume
- User wants contrast / WCAG accessibility validation on their color palette

For purely visual inspiration or layout examples, use `popular-web-designs`
instead. For *process and taste* when designing a one-off HTML artifact
from scratch (prototype, deck, landing page, component lab), use
`claude-design`. This skill is for the *formal spec file* itself.


## File anatomy

```md
---
version: alpha
name: Heritage
description: Architectural minimalism meets journalistic gravitas.
colors:
  primary: "#1A1C1E"
  secondary: "#6C7278"
  tertiary: "#B8422E"
  neutral: "#F7F5F2"
typography:
  h1:
    fontFamily: Public Sans
    fontSize: 3rem
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.02em"
  body-md:
    fontFamily: Public Sans
    fontSize: 1rem
rounded:
  sm: 4px
  md: 8px
  lg: 16px
spacing:
  sm: 8px
  md: 16px
  lg: 24px
components:
  button-primary:
    backgroundColor: "{colors.tertiary}"
    textColor: "#FFFFFF"
    rounded: "{rounded.sm}"
    padding: 12px
  button-primary-hover:
    backgroundColor: "{colors.primary}"
---

## Overview

Architectural Minimalism meets Journalistic Gravitas...

## Colors

- **Primary (#1A1C1E):** Deep ink for headlines and core text.
- **Tertiary (#B8422E):** "Boston Clay" — the sole driver for interaction.

## Typography

Public Sans for everything except small all-caps labels...

## Components

`button-primary` is the only high-emphasis action on a page...
```

## Token types

| Type | Format | Example |
|------|--------|---------|
| Color | any CSS color (hex, `rgb()`, `oklch()`, named) | `"#1A1C1E"`, `"oklch(62% 0.18 250)"` |
| Dimension | number + unit (`px`, `em`, `rem`) | `48px`, `-0.02em` |
| Token reference | `{path.to.token}` | `{colors.primary}` |
| Typography | object with `fontFamily`, `fontSize`, `fontWeight`, `lineHeight`, `letterSpacing`, `fontFeature`, `fontVariation` | see above |

Component property whitelist: `backgroundColor`, `textColor`, `typography`,
`rounded`, `padding`, `size`, `height`, `width`. Variants (hover, active,
pressed) are **separate component entries** with related key names
(`button-primary-hover`), not nested.

## Canonical section order

Sections are optional, but present ones should appear in this order. The
linter flags out-of-order sections (`section-order`, warning) and duplicate
headings — consumers per the spec reject duplicates, so fix both before
returning the file.

1. Overview (alias: Brand & Style)
2. Colors
3. Typography
4. Layout (alias: Layout & Spacing)
5. Elevation & Depth (alias: Elevation)
6. Shapes
7. Components
8. Do's and Don'ts

Unknown sections are preserved, not errored. Unknown token names are accepted
if the value type is valid. Unknown component properties produce a warning.

## Workflow: authoring a new DESIGN.md

1. **Ask the user** (or infer) the brand tone, accent color, and typography
   direction. If they provided a site, image, or vibe, translate it to the
   token shape above.
2. **Write `DESIGN.md`** in their project root using `write_file`. Always
   include `name:` and `colors:`; other sections optional but encouraged.
3. **Use token references** (`{colors.primary}`) in the `components:` section
   instead of re-typing hex values. Keeps the palette single-source.
4. **Lint it** (see below). Fix any broken references or WCAG failures
   before returning.
5. **If the user has an existing project**, also write Tailwind or DTCG
   exports next to the file (`tailwind.theme.json`, `tokens.json`).

## Pitfalls

- **Don't nest component variants.** `button-primary.hover` is wrong;
  `button-primary-hover` as a sibling key is right.
- **Hex colors must be quoted strings.** YAML will otherwise choke on `#` or
  truncate values like `#1A1C1E` oddly.
- **Negative dimensions need quotes too.** `letterSpacing: -0.02em` parses as
  a YAML flow — write `letterSpacing: "-0.02em"`.
- **Section order matters even though the linter only warns.** If the user
  gives you prose in a random order, reorder it to match the canonical list
  before saving — spec-compliant consumers expect it.
- **Typography sub-property typos are silently dropped.** As of CLI 0.3.0 a
  typo like `fontwight:` produces no finding and the value vanishes from
  exports — double-check sub-property names against the schema
  (`fontFamily`, `fontSize`, `fontWeight`, `lineHeight`, `letterSpacing`,
  `fontFeature`, `fontVariation`).
- **`version: alpha` is the current spec version** (as of Jul 2026, CLI
  0.3.0). The spec is marked alpha — watch for breaking changes.
- **Token references resolve by dotted path.** `{colors.primary}` works;
  `{primary}` does not.

## Spec source of truth

- Repo: https://github.com/google-labs-code/design.md (Apache-2.0)
- CLI: `@google/design.md` on npm
- License of generated DESIGN.md files: whatever the user's project uses;
  the spec itself is Apache-2.0.

## Indeks berkas pendukung

- `templates/starter.md` — Overview

## Alur kerja

1. Tanya/infer nada brand, warna aksen, arah tipografi; terjemahkan ke bentuk token.
2. Tulis `DESIGN.md` di root proyek dengan `write_file`; minimal `name:` dan `colors:`.
3. Di `components:`, pakai referensi `{colors.primary}` alih-alih hex berulang.
4. Lint; perbaiki referensi rusak, urutan section, dan kegagalan kontras sebelum dikembalikan.
5. Bila proyek sudah ada, tulis juga ekspor Tailwind/DTCG di sebelah file.
6. Verifikasi: lint ulang bersih, ekspor terbaca, diff tidak menunjukkan regresi tak sengaja.

## Perintah nyata

```bash
npx -y @google/design.md lint DESIGN.md
npx -y @google/design.md diff DESIGN.md DESIGN-v2.md
npx -y @google/design.md export --format json-tailwind DESIGN.md > tailwind.theme.json
npx -y @google/design.md export --format css-tailwind DESIGN.md > theme.css
npx -y @google/design.md export --format dtcg DESIGN.md > tokens.json
npx -y @google/design.md spec --rules-only --format json
npx -y -p @google/design.md designmd lint DESIGN.md   # Windows: bin `design.md` bentrok
```

## Jebakan

Daftar lengkap ada di bagian Pitfalls di atas; yang paling sering kena:

- Jangan nested varian: `button-primary-hover` sibling, bukan `button-primary.hover`.
- Hex wajib dikutip (`"#1A1C1E"`); YAML bisa memotong/mengeluh pada `#`.
- Dimensi negatif wajib dikutip (`letterSpacing: "-0.02em"`).
- Urutan section kanonik meski linter hanya warning; duplikat heading ditolak consumer.
- Typo sub-properti tipografi (mis. `fontwight:`) dibuang diam-diam di CLI 0.3.0.
- Referensi token memakai jalur bertitik: `{colors.primary}` jalan, `{primary}` tidak.
- `version: alpha` masih spec saat ini; waspadai breaking change.
- Format ekspor `json-tailwind`/`css-tailwind`, bukan `tailwind`.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/workflow-lint-diff-export.md` — Workflow: lint / diff / export

## Sumber

- https://github.com/google-labs-code/design.md — spesifikasi DESIGN.md (Apache-2.0)
- https://www.npmjs.com/package/@google/design.md — CLI lint/diff/export
- https://www.w3.org/TR/WCAG22/ — ambang kontras yang divalidasi linter
- https://tr.designtokens.org/format/ — format DTCG untuk ekspor `tokens.json`
