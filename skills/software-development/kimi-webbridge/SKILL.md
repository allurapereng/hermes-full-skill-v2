---
name: kimi-webbridge
description: "Use when driving the user's real browser via Kimi daemon."
vendor: ok-skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
  - browser
  - kimi
  - webbridge
  - automation
triggers:
  - kendalikan browser asli user dengan sesi login yang sudah ada
  - buka URL, klik, isi form, atau ambil teks halaman lewat Kimi daemon
  - bikin CLI/skrip situs yang bisa dipakai ulang
dependencies:
  - Kimi Browser Extension daemon
  - kimi-webbridge CLI
metadata:
  hermes:
    category: software-development
---

# Kimi Browser Extension (formerly Kimi WebBridge)

## When to Use

- "buka situs ini di browser saya dan ambil datanya" — pakai sesi login nyata user.
- "isi form ini, klik tombol itu, lalu screenshot hasilnya".
- "buatkan CLI untuk situs X" — ikuti alur `references/cli-creator/workflow.md`.
- Situs yang butuh sesi/login atau render JS yang tidak bisa diambil `curl`.

Bukan untuk: scraping halaman publik tanpa sesi (pakai `ax`/`scrapling`), atau tugas browser headless sandbox yang tidak butuh login user (`agent-browser`).

Control the user's real browser (with their login sessions) via a local daemon at `http://127.0.0.1:10086` (the default address — see [If a tool call fails](#if-a-tool-call-fails-daemon-or-extension-not-ready) for when it differs).

For a reusable website CLI or script, follow the [CLI creation workflow](references/cli-creator/workflow.md). For one-off browser tasks, use the tools below.

## Alur kerja

1. Cek daemon: `kimi-webbridge status`. Bila mati, `kimi-webbridge start` (aman, no-op bila sudah hidup); alamat dari output `start`, bukan dari config.
2. Bila koneksi ditolak atau balasan bukan envelope `ok`, jalankan `start` sendiri lalu ulangi panggilan.
3. `navigate` ke URL (opsional `newTab`, `group_title`, `session`).
4. `snapshot` untuk baca struktur/ref; `click`/`fill` memakai ref yang teramati.
5. Setelah aksi, `wait` pada KONDISI (`selector`, `text`, `text_gone`) — bukan `sleep`.
6. Verifikasi keadaan halaman (`snapshot` atau `evaluate`); dispatch sukses bukan bukti form terkirim.
7. Ambil bukti: `screenshot` / `save_as_pdf` → path lokal.
8. Untuk tugas berulang, tulis CLI di `references/cli-creator/workflow.md`.

```bash
kimi-webbridge status
kimi-webbridge start
curl -s -X POST http://127.0.0.1:10086/command \
  -H 'Content-Type: application/json' \
  -d '{"action":"navigate","args":{"url":"https://example.com","newTab":true},"session":"my-task"}'
```

## Waiting for page state

After an action, wait for an observed condition, e.g. `wait({"selector":".search-result","timeout_ms":10000})`; a duration alone is not a condition. Multiple `text`, `text_gone`, and `selector` conditions use **OR**: any one matching ends the wait.

Text matching is case-insensitive and collapses whitespace. Text and selectors check the main document and open shadow roots, excluding iframe documents. Text matching excludes form-control values and placeholders; use `evaluate` to inspect those. For embedded documents, follow the frame workflow above.

`timeout_ms` defaults to 10000 (range 500–60000) and is shared by the condition wait and its optional `snapshot:true`. On `timedOut:true`, inspect `observation` if present, then use `snapshot` to choose the next step. Extend the deadline only when the page shows continuing progress. If `page_snapshot_error` is returned, keep the condition result and call `snapshot` separately when you need the page state.

## Browser interaction

- Use `click` / `fill` with observed refs. `fill` replaces existing text; to append, read the current value first and concatenate.
- For Enter, Escape or shortcuts, use `send_keys`, e.g. `{"keys":"Enter"}`. On background tabs, enable focus emulation (below) before focusing the intended element, send the keys, then disable emulation. Verify the resulting page state: successful dispatch alone does not prove the form submitted. `Mod` selects Cmd on macOS and Ctrl elsewhere; native macOS text inputs may ignore Cmd editing shortcuts, so use `fill` for text replacement.
- When a site requires real pointer events, use `mouse_click` with the observed selector and `focus_emulation:true` for a background tab. Login, CAPTCHA or other human-only gates may still require the user.
- Use `evaluate` for attributes absent from the snapshot, page data extraction, verified in-page API requests, or interactions the higher-level tools cannot express. Wrap code in `(() => { ... })()` or `(async () => { ... })()` to avoid global declaration collisions and allow `await`. Keep returned data bounded; if serializing, use compact `JSON.stringify`.
- Raw `cdp` is a fallback. For background rendering/input, enable `Emulation.setFocusEmulationEnabled` with `{"enabled":true}` and disable it when done. `Page.bringToFront` first enables emulation if off; a subsequent call can activate the tab. Reserve activation for when background operation fails; `Target.activateTarget` is refused.

## Screenshots and PDF export

`screenshot` and `save_as_pdf` return a local `path`, not base64. Open screenshots at the returned `path` with the host's available image-viewing tool. An explicit `path` overwrites an existing file, so choose a unique output path.

For `screenshot`, omit options for a PNG viewport capture; use `selector` for one element, or `format:"jpeg"` and `quality` for JPEG.

`screenshot` relative paths use the default screenshot directory. Across daemon versions, omit `path` or use an absolute path.

For `save_as_pdf`, optional arguments are `paper_format` (`letter` default, `a4`, `legal`, `a3`, `tabloid`), `landscape` (default false), `scale` (0.1–2, default 1), `print_background` (default true), and `path`. The daemon rejects PDFs larger than 100 MB; reduce the output or split the page.

## Version mismatches

If a tool error says **“Please update the Kimi Browser Extension”**, tell the user to update the browser extension using the help page above, then retry. Updating only the daemon does not add missing browser tools.

## Jebakan

- **Port 10086 bisa direbut program lain.** `start` gagal "held by another program" → tulis `{"addr":"127.0.0.1:<port>"}` ke config yang disebut error, `start` lagi, lalu minta user mengarahkan extension ke `ws://127.0.0.1:<port>/ws`.
- **Config hanya untuk memindah daemon, bukan mencari alamat.** Alamat selalu dari output `start` / `kimi-webbridge status`.
- **Duration bukan kondisi.** `sleep` tidak membuktikan apa pun; tunggu selector/teks.
- **`fill` menimpa, bukan menambah.** Baca nilai lama dulu untuk append.
- **Ref basi setelah navigasi/aksi besar.** Ambil `snapshot` baru sebelum klik berikutnya.
- **Iframe tidak tercakup text/wait.** Pakai alur frame atau `evaluate` di dokumen yang benar.
- **Path screenshot eksplisit menimpa berkas.** Pilih nama unik.
- **PDF >100 MB ditolak daemon.** Kurangi/split.
- **Update daemon saja tidak cukup** bila extension lebih lama.

## Guardrail

- Jangan mengetik kredensial/CAPTCHA atas nama user; minta user menyelesaikan gerbang manusia.
- Jangan memakai `Target.activateTarget`; pakai `Page.bringToFront` bila perlu.
- Jangan menganggap `dispatch` sukses sebagai bukti submit; selalu cek state.
- Jangan menyimpan data halaman di luar batas yang diminta; `evaluate` harus mengembalikan data terbatas.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Kriteria selesai

- [ ] `status` menunjukkan daemon hidup di alamat yang dipakai.
- [ ] Aksi diverifikasi dengan `snapshot`/`evaluate`, bukan hanya dispatch.
- [ ] Bukti (path screenshot/PDF atau data) dikutip ke user.
- [ ] Tidak ada error konsol/halaman yang diabaikan tanpa dicatat.
- [ ] Untuk CLI: skrip bisa dijalankan ulang dan keluarannya deterministik.

## Sumber

- `https://github.com/MoonshotAI/kimi-code` — repo resmi plugin/skill Kimi, termasuk `kimi-webbridge`.
- `https://kimi.ai/help/kimi-browser-extension/kimi-browser-extension-faq` — FAQ port, koneksi, dan renamed extension.
- `https://www.kimi.com/en/products/kimi-browser-extension` — halaman produk/unduhan extension.

## Detail references
- `references/common-tools.md` — Common tools
- `references/sessions.md` — Sessions
- `references/if-a-tool-call-fails-daemon-or-extension-not.md` — If a tool call fails (daemon or extension not ready)
- `references/reading-pages.md` — Reading pages
