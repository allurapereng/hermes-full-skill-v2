---
name: dogfood
description: "Use when exploratory QA of a web app with evidence."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
  - qa
  - dogfood
  - browser
  - evidence
triggers:
  - exploratory QA aplikasi web untuk cari bug
  - minta laporan bug dengan screenshot dan langkah reproduksi
  - cek pengalaman mobile/responsif pakai ukur viewport
dependencies:
  - browser toolset
  - browser_console
  - CDP
metadata:
  hermes:
    category: software-development
---

# Dogfood: Systematic Web Application QA Testing

## When to Use
Exploratory QA of web apps: find bugs, evidence, reports.

- "uji aplikasi web ini, cari bug, dan buat laporan dengan bukti".
- "cek alur signup/login sampai checkout" — uji end-to-end, input valid dan invalid.
- "pastikan rapi di HP" — pass mobile terukur (viewport 390×844).
- "fitur X rusak?" — reproduksi, ambil error konsol, screenshot `annotate=true`.

Bukan untuk: unit/integration test otomatis (pakai Playwright/e2e-testing), atau audit keamanan (pakai skill security); juga bukan untuk menilai desain visual dari screenshot saja tanpa ukur.

## Alur kerja

1. Tetapkan target URL, scope (area/fitur atau full site), dan direktori output (default `./dogfood-output`).
2. Buka halaman, ambil `browser_snapshot`, catat kondisi awal, dan cek `browser_console()`.
3. Telusuri alur utama end-to-end (navigasi, form, multi-step); setelah tiap aksi besar cek konsol lagi.
4. Uji input valid dan invalid: kosong, teks sangat panjang, karakter khusus, klik cepat berulang.
5. Untuk mobile: set viewport via CDP, muat ulang tanpa cache, lalu ukur `scrollWidth` vs `innerWidth` dan daftar elemen offender (lihat resep di bawah).
6. Ambil bukti tiap temuan: langkah reproduksi, screenshot (`annotate=true` bila perlu), pesan konsol.
7. Tulis laporan: severity, langkah, hasil diharapkan vs nyata, bukti, `MEDIA:<path>` untuk screenshot.
8. Ulangi temuan kritis dengan urutan bersih (reload) — pastikan bukan efek state lama.

```bash
npx playwright screenshot --viewport-size=390,844 https://example.com mobile.png
npx playwright screenshot --full-page https://example.com full.png
```

## Overview

This skill guides you through systematic exploratory QA testing of web applications using the browser toolset. You will navigate the application, interact with elements, capture evidence of issues, and produce a structured bug report.

## Prerequisites

- Browser toolset must be available (`browser_navigate`, `browser_snapshot`, `browser_click`, `browser_type`, `browser_vision`, `browser_console`, `browser_scroll`, `browser_back`, `browser_press`)
- A target URL and testing scope from the user

## Inputs

The user provides:
1. **Target URL** — the entry point for testing
2. **Scope** — what areas/features to focus on (or "full site" for comprehensive testing)
3. **Output directory** (optional) — where to save screenshots and the report (default: `./dogfood-output`)

## Tools Reference

| Tool | Purpose |
|------|---------|
| `browser_navigate` | Go to a URL |
| `browser_snapshot` | Get DOM text snapshot (accessibility tree) |
| `browser_click` | Click an element by ref (`@eN`) or text |
| `browser_type` | Type into an input field |
| `browser_scroll` | Scroll up/down on the page |
| `browser_back` | Go back in browser history |
| `browser_press` | Press a keyboard key |
| `browser_vision` | Screenshot + AI analysis; use `annotate=true` for element labels |
| `browser_console` | Get JS console output and errors |

## Mobile / responsive pass (wajib bila user bilang "rapi di HP")

Jangan menilai mobile dari screenshot saja — ukur. Urutan:

1. Set viewport lewat CDP: `cdp('Emulation.setDeviceMetricsOverride', width=390, height=844, deviceScaleFactor=1, mobile=False)`.
   Flag `mobile=True` sering **tidak menempel** di harness (viewport tetap desktop) sementara `devicePixelRatio` ikut berubah —
   gejala: DPR 3 tapi `innerWidth` masih 1280. Pakai `mobile=False` lalu konfirmasi `innerWidth == 390` sebelum menyimpulkan apa pun.
2. Paksa muat ulang tanpa cache (`goto_url(url + '?v=' + ts)` lalu `js('location.reload(true)')`). CSS baru sering tidak terpakai
   karena browser menyajikan salinan lama — bukan karena media query salah.
3. Ukur, jangan kira-kira:
```js
({vw: innerWidth, docW: document.documentElement.scrollWidth,
  overflow: document.documentElement.scrollWidth > innerWidth + 1,
  offenders: [...document.querySelectorAll('body *')]
    .filter(el => { const r = el.getBoundingClientRect();
      return r.width > 0 && (r.right > innerWidth + 1 || r.left < -1); })
    .slice(0, 10).map(el => el.tagName + '.' + el.className),
  errs: (window.__errs || []).length})
```
4. Target lulus: `docW ≤ vw`, tidak ada elemen di luar viewport (kecuali di dalam wadah `overflow-x:auto`), tombol ≥ 40 px,
   dan 0 error JS.

**Pitfall yang paling sering:** tabel `min-width: 540px` yang diubah jadi "kartu" di mobile tetap mewarisi min-width itu →
sel tabel melebar (mis. `96px 408px` di kartu 366px) dan **nilai terdorong keluar layar**; yang terlihat hanya label kosong.
Perbaikan: di dalam media query kartu, set `table{min-width:0 !important; width:100% !important}` dan
`.tablewrap{overflow:visible !important}`. Verifikasi dengan `getComputedStyle(td).gridTemplateColumns` (jumlah kolom harus
≤ lebar kartu), bukan dengan mata.

Resep lengkap (CSS kartu, breakpoint, cek scroll internal): `references/mobile-responsive-audit.md`.

## Tips

- **Always check `browser_console()` after navigating and after significant interactions.** Silent JS errors are among the most valuable findings.
- **Use `annotate=true` with `browser_vision`** when you need to reason about interactive element positions or when the snapshot refs are unclear.
- **Test with both valid and invalid inputs** — form validation bugs are common.
- **Scroll through long pages** — content below the fold may have rendering issues.
- **Test navigation flows** — click through multi-step processes end-to-end.
- **Check responsive behavior** by noting any layout issues visible in screenshots.
- **Don't forget edge cases**: empty states, very long text, special characters, rapid clicking.
- When reporting screenshots to the user, include `MEDIA:<screenshot_path>` so they can see the evidence inline.

## Jebakan

- **Screenshot bukan ukuran.** `mobile=True` sering tidak menempel (DPR berubah, `innerWidth` tetap desktop); pakai `mobile=False` dan konfirmasi `innerWidth == 390`.
- **CSS lama tersaji dari cache** → `?v=<ts>` + reload; jangan salahkan media query.
- **Tabel `min-width:540px` di kartu mobile** mewarisi min-width → sel melebar dan nilai terdorong keluar layar; perbaiki `table{min-width:0 !important}` dan `.tablewrap{overflow:visible !important}`.
- **Error konsol senyap** adalah temuan; selalu cek setelah navigasi dan interaksi besar.
- **State lama** bisa membuat bug tampak hilang/ada; ulangi dari reload bersih.
- **`annotate=true`** membantu saat ref snapshot tidak jelas, tapi bukan pengganti langkah teks.
- **Input hanya valid** tidak menguji validasi; coba kosong, panjang, karakter khusus, klik ganda.
- **Jangan lapor tanpa reproduksi** — sertakan langkah minimal.

## Guardrail

- Jangan mengisi data pribadi nyata ke form uji; pakai data sintetis.
- Jangan menghapus/mengubah data produksi saat QA; tanyakan scope tulis.
- Jangan menutupi error konsol di laporan; cantumkan juga yang belum jelas.
- Jangan mengklaim "rapi di HP" tanpa pengukuran `scrollWidth ≤ innerWidth`.
- Jangan menganggap screenshot sekali jalan sebagai bukti stabil; ulangi 2×.

## Kriteria selesai

- [ ] Alur utama diuji end-to-end, termasuk input valid dan invalid.
- [ ] Setiap temuan punya langkah reproduksi + bukti (screenshot/konsol).
- [ ] Error konsol dicatat setelah navigasi dan aksi besar.
- [ ] Mobile diukur (`docW ≤ vw`, tanpa offender, tombol ≥40 px, 0 error JS).
- [ ] Laporan memuat severity dan `MEDIA:<path>` untuk screenshot.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- `https://developer.chrome.com/docs/devtools/device-mode` — emulasi perangkat/responsif DevTools sebagai acuan viewport.
- `https://developer.chrome.com/docs/devtools/console` — membaca error dan log konsol.
- `https://developer.chrome.com/docs/devtools/network` — memeriksa permintaan jaringan saat alur gagal.
- `https://playwright.dev/docs/intro` — screenshot CLI dan uji browser berulang.

## Detail references
- `references/workflow.md` — Workflow
