# Remotion skills vs HyperFrames — memilih runtime

## Ringkas

| Aspek | HyperFrames (heygen-com/hyperframes) | Remotion (remotion-dev/skills) |
| --- | --- | --- |
| Sumber scene | HTML + CSS + GSAP, tanpa React | React/TSX (`<Composition>`, `useCurrentFrame`) |
| Cara render | CLI `npx hyperframes render` (seek timeline frame-by-frame → deterministik) | `@remotion/cli` / `npx remotion render` |
| Instal | `npm install hyperframes` (satu CLI) | perlu proyek Remotion + skills terpisah |
| Distribusi skill | `npx skills add heygen-com/hyperframes` / plugin agent | `npx remotion skills add` atau `npx skills add remotion-dev/skills` |
| Repo berisi kode runtime? | Ya (engine + producer) | Tidak — repo ini **hanya** skill markdown |

## 14 skill di remotion-dev/skills (semua `SKILL.md`)

`remotion-best-practices` (router, "encompasses all other skills"), `remotion-create`, `remotion-markup`,
`remotion-studio`, `remotion-captions`, `remotion-docs`, `remotion-elements`, `remotion-interactivity`,
`remotion-license`, `remotion-maps`, `remotion-multimedia`, `remotion-render`, `remotion-saas`,
`remotion-upgrade`. Masing-masing punya `REFERENCE.md` — total 255 berkas / 165 `.md` / 2.0 MB.

Frontmatter satu skill (verbatim dari `skills/remotion-markup/SKILL.md`):

```yaml
name: remotion-markup
description: Content, animation and effects best practices
version: 4.0.549
```

Aturan verbatim dari `skills/remotion-best-practices/SKILL.md`:

> ## Preserve user changes
> Users may make edits in the code outside of the conversation.
> If you detect a surprising change made in the meanwhile, don't overwrite it, assume it was intentional or ask for confirmation.

Konvensi istilah di skill Remotion: `MUST` = wajib, `SHOULD` = rekomendasi, `MAY` = opsional, `CAN` = kapabilitas.

## Kontrak komposisi HyperFrames yang sudah terbukti render

Aturan minimum (dari `docs/guides/hyperframes-vs-remotion.mdx`, diterapkan sukses di VPS):

1. Root punya `data-composition-id`, dan idealnya `data-width`/`data-height`/`data-duration`/`data-fps`.
2. Tiap elemen ber-timing membawa `class="clip"`, `id`, `data-start`, `data-duration`, `data-track-index`.
3. Timeline dibuat `paused: true` dan didaftarkan: `window.__timelines["<composition-id>"] = tl;`
   (lewati ini → frame beku tanpa gerak; komposisi statis → tambah `data-no-timeline`).
4. `data-track-index` hanya untuk lane editor; urutan gambar pakai CSS `z-index`.

Contoh statis minimal yang lint-nya `0 errors, 0 warnings` dan render-nya menghasilkan MP4 2 s:

```html
<div id="stage" data-composition-id="title-card" data-start="0" data-no-timeline
     data-width="1280" data-height="720" data-duration="2" data-fps="30">
  <div id="card" class="clip" data-start="0" data-duration="2" data-track-index="0">
    <span id="title">HERMES</span>
  </div>
</div>
```
