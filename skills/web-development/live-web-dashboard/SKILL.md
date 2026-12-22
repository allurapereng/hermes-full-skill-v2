---
name: live-web-dashboard
description: "Use when membangun atau memperbaiki dashboard bot."
version: 1.2.0
author: Hermes Agent
license: MIT
tags: [dashboard, frontend, web, verifikasi, template, sse]
triggers:
  - operator minta bikin/update/perbaiki dashboard web bot
  - panel live menampilkan data basi atau tidak render
  - adaptasi template HTML jadi halaman monitoring
  - dashboard perlu grafik/feed real-time dan uji viewport
dependencies: [node, python3, playwright]
metadata:
  hermes:
    category: web-development
    tags: [dashboard, frontend, web, verifikasi]
    related_skills: [impeccable, claude-design, agent-office-panel, web-build-ship]
---

# Live web dashboard (panel monitoring bot)

Kelas: membangun / memperbaiki halaman dashboard bot ber-data-live (Express/static, API `/api/*`,
tema gelap, mobile-ready). Ikuti urutan ini; verifikasi selalu di browser, bukan hanya di JSON.

## When to use

- Operator minta bikin / update / perbaiki dashboard web bot (halaman monitoring, panel status,
  halaman data live).
- Mengadaptasi template HTML jadi dashboard, atau mendebug halaman (scroll macet, nav macet, data
  tidak render, label sumber ambigu).
- Melaporkan hasil dashboard ke operator.
- **Bukan untuk:** landing page statis/marketing (pakai `web-build-ship`); aplikasi CRUD penuh dengan
  auth (pakai skill framework); menggambar ilustrasi (pakai skill desain).

## Langkah kerja

1. **Cek panel induk dulu**: port 8080, proses pm2/systemd, route yang sudah ada — jangan membuat
   server kedua untuk halaman yang sama.
2. **Tentukan sumber data** dan umurnya: kolom waktu pindai (`t_lihat`), bukan waktu render.
3. **Bangun halaman** dengan urutan: kontrak JSON → render tabel/kartu → grafik → kontrol interaktif.
4. **Tandai data basi** (> 10 menit) dengan label `DATA TERTUNDA <N> menit`; jangan menyembunyikannya.
5. **Uji di dua viewport** (390 px dan 1440 px) dan dua mode (data ada / data kosong / API mati).
6. **Uji interaksi**: klik kontrol, isi filter, muat ulang — state harus konsisten, tanpa error console.
7. **Lapor dengan bukti**: path skrip verifikasi, screenshot, dan laporan overflow.

## Data pasar yang bisa basi (panel pemindai koin)

- Ukur umur dari kolom waktu pindai; bila baris terbaru > 10 menit, tampilkan label `DATA TERTUNDA`
  + jam pindai terakhir, dan jangan menyodorkan tombol aksi sebagai "sekarang".
- Bila jalur baca khusus kosong/basi, jatuh ke tabel pemindai mentah lalu beri label sumbernya
  (`scanner`, bukan `analisa`); jangan mengosongkan halaman karena satu jalur kosong.
- Filter permintaan operator = parameter (rilis ≤ 4 jam, MC ≥ 5.000) yang tampil sebagai chip bisa
  dilepas, bukan konstanta di kode. Urutan default: sinyal terkuat, umur termuda sebagai pemecah seri.
- Dua tingkat keputusan: `LAYAK` (lolos semua gerbang) dan `PANTAU` (lolos sebagian, alasan ditulis).
  Gerbang keamanan wajib (mint/freeze dicabut, pajak ≤ 500 bps, top10 ≤ 75%, dev ≤ 15%) — koin gagal
  gerbang tidak boleh masuk `LAYAK` walau skornya tinggi.
- Setiap baris membawa alasan lolos/gagal; skor tanpa alasan tidak bisa diperiksa.

## Memilih transport real-time

| Kebutuhan | Pilihan | Alasan |
|---|---|---|
| Angka berubah tiap beberapa detik, satu arah | **SSE** | resume bawaan (`Last-Event-ID`), lewat HTTP/proxy biasa |
| Dua arah, event kecil dan banyak | WebSocket | perlu framing + resume buatan sendiri |
| Data jarang berubah (< 1/menit) | Poll + `ETag` | paling sederhana, murah |

Pada benchmark dashboard nyata (status 299 KB): setelah putus 30 detik, SSE resume mengirim
**16,5 KB** untuk mengejar ketertinggalan, sedangkan koneksi baru mengirim **302 KB** snapshot.
SSE punya nomor event + `Last-Event-ID` bawaan; WebSocket harus menyimpan sequence sendiri.

## Contoh

```bash
# verifikasi interaksi + overflow di dua viewport
python3 scripts/cek_panel_playwright.py http://127.0.0.1:8080/panel --viewport 390 --viewport 1440
```

```js
// SSE dengan resume di sisi klien (EventSource otomatis mengirim Last-Event-ID)
const es = new EventSource('/api/stream');
es.onmessage = (e) => render(JSON.parse(e.data));
es.onerror = () => setStatus('terputus — mencoba lagi');
```

## Edge case

- **Data basi**: ubah `t_lihat` baris terakhir > 10 menit → label `DATA TERTUNDA` harus muncul.
- **API mati**: halaman menampilkan state galat/label sumber, bukan spinner abadi atau tabel kosong.
- **Stream putus 15 detik**: klien reconnect, status berubah, dan baris tidak terduplikasi.
- **Proxy buffering**: SSE tidak sampai bila `proxy_buffering on`; matikan buffering untuk endpoint stream.
- **Viewport 390 px**: tabel lebar memaksa `min-width` → bungkus jadi kartu atau scroll horizontal
  terkontrol; cek `scrollWidth > clientWidth`.
- **Panel induk sudah jalan**: jangan restart sembarangan; cari PID/pm2 dan restart hanya proses panel.
- **Kontrol segmented**: state aktif bisa macet bila handler menulis ulang DOM — uji klik bolak-balik.

## Guardrail

- Jangan menampilkan angka tanpa sumber/waktu; label sumber dan umur data wajib.
- Jangan menaruh rahasia (token API, path kredensial) di HTML/JS klien.
- Jangan mengklaim "diperbaiki" tanpa screenshot dan exit code skrip verifikasi.
- Jangan mengubah endpoint/perintah yang dipakai proses lain di panel induk tanpa cek pemakai.
- Jangan menghapus berkas panel lama tanpa arsip.

## Kriteria selesai

- `python3 scripts/cek_panel_playwright.py <url>` exit 0 di 390 px dan 1440 px; overflow kosong.
- Label `DATA TERTUNDA`, state API mati, dan reconnect stream terbukti di browser.
- Setiap baris keputusan memuat alasan lolos/gagal, bukan hanya skor.
- Laporan menyebut path skrip, screenshot, dan apa yang belum diuji.

## Detail references

- `references/prosedur.md` — prosedur umum membangun panel.
- `references/pitfall.md` — pitfall panel/dashboard.
- `references/live-feed-panel.md` — WS → snapshot → poll cepat, fallback REST.
- `references/chart-panel.md` — panel grafik candle: kontrak JSON, presisi adaptif, zoom.
- `references/kontrol-dan-tampilan.md` — tombol/segmented control, state aktif, tata letak.
- `references/mobile-layout.md` — mode mobile 390 px, audit overflow, tabel jadi kartu.
- `references/verifikasi-lokal-headless.md` — bukti interaksi halaman loopback via Playwright.
- `scripts/cek_panel_playwright.py` — verifikator interaksi panel (dua viewport).
- `references/signal-board.md`, `references/modul-analitik-panel.md`,
  `references/panel-induk-8080-cek-pengelola-dulu-pm2-atau.md`, `references/aturan-copy-operator.md`.

## Sumber

- `https://robertz.co/benchmarks/protocols/polling-vs-sse-vs-websocket-live-dashboard` — benchmark nyata:
  SSE resume `Last-Event-ID` 16,5 KB vs snapshot baru 302 KB setelah 30 detik; `proxy_buffering`
  membuat update tidak sampai (dibuka 2026-12-21).
- `https://vercel.com/i/websocket-vs-server-sent-events` — panduan memilih SSE vs WebSocket (dibuka 2026-12-21).
