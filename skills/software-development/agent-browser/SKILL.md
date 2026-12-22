---
name: agent-browser
description: "Use when driving Chrome via the agent-browser CLI."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: ok-skills
tags: [browser, automation, cdp, chrome, cli, accessibility-tree]
triggers: ["automate a site from the terminal", "click and fill a web form with Chrome", "take an accessibility snapshot of a page", "scrape a JS-rendered page", "need a headless browser for an agent"]
metadata:
  hermes:
    category: software-development
---

# agent-browser

Browser automation CLI untuk agent: Chrome/Chromium lewat CDP, snapshot accessibility tree dengan
ref `@eN`, sesi persisten, auth vault, rekaman video. Native Rust, tanpa dependency Playwright/
Puppeteer. Cocok ketika curl tidak cukup (JS render, login, klik).

## When to use

- Halaman butuh JS render, login, atau interaksi (klik, isi form, unduh).
- Perlu snapshot accessibility tree + ref elemen (`@e1`) yang stabil untuk diklik/diisi.
- QA eksploratif, uji alur signup/checkout, atau verifikasi tampilan lewat screenshot.
- Bukan untuk: scrape statis sederhana (pakai `curl`/`web_extract`), aplikasi desktop Electron
  (pakai `agent-browser skills get electron`), atau browser milik user yang sudah terbuka tanpa izin.

## Start here

File ini stub penemuan. Sebelum menjalankan perintah, muat panduan dari CLI (versinya mengikuti
instalasi):

```bash
agent-browser skills get core          # loop, wait, tugas umum, troubleshooting
agent-browser skills list              # semua skill yang tersedia di versi terpasang
```

Skill khusus:

```bash
agent-browser skills get electron          # app desktop (VS Code, Slack, Discord, Figma)
agent-browser skills get slack             # otomasi workspace Slack
agent-browser skills get dogfood           # QA eksploratif / bug hunt
agent-browser skills get derive-client     # rekam HAR → klien API standalone
agent-browser skills get webmcp-gen        # bangun tool WebMCP
agent-browser skills get modern-web-guidance
agent-browser skills get vercel-sandbox
agent-browser skills get vercel
agent-browser skills get agentcore
```

## Alur kerja

1. Pasang: `npm i -g agent-browser && agent-browser install`.
2. Buka halaman: `agent-browser open <url>` (atau `open` tanpa URL untuk mulai di `about:blank`).
3. Ambil snapshot untuk melihat struktur + ref: `agent-browser snapshot` (`-i` untuk interaktif).
4. Aksi memakai ref/selector: `click @e1`, `fill @e2 "teks"`, `press Enter`, `select`.
5. Tunggu kondisi yang terlihat (teks/elemen), bukan `sleep` buta; gunakan `wait` sesuai `skills get core`.
6. Screenshot untuk bukti: `agent-browser screenshot shot.png --full`.
7. Tutup: `agent-browser close` (atau `close --all`).

## Perintah nyata

```bash
npm i -g agent-browser && agent-browser install
agent-browser --session kerja open https://example.com
agent-browser snapshot
agent-browser click @e1
agent-browser fill @e2 "hello"
agent-browser press Enter
agent-browser screenshot --full --if-changed
agent-browser eval "document.title"
agent-browser read https://example.com
agent-browser close
```

```bash
# isi teks yang diawali tanda hubung: opsi dulu, lalu -- sebelum teks literal
agent-browser fill "#search" -- --json
```

## Jebakan

- Ref `@eN` berlaku untuk snapshot terakhir; setelah navigasi/DOM berubah, snapshot ulang.
- `sleep` tidak reliable; tunggu elemen/teks atau event.
- `--json` disarankan untuk parsing; output manusia tidak stabil untuk regex.
- Sesi berbeda tidak berbagi state kecuali `--session` sama; default bisa bentrok antar proses.
- Login: jangan mengetik kata sandi di chat; pakai vault/2FA resmi atau sesi yang diotorisasi.
- `agent-browser install` mengunduh Chromium; di sandbox tanpa jaringan ini gagal — cek dulu.
- Perintah tak dikenal keluar dengan status 1, termasuk saat minta help perintah itu.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Screenshot/snapshot terakhir harus menunjukkan keadaan yang diklaim.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- [agent-browser — Commands](https://agent-browser.dev/commands)
- [agent-browser — Installation](https://agent-browser.dev/installation)
- [agent-browser — Snapshots](https://agent-browser.dev/snapshots)
- [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser)
