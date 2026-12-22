---
name: concept-diagrams
description: "Use when generating flat educational SVG diagrams as HTML."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- svg
- diagram
- education
- html
triggers:
- butuh diagram konsep fisika/kimia/matematika/biologi
- diagram alur, anatomi, floor plan, atau hub-spoke
- visual pendidikan SVG mandiri dengan mode terang/gelap
dependencies:
- templates/template.html
- browser untuk pratinjau
metadata:
  hermes:
    category: creative
---

# Concept Diagrams

## When to Use
Generate flat, minimal educational SVG visuals as HTML.

Generate production-quality SVG diagrams with a unified flat, minimal design system. Output is a single self-contained HTML file that renders identically in any modern browser, with automatic light/dark mode.

- Perlu diagram pendidikan (fisika, kimia, anatomi, mekanisme, alur) yang tajam dan datar.
- Butuh HTML mandiri dengan mode terang/gelap, tanpa dependensi atau server.

- Bukan untuk: diagram arsitektur cloud/software bergaya tech gelap (`architecture-diagram`), sketsa papan tulis tangan (`excalidraw`), explainer animasi/video (`manim-video`, `ascii-video`), bagan data statistik berat (`matplotlib`), atau ilustrasi editorial non-diagram (`illustration-arsenal`).

## Scope

**Best suited for:**
- Physics setups, chemistry mechanisms, math curves, biology
- Physical objects (aircraft, turbines, smartphones, mechanical watches, cells)
- Anatomy, cross-sections, exploded layer views
- Floor plans, architectural conversions
- Narrative journeys (lifecycle of X, process of Y)
- Hub-spoke system integrations (smart city, IoT networks, electricity grids)
- Educational / textbook-style visuals in any domain
- Quantitative charts (grouped bars, energy profiles)

**Look elsewhere first for:**
- Dedicated software / cloud infrastructure architecture with a dark tech aesthetic (consider `architecture-diagram` if available)
- Hand-drawn whiteboard sketches (consider `excalidraw` if available)
- Animated explainers or video output (consider an animation skill)

If a more specialized skill is available for the subject, prefer that. If none fits, this skill can serve as a general-purpose SVG diagram fallback — the output will carry the clean educational aesthetic described below, which is a reasonable default for almost any subject.

## Alur kerja

1. **Pilih tipe diagram** (lihat Diagram Types dan `references/diagram-types.md`).
2. **Tata letak komponen** dengan aturan Design System (grid x=40..640, lebar kotak dari panjang label).
3. **Tulis SVG** memakai kelas `c-*`, `t/ts/th`, marker panah, tanpa gradient/shadow.
4. **Bungkus** dengan `templates/template.html` — tempel SVG di `<!-- PASTE SVG HERE -->`.
5. **Simpan** satu file `.html` mandiri (mis. `./sn2-mechanism.html`), tanpa server.
6. **Validasi** lewat checklist 12 butir di bawah sebelum menyerahkan.
7. **Verifikasi render** dengan membuka file di browser (atau `xdg-open`), cek mode terang/gelap.

## Workflow

1. Decide on the diagram type (see Diagram Types below).
2. Lay out components using the Design System rules.
3. Write the full HTML page using `templates/template.html` as the wrapper — paste your SVG where the template says `<!-- PASTE SVG HERE -->`.
4. Save as a standalone `.html` file (for example `~/my-diagram.html` or `./my-diagram.html`).
5. User opens it directly in a browser — no server, no dependencies.

Optional: if the user wants a browsable gallery of multiple diagrams, see "Local Preview Server" at the bottom.

Load the HTML template:
```
skill_view(name="concept-diagrams", file_path="templates/template.html")
```

The template embeds the full CSS design system (`c-*` color classes, text classes, light/dark variables, arrow marker styles). The SVG you generate relies on these classes being present on the hosting page.

---

## Validation Checklist

Before finalizing any SVG, verify ALL of the following:

1. Every `<text>` has class `t`, `ts`, or `th`.
2. Every `<text>` inside a box has `dominant-baseline="central"`.
3. Every connector `<path>` or `<line>` used as arrow has `fill="none"`.
4. No arrow line crosses through an unrelated box.
5. `box_width >= (longest_label_chars × 8) + 48` for 14px text.
6. `box_width >= (longest_label_chars × 6.5) + 48` for 12px text.
7. ViewBox height = bottom-most element + 40px.
8. All content stays within x=40 to x=640.
9. Color classes (`c-*`) are on `<g>` or shape elements, never on `<path>` connectors.
10. Arrow `<defs>` block is present.
11. No gradients, shadows, blur, or glow effects.
12. Stroke width is 0.5px on all node borders.

## Perintah kunci

```bash
# pratinjau file mandiri
xdg-open ./sn2-mechanism.html        # Linux
open ./sn2-mechanism.html            # macOS

# galeri lokal (opsional): hanya loopback, port dipilih OS
mkdir -p .diagrams/sn2-mechanism
cd .diagrams && python3 -c "
import http.server, socketserver
with socketserver.TCPServer(('127.0.0.1', 0), http.server.SimpleHTTPRequestHandler) as s:
    print(f'Serving at http://127.0.0.1:{s.server_address[1]}/')
    s.serve_forever()
"

# cek cepat: tidak ada gradient/shadow dan semua teks punya kelas
grep -c '<linearGradient\|filter=' sn2-mechanism.html
grep -o '<text[^>]*>' sn2-mechanism.html | grep -vc 'class='
```

---

## Output & Preview

### Default: standalone HTML file

Write a single `.html` file the user can open directly. No server, no dependencies, works offline. Pattern:

```python
# 1. Load the template
template = skill_view("concept-diagrams", "templates/template.html")

# 2. Fill in title, subtitle, and paste your SVG
html = template.replace(
    "<!-- DIAGRAM TITLE HERE -->", "SN2 reaction mechanism"
).replace(
    "<!-- OPTIONAL SUBTITLE HERE -->", "Bimolecular nucleophilic substitution"
).replace(
    "<!-- PASTE SVG HERE -->", svg_content
)

# 3. Write to a user-chosen path (or ./ by default)
write_file("./sn2-mechanism.html", html)
```

Tell the user how to open it:

```
# macOS
open ./sn2-mechanism.html
# Linux
xdg-open ./sn2-mechanism.html
```

### Optional: local preview server (multi-diagram gallery)

Only use this when the user explicitly wants a browsable gallery of multiple diagrams.

**Rules:**
- Bind to `127.0.0.1` only. Never `0.0.0.0`. Exposing diagrams on all network interfaces is a security hazard on shared networks.
- Pick a free port (do NOT hard-code one) and tell the user the chosen URL.
- The server is optional and opt-in — prefer the standalone HTML file first.

Recommended pattern (lets the OS pick a free ephemeral port):

```bash
# Put each diagram in its own folder under .diagrams/
mkdir -p .diagrams/sn2-mechanism
# ...write .diagrams/sn2-mechanism/index.html...

# Serve on loopback only, free port
cd .diagrams && python -c "
import http.server, socketserver
with socketserver.TCPServer(('127.0.0.1', 0), http.server.SimpleHTTPRequestHandler) as s:
    print(f'Serving at http://127.0.0.1:{s.server_address[1]}/')
    s.serve_forever()
" &
```

If the user insists on a fixed port, use `127.0.0.1:<port>` — still never `0.0.0.0`. Document how to stop the server (`kill %1` or `pkill -f "http.server"`).

## Jebakan

- **GEJALA**: label meluber keluar kotak. **OBAT**: hitung `box_width >= (chars × 8) + 48` untuk 14px, `(chars × 6.5) + 48` untuk 12px.
- **GEJALA**: panah menembus kotak lain. **OBAT**: rute ulang connector; validasi butir 4.
- **GEJALA**: garis panah terisi hitam. **OBAT**: `fill="none"` pada semua connector.
- **GEJALA**: teks tidak sejajar vertikal. **OBAT**: `dominant-baseline="central"` di dalam kotak.
- **GEJALA**: kelas `c-*` ditaruh di `<path>` connector sehingga bentuk aneh. **OBAT**: kelas hanya di `<g>` atau shape.
- **GEJALA**: gradient/shadow dilarang tapi template tampak berbeda. **OBAT**: hapus semua `linearGradient`/`filter`; cek dengan grep.
- **GEJALA**: viewBox memotong elemen bawah. **OBAT**: tinggi = elemen terbawah + 40px; konten x=40..640.

## Guardrail

- Jangan pernah memakai `0.0.0.0` untuk preview server; loopback saja.
- Jangan pernah memakai gradient, shadow, blur, atau glow.
- Jangan pernah mengirim SVG yang belum lolos 12 butir checklist.
- Jangan memakai skill ini untuk diagram arsitektur cloud gelap atau sketsa tangan bila skill khusus tersedia.

## Kriteria selesai

- [ ] Semua 12 butir Validation Checklist terpenuhi.
- [ ] File `.html` mandiri, judul/subjudul terisi, mode terang/gelap jalan.
- [ ] Dibuka di browser dan dirender tanpa error; label tidak terpotong.
- [ ] Bila server dipakai: bind `127.0.0.1`, port ephemeral, cara stop disebut.
- [ ] Tipe diagram sesuai subjek; skill yang lebih khusus dipertimbangkan dulu.

## Detail references

- `references/design-system.md` — Design System
- `references/examples-reference.md` — Examples Reference
- `references/svg-boilerplate.md` — SVG Boilerplate
- `references/quick-reference-what-to-use-when.md` — Quick Reference: What to Use When
- `references/diagram-types.md` — Diagram Types

## Sumber

- https://developer.mozilla.org/en-US/docs/Web/SVG
- https://www.w3.org/TR/SVG2/
- https://developer.mozilla.org/en-US/docs/Web/CSS/color-scheme
- https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API
