---
name: electron-drive-skill
description: "Use when driving an Electron app UI to verify a change."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- electron
- playwright
- e2e
- desktop
triggers:
- verifikasi perubahan UI di app Electron hidup
- reproduksi bug renderer/startup
- uji alur IPC lewat preload
dependencies:
- Node.js >= 18
- electron
- playwright-core >= 1.49
metadata:
  hermes:
    category: software-development
---

# Electron drive skill

## When to Use

Gunakan skill ini untuk menggerakkan aplikasi Electron yang sedang berjalan seperti pengguna.

- Perlu memverifikasi perubahan UI di aplikasi Electron nyata, bukan hanya unit test.
- Sedang mereproduksi bug renderer, startup, atau kegagalan yang hanya muncul di app hidup.
- Perlu menguji layar first-run/onboarding/settings, alur IPC lewat preload, atau menjalankan JavaScript di renderer/main process.

- Bukan untuk: web app biasa tanpa Electron (pakai Playwright/browser), alur multi-window (driver hanya menggerakkan satu window), atau mengganti pengujian unit yang tidak membutuhkan app hidup.

## Alur kerja

1. Cek prasyarat: Node.js >= 18, `electron` dan `playwright-core` >= 1.49 ada di project; siapkan `drive.config.json` bila butuh build/env khusus.
2. Jalankan `$DR start --build` (atau `--fresh` untuk first-run, `--dev` untuk dev server). Periksa `status`.
3. Ambil `snapshot` atau `screenshot` sebelum berinteraksi; cari elemen lewat role dan nama.
4. Lakukan aksi: `click`, `fill`, `select`, `press`, `wait`; untuk inspeksi pakai `eval` (renderer) atau `main` (main process).
5. Baca `logs --lines 80` untuk `[renderer:error]`/`[renderer:pageerror]`, lalu ambil screenshot hasil.
6. Jalankan `$DR stop` — selalu, termasuk setelah kegagalan — dan pastikan proses berhenti.
7. Laporkan bukti: status, screenshot, potongan log, dan exit code perintah.

## Perintah kunci

```bash
DR=<this skill's directory>/scripts/drive.mjs

$DR start --build          # build lalu jalankan; profile 'default'
$DR status                 # app hidup? window mana?
$DR snapshot               # accessibility tree
$DR click 'role=button[name="Get started"]'
$DR fill 'role=textbox[name="Email"]' 'test@example.com'
$DR press Enter
$DR wait 'text=Welcome'
$DR screenshot --out /tmp/app.png
$DR eval 'document.title'
$DR main 'require("electron").app.getVersion()'
$DR logs --lines 80
$DR stop
```

Konfigurasi `drive.config.json` (semua field opsional):

```json
{
  "build": "npm run build",
  "args": ["."],
  "env": { "APP_DATA_DIR": "{profile}/data" },
  "logFile": "logs/main.log",
  "dev": {
    "args": ["."],
    "env": { "ELECTRON_RENDERER_URL": "http://localhost:5173" },
    "url": "http://localhost:5173"
  }
}
```

## Aturan kerja

- Do not use it for web apps without Electron, or for multi-window flows (see
- **Start options:**
- `--build`: run the config's `build` command first. **Needed after any
- `--fresh`: wipe the scratch profile, which gives you the app's first-run
- `--profile <name>`: a separate scratch profile.
- `--dev`: see Step 5.
- **Targets** are Playwright selectors. Prefer `role=button[name="…"]` from
- **`--`** ends the flags. Put it before text that starts with dashes:
- Other commands: `select <target> <value|label>`, `press <key>`,
- `args`: what Electron is launched with: an app directory whose
- `env`: added to the app's environment. `{profile}` becomes the scratch
- `logFile`: a log file relative to the profile directory, shown by `logs`.
- ✅ **Look before acting.** Take a `snapshot` or `screenshot` first. The same
- ✅ **Check `logs`** for `[renderer:error]` and `[renderer:pageerror]` after
- ✅ **Prefer the production build.** It catches failures that only show up
- ✅ **Always `stop`**, including after a failure. `stop` reports how the app

## Rujukan

- references/asli.md
- scripts/daemon.mjs
- scripts/drive.mjs
- scripts/lib.mjs
- scripts/lib.test.mjs

## Jebakan

- Jangan memakai wrapper script npm/yarn (`yarn drive`); yarn 1 memecah argumen dan membuang kutip di dalam `eval`/`main`.
- Jangan memasang `electron` atau `playwright-core` sendiri; minta pengguna memasangnya di project.
- Jangan pernah mengarahkan driver ke data pengguna asli; setiap launch memakai scratch profile, tetapi data di luar `userData` (DB, cache, library) tidak ikut pindah — arahkan dengan `env` bila perlu.
- `eval`/`main` mengembalikan JSON; DOM node atau fungsi menjadi `{}`/`undefined`. Kembalikan data polos (`el.textContent`).
- Teks yang diawali tanda hubung butuh `--` sebelum target: `$DR fill 'role=textbox[name="Args"]' -- --verbose`.
- Hanya satu window yang digerakkan dan satu app per project; `start` menolak bila masih ada yang hidup.
- Di Windows jalankan `node scripts/drive.mjs`; kill process-tree hanya POSIX.

## Guardrail

- Selalu `stop`, termasuk setelah error, agar tidak ada Electron menggantung.
- Jangan menunjuk ke akun produksi atau direktori data nyata; gunakan profile scratch dan variabel `env`.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan mengklaim UI benar hanya dari snapshot; sertakan screenshot atau log sebagai bukti.

## Kriteria selesai

- `status` menunjukkan app berhenti setelah `stop`.
- Ada bukti yang bisa diperiksa: snapshot/screenshot, potongan log, dan exit code.
- Perubahan UI yang diminta terlihat di screenshot; error renderer tidak muncul atau dijelaskan.
- Tidak ada proses Electron tersisa dan tidak ada data pengguna yang tersentuh.

## Sumber

- https://playwright.dev/docs/api/class-electron
- https://playwright.dev/docs/api/class-electronapplication
- https://github.com/Search-3D/electron-drive-skill
- `references/asli.md` (berkas lokal skill ini)
