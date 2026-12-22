---
name: drawio-diagrams
description: 'Use when creating editable draw.io architecture diagrams.'
vendor: impor
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [drawio, diagram, architecture, xml, export, uml]
triggers:
  - "membuat atau mengubah diagram arsitektur/data flow/UML .drawio"
  - "menghasilkan XML draw.io yang harus terbuka di Draw.io Desktop atau makro Confluence"
  - "mengekspor ulang .drawio yang sudah diedit manual ke PNG, SVG, PDF, atau XML tak terkompresi"
  - "memvalidasi geometri dan rute ortogonal diagram sebelum dikirim"
metadata:
  hermes:
    category: software-development
---

# Drawio diagrams

## When to use

- Creating or updating `.drawio` architecture diagrams, data flow diagrams, UML sequence diagrams.
- Generating draw.io XML that must open in Draw.io Desktop or Confluence macros.
- Re-exporting manually edited `.drawio` files to PNG, SVG, PDF, or uncompressed XML.
- Bukan untuk: diagram yang isinya persis sama dengan file Mermaid/diagrams-as-code lain (pakai `architecture-diagram`), peta jaringan fisik L1/L2 (di luar cakupan), atau BPMN engine yang butuh semantik eksekusi.

## Alur kerja

1. **Tentukan jenis dan kanvas**: arsitektur, data flow, atau UML; satu halaman per skenario (`--pages`).
2. **Bangun lewat kit**: `DiagramBook`/`DiagramPage` dari `scripts/drawio_kit.py`; gunakan `p.header()`, `p.card()`, `p.box()`, `p.zone()`, `p.edge()`, `p.legend()`.
3. **Atur layout manual**: alirkan node kiri→kanan atau atas→bawah; grid 4/10 px; padding siblings sama.
4. **Rute ortogonal tanpa persilangan**: hindari edge menumpuk; pakai label edge daripada legenda jauh.
5. **Gunakan z-order 4 lapis**: zona/background → container → node → edge/label.
6. **Ekspor & validasi**: `validate_drawio.py --strict-warnings`, lalu `drawio_export.py` sesuai target (dokumen 2× PNG+SVG, slide 3× PNG, Confluence XML uncompressed).
7. **Periksa visual**: buka PNG/PDF hasil, cek teks tidak terpotong/bertabrakan; XML valid saja tidak cukup.
8. **Perubahan manual aman**: setelah user mengedit .drawio, regenerate dengan `--export-only` jangan bangun ulang dari skrip.

## Aturan kerja

- Creating or updating `.drawio` architecture diagrams, data flow diagrams, UML sequence diagrams.
- Generating draw.io XML that must open in Draw.io Desktop or Confluence macros.
- Re-exporting manually edited `.drawio` files to PNG, SVG, PDF, or uncompressed XML.
- Lay out nodes left to right or top to bottom along the primary flow.
- Keep 4 px or 10 px grid increments, equal padding inside sibling cards, and
- Split tall UML sequence diagrams by scenario or event into separate pages or
- Keep one color for one meaning across every page in a set, distinguish link
- `run_build_cli(...)` provides `--build-only`, `--export-only`, `--pages`,
- To embed an icon or image in a node, pass a draw.io data URI via
- Rendering PNG, SVG, or PDF files and re-saving XML require a local Draw.io
- Without Pillow and local TTF files installed, text width checks use built-in
- Static validation inspects XML geometry and syntax; it does not evaluate visual
- Physical L1 or L2 site network port maps, rack diagrams, and Wi-Fi floor plans
- Imported from
- `scripts/drawio_kit.py`, `drawio_export.py`

### Invariants

- **Native editable XML by default.** Emit uncompressed UTF-8 XML with mxGraphModel cells; no compressed `deflate` blobs unless explicitly asked.
- **Manual layout over auto-layout.** Position nodes along the natural flow; auto-layout only for grey-box drafts.
- **Orthogonal routing without crossings.** Use edgeStyle=orthogonalEdgeStyle and waypoints; reroute instead of stacking.
- **Four-layer z-order.** Emit cells in exact order: background and zones, then containers, then nodes, then edges and labels.
- **Preserve manual edits with `--export-only`.** Every generator script must support regenerating without clobbering hand edits.
- **Native draw.io export only.** Render through Draw.io Desktop CLI; no screenshotting the canvas.
- **No secrets in shared diagrams.** Never place passwords, API tokens, internal keys or customer data in labels.
- **Inspect every exported PNG and PDF visually before finishing.** Passing XML validation is not passing QA.
- **Independent design review.** For client architecture documents, get a second pair of eyes on layout and copy.
- **Keep artifacts in sync.** When facts, topology, or copy change in the source, rebuild and re-export the diagram.

## Perintah nyata

```
import os
import sys
from pathlib import Path

for candidate in (
    os.environ.get("DRAWIO_SKILL_SCRIPTS"),
    Path.home() / ".agents/skills/drawio-diagrams/scripts",
    Path.home() / ".claude/skills/drawio-diagrams/scripts",
    Path.home() / ".codex/skills/drawio-diagrams/scripts",
    Path.home() / ".cursor/skills/drawio-diagrams/scripts",
    Path.home() / ".gemini/config/skills/drawio-diagrams/scripts",
    Path.home() / ".gemini/antigravity/skills/drawio-diagrams/scripts",
):
    if candidate and (Path(candidate) / "drawio_kit.py").is_file():
        sys.path.insert(0, str(candidate))
        break

from drawio_kit import DiagramBook, DiagramPage, run_build_cli

def build(presets_file: Path | None) -> DiagramBook:
    book = DiagramBook()
    p = DiagramPage("Overview", preset="pastel-technical", width=800, height=640, presets_override=presets_file)
    # Use p.header(), p.card(), p.box(), p.bus(), p.zone(), p.edge(), p.text(), p.edge_label(), p.legend()
    book.add_page(p)
    return book

if __name__ == "__main__":
    raise SystemExit(run_build_cli(Path(__file__).with_suffix(".drawio"), build))
```
```
python3 "<SKILL_DIR>/scripts/validate_drawio.py" --strict-warnings path/to/diagram.drawio
# Add --check-no-yo for Russian and Cyrillic diagrams
```
```
# Documentation: 2x PNG and embedded-diagram SVG for every page
python3 "<SKILL_DIR>/scripts/drawio_export.py" path/to/diagram.drawio \
  --out-dir path/to/diagrams --all-pages --formats png,svg --scale 2 --border 15 --embed-diagram

# Presentation slides: 3x PNG with embedded draw.io data and zero border
python3 "<SKILL_DIR>/scripts/drawio_export.py" path/to/slides.drawio \
  --out-dir path/to/slides-png --all-pages --formats png --scale 3 --border 0 --embed-diagram

# Confluence upload: re-save uncompressed XML through Draw.io Desktop
python3 "<SKILL_DIR>/scripts/drawio_export.py" path/to/diagram.drawio \
  --output path/to/published.drawio --formats xml --uncompressed
```

```sh
# Cek cepat: hitung halaman dan sel mxCell tanpa membuka GUI
python3 - <<'PY'
import re
t = open("diagram.drawio").read()
print("diagrams:", t.count("<diagram "), "cells:", t.count("<mxCell "))
PY
```

## Jebakan

- Avoid em dashes; use short noun phrases or a colon.
- Menyimpan XML terkompresi (base64/deflate) membuat Diff tak terbaca dan Confluence lama gagal; `--uncompressed`.
- Edge menimpa label node; beri `edge_label` dan geser waypoint, bukan mengecilkan font.
- Regenerasi penuh setelah edit manual menghapus perubahan user — pakai `--export-only`.
- Validasi statis tidak menilai tampilan; PNG bisa terpotong walau XML lolos.
- Tanpa Pillow + TTF, pengukuran teks memakai metrik bawaan → label bisa overflow di font asli.
- Diagram jaringan fisik L1/L2, rack, dan floor plan Wi-Fi bukan cakupan skill ini; jangan dipaksakan.

## Rujukan

- references/asli.md
- references/checklist.md
- references/presets.md
- references/xml-and-routing.md
- scripts/drawio_export.py
- scripts/drawio_kit.py
- scripts/validate_drawio.py

## Verifikasi

- Jalankan `scripts/drawio_export.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://www.drawio.com/
- https://www.drawio.com/doc/faq/
- https://github.com/websanya/drawio-diagrams
