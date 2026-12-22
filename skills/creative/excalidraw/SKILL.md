---
name: excalidraw
description: 'Use when authoring .excalidraw diagram JSON by hand.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [creative, diagrams, excalidraw, json, architecture]
triggers: ["diagram excalidraw", "flowchart JSON", "arsitektur diagram", "hand-drawn diagram"]
dependencies: ["python3 (validasi)", "cryptography (opsional, upload)"]
metadata:
  hermes:
    category: creative
---

# Excalidraw — diagram dari JSON, tanpa akun

Diagram ditulis sebagai JSON, disimpan `.excalidraw`, lalu di-drop ke excalidraw.com atau
diunggah untuk link. Tidak butuh akun, API key, atau library render.

## When to use

- Arsitektur sistem, flowchart, sequence, concept map, atau sketsa yang harus bisa diedit user.
- Butuh file gambar yang source-nya teks (diff-able) dan bisa dibuka di Excalidraw.
- Bukan untuk: diagram presentasi rapi bergaya SVG datar (`architecture-diagram`), grafik data
  (`matplotlib`), atau wireframe UI (`sketch`).

## Format file (envelope wajib)

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "hermes-agent",
  "elements": [],
  "appState": { "viewBackgroundColor": "#ffffff" },
  "files": {}
}
```

`type`, `version`, `source`, `elements`, `appState`, `files` adalah field level-atas menurut
skema resmi. `files` boleh `{}` bila tidak ada gambar. **Harus JSON yang valid** — kurung kurawal
penutup untuk `appState` dan root sering terlupakan saat menulis tangan (bug di versi lama skill
ini); validasi dengan `python3 -m json.tool` sebelum lanjut.

## Elemen: field minimum

Setiap elemen: `id` (unik), `type`, `x`, `y`, `width`, `height`. Default yang boleh dihindari:
`strokeColor` `#1e1e1e`, `backgroundColor` `transparent`, `fillStyle` `solid`, `strokeWidth` 2,
`roughness` 1, `opacity` 100. Untuk file yang diedit user, sertakan juga `seed`, `versionNonce`,
`version`, `isDeleted`, `boundElements` — tanpa itu Excalidraw mengisi acak dan bisa memicu
konflik saat kolaborasi.

Tipe: `rectangle`, `ellipse`, `diamond`, `arrow`, `line`, `text`, `image`, `frame`.

**Label di dalam shape** — jangan pakai `label: {text: ...}` (tidak valid, diabaikan). Buat
`text` terpisah dan ikat: shape punya `"boundElements":[{"type":"text","id":"t1"}]`, text punya
`"containerId":"r1"`, plus posisi di dalam shape. Detail lengkap: `references/element-format-reference.md`.

## Langkah kerja

1. Tentukan grid: x/y kelipatan 20; kartu 200x100, gap 60. Simpan daftar `id` (mis. `r1`, `t1`).
2. Tulis elemen ke skrip generator Python (lebih aman daripada JSON tangan) lalu tulis file:
   ```python
   import json, random
   def el(id_, type_, x, y, w, h, **kw):
       return {"id": id_, "type": type_, "x": x, "y": y, "width": w, "height": h,
               "seed": random.randint(1, 2_000_000_000), "versionNonce": random.randint(1, 2_000_000_000),
               "version": 1, "isDeleted": False, "boundElements": [], **kw}
   elems = [
       el("r1", "rectangle", 0, 0, 200, 100, roundness={"type": 3},
          backgroundColor="#a5d8ff", fillStyle="solid"),
       el("t1", "text", 20, 20, 160, 30, text="API", fontSize=20,
          containerId="r1", verticalAlign="middle", textAlign="center"),
   ]
   elems[0]["boundElements"] = [{"type": "text", "id": "t1"}]
   doc = {"type": "excalidraw", "version": 2, "source": "hermes-agent",
          "elements": elems, "appState": {"viewBackgroundColor": "#ffffff"}, "files": {}}
   open("/root/diagrams/arch.excalidraw", "w").write(json.dumps(doc, indent=1))
   ```
3. Validasi: `python3 -m json.tool arch.excalidraw > /dev/null` (exit 0) dan cek tiap `id` unik
   serta tiap `containerId` punya pasangan di `boundElements`.
4. Panah: `arrow` butuh `points: [[0,0],[dx,dy]]`; untuk konektor ke shape pakai `startBinding`
   / `endBinding` `{elementId, focus, gap}` agar menempel saat shape digeser.
5. Teks: `text` butuh `fontSize`, `fontFamily` (1=Virgil, 2=Helvetica, 3=Cascadia), `text`,
   `textAlign`, `verticalAlign`; lebar/tinggi dihitung Excalidraw — isi perkiraan yang cukup.
6. Opsional: unggah dengan `scripts/upload.py` (enkripsi AES-GCM, butuh `cryptography`):
   `python3 <skill>/scripts/upload.py arch.excalidraw` → URL `https://excalidraw.com/#json=...`.
7. Buka di excalidraw.com (drag-drop) untuk cek visual sebelum diserahkan.

## Edge cases

- **Elemen saling tumpang tindih**: z-order = urutan array; letakkan shape dulu, teks terakhir.
- **File dari Excalidraw versi lama**: `version` bisa 1 atau 2; jangan menurunkan `version`.
- **Gambar**: butuh entri `files[fileId]` berisi `mimeType`, `dataURL`, `created`; tanpa itu
  elemen `image` kosong.
- **Panah lepas setelah shape digeser**: binding belum diset — perbaiki `startBinding`/`endBinding`.
- **Unicode/emoji di teks**: aman di JSON, tapi pastikan fontFamily mendukung; jika tidak, tampil
  kotak.
- **Upload gagal 4xx/5xx** (endpoint komunitas): jangan retry berulang; simpan file lokal dan
  serahkan path-nya.

## Guardrail

- Jangan menaruh data rahasia di diagram yang diunggah — URL publik meski terenkripsi, kunci ada
  di URL.
- Jangan mengklaim file valid tanpa `json.tool` exit 0 dan cek ID.
- Jangan memakai properti karangan (`label`, `textColor`); rujuk skema di referensi.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.

## Kriteria selesai

- [ ] `python3 -m json.tool` exit 0; `type`/`version`/`elements`/`appState`/`files` lengkap.
- [ ] Semua elemen punya `id` unik, x/y/width/height; label terikat lewat containerId.
- [ ] Dibuka di excalidraw.com tanpa elemen hilang; panah menempel saat shape digeser.
- [ ] Bila diunggah: URL dicatat dan diuji terbuka; bila tidak, path file disebut.

## Sumber

Dibuka 21 Des 2026 (query dork: "excalidraw file format JSON schema",
"excalidraw element format boundElements seed", "excalidraw upload shareable link API"):

- Excalidraw docs — JSON Schema (envelope: type, version, source, elements, appState, files):
  https://docs.excalidraw.com/docs/codebase/json-schema
- Excalidraw+ — Scene content schema (bentuk elemen API/MCP):
  https://plus.excalidraw.com/docs/api/scene-content-schema
- Referensi lokal: `references/element-format-reference.md`, `examples.md`, `colors.md`, `dark-mode.md`
