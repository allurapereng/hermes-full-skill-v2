---
name: sketch
description: "Use when sketching 2-3 throwaway HTML UI variants."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Sketch

## Pemicu

- Pengguna bilang "sketch this screen", "show me what X could look like", "compare layout A vs B", "2-3 takes", "mockup dulu".
- Butuh arah desain sebelum berkomitmen, dibuat sebagai HTML sekali pakai untuk dibandingkan.
- Sketsa sudah ada dan pengguna bertanya "apa yang harus di-sketch berikutnya" (frontier mode).

**Bukan untuk:** komponen produksi/poleran (`claude-design`); diagram (`excalidraw`, `architecture-diagram`); desain yang sudah terkunci, langsung bangun; deck slide (`frontend-slides`).

## When to Use
Throwaway HTML mockups: 2-3 design variants to compare.

Use this skill when the user wants to **see a design direction before committing** to one — exploring a UI/UX idea as disposable HTML mockups. The point is to generate 2-3 interactive variants so the user can compare visual directions side-by-side, not to produce shippable code.

Load this when the user says things like "sketch this screen", "show me what X could look like", "compare layout A vs B", "give me 2-3 takes on this UI", "let me see some variants", "mockup this before I build".


## When NOT to use this

- User wants a production component — use `claude-design` or build it properly
- User wants a polished one-off HTML artifact (landing page, deck) — `claude-design`
- User wants a diagram — `excalidraw`, `architecture-diagram`
- The design is already locked — just build it

## If the user has the full GSD system installed

If `gsd-sketch` shows up as a sibling skill (installed via `npx get-shit-done-cc --hermes`), you can use **`gsd-sketch`** for the fuller workflow: persistent `.planning/sketches/` with MANIFEST, frontier mode analysis, consistency audits across past sketches, and integration with the rest of GSD. This skill is the lightweight standalone version — one-off sketching without the state machinery.

> **Note:** The upstream GSD project ([gsd-build/get-shit-done](https://github.com/gsd-build/get-shit-done)) is **archived / no longer maintained** on GitHub. The npm package (`get-shit-done-cc`) still installs, but treat it as an archived community project — this standalone `sketch` skill is the maintained path and needs nothing extra.

## Variant: {stance name}

### Design stance
One sentence on the principle driving this variant.

### Key choices
- Layout: ...
- Typography: ...
- Color: ...
- Interaction: ...

### Trade-offs
- Strong at: ...
- Weak at: ...

### Best for
- The kind of user or use case this variant actually serves
```

### 5. Head-to-head

After all variants are built, present them as a comparison. Don't just list — **opinionate**:

```markdown
## Three takes on the home screen

| Dimension | Calm editorial | Utilitarian dense | Playful split |
|-----------|----------------|-------------------|---------------|
| Density   | Low            | High              | Medium        |
| Primary action visibility | Low | High | Medium |
| Scan-ability | High | Medium | Low |
| Feel | Calm, trusted | Sharp, tool-like | Inviting, energetic |

**My take:** Utilitarian dense for power users, calm editorial for content-forward audiences. Playful split is weakest — tries to do both and commits to neither.
```

Let the user pick a winner, or combine two into a hybrid, or ask for another round.

## Theming (when the project has a visual identity)

If the user has an existing theme (colors, fonts, tokens), put shared tokens in `sketches/themes/tokens.css` and `@import` them in each variant. Keep tokens minimal:

```css
/* sketches/themes/tokens.css */
:root {
  --color-bg: #fafafa;
  --color-fg: #1a1a1a;
  --color-accent: #0066ff;
  --color-muted: #666;
  --radius: 8px;
  --font-display: "Inter", sans-serif;
  --font-body: -apple-system, BlinkMacSystemFont, sans-serif;
}
```

Don't over-tokenize a throwaway sketch — three colors and one font is usually enough.

## Interactivity bar

A sketch is interactive enough when the user can:

1. **Click a primary action** and something visible happens (state change, modal, toast, navigation feint)
2. **See one meaningful state transition** (filter a list, toggle a mode, open/close a panel)
3. **Hover recognizable affordances** (buttons, rows, tabs)

More than that is over-engineering a throwaway. Less than that is a screenshot.

## Frontier mode (picking what to sketch next)

If sketches already exist and the user says "what should I sketch next?":

- **Consistency gaps** — two winning variants from different sketches made independent choices that haven't been composed together yet
- **Unsketched screens** — referenced but never explored
- **State coverage** — happy path sketched, but not empty / loading / error / 1000-items
- **Responsive gaps** — validated at one viewport; does it hold at mobile / ultrawide?
- **Interaction patterns** — static layouts exist; transitions, drag, scroll behavior don't

Propose 2-4 named candidates. Let the user pick.

## Output

- Create `sketches/` (or `.planning/sketches/` if the user is using GSD conventions) in the repo root
- One subdir per variant: `NNN-stance-name/index.html` + `README.md`
- Tell the user how to open them: `open sketches/001-calm-editorial/index.html` on macOS, `xdg-open` on Linux, `start` on Windows
- Keep variants disposable — a sketch that you felt the need to preserve should be promoted into real project code, not curated as an asset

**Typical tool sequence for one variant:**

```
terminal("mkdir -p sketches/001-calm-editorial")
write_file("sketches/001-calm-editorial/index.html", "<!doctype html>...")
write_file("sketches/001-calm-editorial/README.md", "## Variant: Calm editorial\n...")
browser_navigate(url="file://$(pwd)/sketches/001-calm-editorial/index.html")
browser_vision(question="How does this look? Any obvious layout issues?")
```

Repeat for each variant, then present the comparison table.

## Attribution

Adapted from the GSD (Get Shit Done) project's `/gsd-sketch` workflow — MIT © 2025 Lex Christopherson ([gsd-build/get-shit-done](https://github.com/gsd-build/get-shit-done)). The upstream GSD repo is now **archived/unmaintained** on GitHub; the `get-shit-done-cc` npm package still installs (`npx get-shit-done-cc --hermes --global`) and ships persistent sketch state, theme/variant pattern references, and consistency-audit workflows, but treat it as an archived community project.

## Alur kerja

1. Pilih 2-3 stance yang benar-benar berbeda (mis. calm editorial, utilitarian dense, playful split).
2. Buat folder `sketches/NNN-stance-name/` per varian.
3. Tulis `index.html` mandiri + `README.md` (stance, key choices, trade-off, best for).
4. Pastikan bar interaktivitas: aksi utama bereaksi, satu transisi state, hover pada affordance.
5. Buka di browser (`file://` atau server lokal), ukur/screenshot untuk memeriksa.
6. Sajikan tabel head-to-head + opini pemenang; biarkan pengguna memilih/hybrid/putaran baru.

## Perintah nyata

```bash
mkdir -p sketches/001-calm-editorial
xdg-open sketches/001-calm-editorial/index.html
python3 -m http.server 8765 --directory sketches
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8765/001-calm-editorial/index.html
find sketches -maxdepth 2 -name index.html | sort
```

## Jebakan

Daftar lengkap ada di bagian Output dan Interactivity bar; yang paling sering kena:

- Sketsa bukan kode shippable; jangan tambah build step/framework.
- Lebih dari 3 varian membingungkan; kurang dari 3 tidak memberi pilihan nyata.
- Interaktivitas berlebih = over-engineering; kurang = cuma screenshot.
- Token tema minimal (3 warna + 1 font); jangan tokenize berlebihan.
- Jangan kurasi sketsa sebagai aset; yang layak dipromosikan ke kode proyek.
- Sajikan tabel dengan opini, bukan daftar netral.
- Upstream GSD diarsipkan; jangan andalkan `npx get-shit-done-cc` untuk alur ini.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/core-method.md` — Core method

## Sumber

- https://github.com/gsd-build/get-shit-done — asal workflow `gsd-sketch` (diarsipkan)
- https://developer.mozilla.org/en-US/docs/Web/HTML — elemen/atribut HTML mandiri untuk mockup
- https://www.w3.org/WAI/WCAG22/quickref/ — cek kontras/aksesibilitas cepat saat membandingkan varian
