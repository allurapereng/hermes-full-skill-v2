---
name: tldraw-offline
description: "Use when scripting a live tldraw offline canvas via API."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- tldraw
- canvas
- local-api
- document-script
triggers:
- mengedit canvas tldraw offline yang terbuka
- menambah shape/binding lewat /exec
- document script durable di .tldraw
dependencies:
- tldraw offline app
- curl
- node
- localhost:7236
metadata:
  hermes:
    category: creative
---

# tldraw offline Skill

Work with the tldraw offline desktop app (offline.tldraw.com): read the open
canvas, make edits, and write **document scripts** — JavaScript embedded in a
`.tldraw` file that runs on load and gives the file durable behavior. The app
runs a **local HTTP API** (default `localhost:7236`) that a coding agent drives
with plain `curl` from its terminal — this is exactly how the app's own homepage
demo (Codex editing a canvas live) works. The agent does NOT use computer-use /
GUI clicking, and does NOT hand-edit the `.tldraw` file directly. Keep tldraw
offline open while you work.

## When to Use

Gunakan skill ini saat aplikasi **tldraw offline** (`offline.tldraw.com`) sedang terbuka dan perlu diotomasi.

- Pengguna minta membangun atau memodifikasi canvas (diagram, wireframe, layout) lewat skrip, bukan klik GUI.
- Perlu menambah perilaku durable pada gambar: shape reaktif, tombol interaktif, animasi, logika koneksi lewat document script.
- Perlu membaca state canvas, membuat shape/binding terprogram, atau mengambil screenshot untuk verifikasi.

- Bukan untuk: menggambar manual dengan computer-use/GUI clicking, mengedit file `.tldraw` langsung di disk, atau memakai tldraw web biasa tanpa app offline. Agent menulis kode yang menghasilkan shape, bukan meniru gambar dengan penempatan manual.

## Alur kerja

1. Pastikan app tldraw offline terbuka. Set `BASE=http://localhost:7236` dan ambil token dari `~/.config/tldraw/server.json`.
2. Cari dokumen aktif: `POST /api/search` dengan kode `return (await api.getFocusedDoc()).id`.
3. Untuk edit sekali jalan (layout, generate, cleanup), `POST /api/doc/$DOC/exec` dengan `editor` + `helpers` di scope.
4. Untuk perilaku durable, panggil `/api/doc/$DOC/script-workspace`, edit `result.mainJsPath`, lalu cek `/api/doc/$DOC/script-status` sampai `state: "applied"`.
5. Verifikasi: `/api/search` dengan `api.getShapes(docId)` dan `api.getBindings(docId)`; ambil `api.getScreenshot(docId)` lalu periksa PNG dengan `vision_analyze`.
6. Untuk record mentah, jalankan `node scripts/validate_shapes.mjs` (harus mencetak `3/3`).

## Perintah kunci

```bash
BASE=http://localhost:7236
TOKEN=$(python3 -c "import json,os;print(json.load(open(os.path.expanduser('~/.config/tldraw/server.json')))['token'])")

# dokumen yang sedang fokus
DOC=$(curl -s "$BASE/api/search" -X POST -H 'content-type: application/json' \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"code":"return (await api.getFocusedDoc()).id"}' \
  | python3 -c "import sys,json;print(json.load(sys.stdin)['result'])")

# edit langsung dengan editor + helpers
curl -s "$BASE/api/doc/$DOC/exec" -X POST -H 'content-type: application/json' \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"code":"const {createShapeId,toRichText}=await import(\"tldraw\"); editor.createShape({id:createShapeId(),type:\"geo\",x:0,y:0,props:{geo:\"rectangle\",w:200,h:100,color:\"blue\",fill:\"solid\",richText:toRichText(\"hello\")}}); return editor.getCurrentPageShapes().length"}'

# lokasi script durable + status apply
curl -s "$BASE/api/doc/$DOC/script-workspace" -X POST -H "Authorization: Bearer $TOKEN"
curl -s "$BASE/api/doc/$DOC/script-status" -H "Authorization: Bearer $TOKEN"

# validasi schema shape tanpa app
node scripts/validate_shapes.mjs
```

## Shape props (validated against tldraw SDK v5 schema)

`editor.createShape` / `createShapeIfMissing` accept partial props (shape utils
fill defaults). When building **raw records** for a file snapshot, every prop
below is required (run `scripts/validate_shapes.mjs`):

| Shape | Required props |
|-------|----------------|
| `note`  | `richText`, `color`, `labelColor`, `size`, `font`, `align`, `verticalAlign`, `growY`, `fontSizeAdjustment`, `url`, `scale`, `textLastEditedBy` |
| `text`  | `richText`, `color`, `size`, `font`, `textAlign`, `w`, `scale`, `autoSize` |
| `frame` | `w`, `h`, `name`, `color` |
| `geo`   | `geo`, `w`, `h`, `color`, `fill`, `richText` (+ dash/size/etc. defaulted) |

`richText` must be `toRichText('...')` — a bare string is rejected. `color` enum:
`black grey light-violet violet blue light-blue yellow orange green light-green
light-red red white`. `font` enum: `draw sans serif mono`.

## Detail references

- `references/interactive-ui-clickable-buttons-that-drive-.md` — Interactive UI (clickable buttons that drive state)
- `references/how-to-run.md` — How to Run
- `references/pitfalls.md` — Pitfalls
- `scripts/counter.js` — berkas pendukung skill ini

## Rujukan lanjutan

- `references/quick-reference.md`
- `references/prerequisites.md`
- `references/procedure.md`

## Jebakan

- `node scripts/validate_shapes.mjs` butuh `@tldraw/tlschema` terpasang (mis. di repo yang punya `node_modules`); di lingkungan skill bersih ia gagal `ERR_MODULE_NOT_FOUND` — itu batas lingkungan, bukan bukti shape salah.
- `richText` wajib `toRichText('...')`; string biasa ditolak.
- Enum ketat: `color` = black/grey/light-violet/violet/blue/light-blue/yellow/orange/green/light-green/light-red/red/white; `font` = draw/sans/serif/mono.
- Raw record untuk snapshot wajib memuat semua prop tabel (note/text/frame/geo); pakai `scripts/validate_shapes.mjs` untuk menangkap yang hilang.
- Jangan mengedit file `.tldraw` langsung dan jangan memakai computer-use/GUI clicking; jalur resmi adalah HTTP API lokal.
- `editor.createShape` menerima props parsial, tetapi raw record tidak; jangan mencampur keduanya.
- Script yang belum `applied` bukan bukti sukses: `pendingApply: true` bisa berarti masih menunggu watcher; `error` berarti baca `errorLogPath`.
- Token salah/kedaluwarsa → 401; jangan menulis token ke dalam skrip yang dibagikan.
- Screenshot adalah bukti visual; tetap cek `getShapes` untuk memastikan binding/ID benar.

## Guardrail

- Pertahankan app tldraw offline tetap terbuka selama bekerja; jangan menutupnya dari skrip.
- Jangan menghapus dokumen atau shape pengguna di luar permintaan; batasi edit pada halaman/dokumen yang dituju.
- Jangan hardcode token di file yang di-commit; baca dari `server.json` saat runtime.
- Jangan mengklaim script durable berhasil sebelum `script-status` menunjukkan `applied`.
- Jangan menyalin seluruh isi dokumen ke jawaban; laporkan ringkasan dan bukti.

## Kriteria selesai

- `getShapes`/`getBindings` menunjukkan shape dan binding yang diharapkan.
- Screenshot diperiksa dan sesuai permintaan.
- `script-status`: `state: "applied"`, `pendingApply: false`, `lastApplyError: null`, dan `currentDiskDigest === lastAppliedDigest === manifestSha256` untuk perubahan durable. Bila tetap `pending` setelah retry singkat, laporkan sebagai belum selesai; `error` → baca `errorLogPath`.
- `node scripts/validate_shapes.mjs` mencetak `3/3` bila ada raw record baru.

## Sumber

- https://hermes-agent.nousresearch.com/docs/user-guide/skills/optional/creative/creative-tldraw-offline
- https://github.com/tldraw/tldraw-offline-nightly
- `references/how-to-run.md`, `references/pitfalls.md`
- `references/interactive-ui-clickable-buttons-that-drive-.md`
