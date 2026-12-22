---
name: touchdesigner-mcp
description: 'Use when controlling live TouchDesigner via twozero MCP.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [touchdesigner, twozero, mcp, vj, operators]
triggers:
  - "bangun/kontrol proyek TouchDesigner live lewat MCP"
  - "butuh create operator, set parameter, atau baca error node"
  - "setup koneksi twozero.tox di port 40404"
dependencies:
  - "TouchDesigner berjalan dengan twozero.tox terpasang"
  - "Hermes MCP server twozero_td aktif di 127.0.0.1:40404"
metadata:
  hermes:
    category: creative
---

# TouchDesigner Integration (twozero MCP)

## When to Use

- Membangun atau mengubah proyek TouchDesigner live lewat MCP: create operator, wiring, set parameter, export video.
- Memeriksa kenapa node error (`tdAttributeError`) atau parameter tidak bisa di-set.
- Menyiapkan koneksi twozero (`twozero.tox`, port 40404) dan memverifikasi hub.
- Mengecek daftar operator/parameter aktual sebelum menulis script TD.

- Bukan untuk: modeling/rendering 3D di Blender (pakai skill `blender-*`), produksi video via diffusion/ffmpeg (pakai `comfyui`/`video-motion-arsenal`), atau memanggil TouchDesigner lewat file project tanpa MCP hidup.

## Alur kerja

1. Cek TD dan hub: `nc -z 127.0.0.1 40404 && echo "twozero MCP: READY"`; `curl -s http://localhost:40404/mcp`.
2. Belum terpasang: `bash "${HERMES_HOME:-$HOME/.hermes}/skills/creative/touchdesigner-mcp/scripts/setup.sh"`, lalu drag `twozero.tox` ke TD, aktifkan Settings → mcp → auto start MCP, restart sesi Hermes.
3. Sebelum membuat apa pun: `td_get_hints` untuk tipe op; `td_get_par_info` untuk nama parameter versi TD yang berjalan.
4. Buat operator dengan `td_create_operator`, set parameter dengan `td_set_operator_pars`; jatuh ke `td_execute_python` hanya untuk logika multi-langkah.
5. Di script callback, ambil node relatif (`me.parent()`, `scriptOp.parent()`), bukan path absolut.
6. Setelah perubahan: `td_get_errors`; bila `tdAttributeError`, berhenti dan panggil `td_get_operator_info` pada node yang gagal.
7. Render/export: set `outputresolution = 'custom'` + width/height; codec `prores` atau `mjpa` bila non-commercial.

## CRITICAL RULES

1. **NEVER guess parameter names.** Call `td_get_par_info` for the op type FIRST. Your training data is wrong for TD 2025.32.
2. **If `tdAttributeError` fires, STOP.** Call `td_get_operator_info` on the failing node before continuing.
3. **NEVER hardcode absolute paths** in script callbacks. Use `me.parent()` / `scriptOp.parent()`.
4. **Prefer native MCP tools over td_execute_python.** Use `td_create_operator`, `td_set_operator_pars`, `td_get_errors` etc. Only fall back to `td_execute_python` for complex multi-step logic.
5. **Call `td_get_hints` before building.** It returns patterns specific to the op type you're working with.

## Architecture

```
Hermes Agent -> MCP (Streamable HTTP) -> twozero.tox (port 40404) -> TD Python
```

36 native tools. Free plugin (no payment/license — confirmed April 2026).
Context-aware (knows selected OP, current network).
Hub health check: `GET http://localhost:40404/mcp` returns JSON with instance PID, project name, TD version.

## Setup (Automated)

Run the setup script to handle everything:

```bash
bash "${HERMES_HOME:-$HOME/.hermes}/skills/creative/touchdesigner-mcp/scripts/setup.sh"
```

The script will:
1. Check if TD is running
2. Download twozero.tox if not already cached
3. Add `twozero_td` MCP server to Hermes config (if missing)
4. Test the MCP connection on port 40404
5. Report what manual steps remain (drag .tox into TD, enable MCP toggle)

### Manual steps (one-time, cannot be automated)

1. **Drag `~/Downloads/twozero.tox` into the TD network editor** → click Install
2. **Enable MCP:** click twozero icon → Settings → mcp → "auto start MCP" → Yes
3. **Restart Hermes session** to pick up the new MCP server

After setup, verify:
```bash
nc -z 127.0.0.1 40404 && echo "twozero MCP: READY"
```

## Environment Notes

- **Non-Commercial TD** caps resolution at 1280×1280. Use `outputresolution = 'custom'` and set width/height explicitly.
- **Codecs:** `prores` (preferred on macOS) or `mjpa` as fallback. H.264/H.265/AV1 require a Commercial license.
- Always call `td_get_par_info` before setting params — names vary by TD version (see CRITICAL RULES #1).

## Operator Quick Reference

| Family | Color | Python class / MCP type | Suffix |
|--------|-------|-------------|--------|
| TOP | Purple | noiseTOP, glslTOP, compositeTOP, levelTop, blurTOP, textTOP, nullTOP | TOP |
| CHOP | Green | audiofileinCHOP, audiospectrumCHOP, mathCHOP, lfoCHOP, constantCHOP | CHOP |
| SOP | Blue | gridSOP, sphereSOP, transformSOP, noiseSOP | SOP |
| DAT | White | textDAT, tableDAT, scriptDAT, webserverDAT | DAT |
| MAT | Yellow | phongMAT, pbrMAT, glslMAT, constMAT | MAT |
| COMP | Gray | geometryCOMP, containerCOMP, cameraCOMP, lightCOMP, windowCOMP | COMP |

## Security Notes

- MCP runs on localhost only (port 40404). No authentication — any local process can send commands.
- `td_execute_python` has unrestricted access to the TD Python environment and filesystem as the TD process user.
- `setup.sh` downloads twozero.tox from the official 404zero.com URL. Verify the download if concerned.
- The skill never sends data outside localhost. All MCP communication is local.

## Jebakan

- Nama parameter berubah antar versi TD dan berbeda dari data training: `dat`→`pixeldat`, `sizex`/`sizey`→`size`, `fontcolora`→`fontalpha`. Selalu `td_get_par_info` dulu.
- `td_execute_python` yang sukses mengembalikan `(ok)` + ringkasan FPS, bukan dict hasil Python; jangan parse nama variabel.
- `tdAttributeError` menghentikan seluruh script; pakai `op()` bukan `opex()`, `hasattr`/`getattr`, dan pola `safe_par()`.
- `outputresolution` adalah menu string, bukan integer.
- Path absolut di callback akan rusak saat project dipindah/dibuka orang lain.
- TouchDesigner Non-Commercial dibatasi 1280×1280; H.264/H.265/AV1 butuh lisensi Commercial.
- MCP lokal tanpa auth: proses lokal mana pun bisa mengirim perintah; jangan buka port ke jaringan.
- `setup.sh` mengunduh `.tox` dari URL resmi; verifikasi bila ragu, dan jangan pernah menebak nama parameter lewat trial-error pada produksi.

## Verifikasi
- `nc -z 127.0.0.1 40404` dan `curl -s http://localhost:40404/mcp` harus menjawab (PID/project/TD version).
- Setelah set parameter, baca balik dengan `td_get_operator_info`; nilainya harus sama.
- `td_get_errors` harus 0 error sebelum lanjut ke tahap berikut.
- Uji nama parameter yang sengaja salah: harus ditolak dengan pesan jelas, bukan crash seluruh script.
- Cek resolusi output aktual dan codec pada file hasil export, bukan hanya setting node.

## Sumber
- https://github.com/twozero-team/twozero-td-mcp
- https://docs.derivative.ca/
- https://docs.derivative.ca/Python
- https://modelcontextprotocol.io/specification/2025-06-18

## Rujukan lanjutan
- `references/detail-references.md`
- `references/key-implementation-rules.md`
- `references/recording-exporting-video.md`
