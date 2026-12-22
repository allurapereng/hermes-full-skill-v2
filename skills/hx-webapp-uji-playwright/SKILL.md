---
name: hx-webapp-uji-playwright
description: 'Use when uji webapp lokal pakai Playwright.'
version: 1.1.0
author: kurasi-hermes
license: Apache-2.0
category: security
tags: [playwright, browser, webapp, screenshot, console, regresi-ui]
triggers: [uji webapp lokal, tangkapan layar bukti, regresi UI, error konsol JS]
dependencies: [python3, playwright, google-chrome, curl]
metadata:
  hermes:
    category: security
    tags: [playwright, browser, webapp, screenshot, console, regresi-ui]
    related_skills: [hx-web-audit-aksesibilitas, agent-browser]
---

# Uji webapp lokal dengan bukti (server → tunggu → ukur → tangkap)

"Kelihatannya jalan" bukan bukti. Prosedur ini menjalankan browser sungguhan ke aplikasi lokal, menunggu
JavaScript selesai, lalu mengukur empat hal yang bisa dibantah: status HTTP, elemen yang muncul, pesan
konsol, dan error JS. Setiap uji wajib menyisakan `hasil.json` + `layar.png` yang bisa dibuka ulang.

## When to use

- Aplikasi web lokal baru diubah dan harus dibuktikan masih berfungsi (regresi UI).
- Perlu tangkapan layar + log konsol sebagai lampiran temuan atau PR.
- Ingin memastikan elemen dinamis benar-benar muncul, bukan hanya ada di HTML mentah.

Bukan untuk: menguji API tanpa UI (`curl`/`httpie`), audit aksesibilitas WCAG (`hx-web-audit-aksesibilitas`),
atau aplikasi yang butuh login berlapis (tambahkan penyimpanan sesi dulu).

## Prasyarat

- `python3 -m pip install playwright` (paket saja, browser tidak diunduh).
- Chrome sistem di `/usr/bin/google-chrome`; jalankan dengan `--no-sandbox` bila root.
- Server aplikasi di `127.0.0.1` port `8861` (rentang lane 88xx, jangan bertabrakan).
- Satu tujuan uji yang jelas: teks/selektor yang harus muncul, dan satu yang harus tidak muncul.

## Prosedur

1. Nyalakan server lebih dulu, catat PID agar bisa dimatikan:
```bash
cd /root/.hermes/labs/<lab> && (nohup python3 server.py > server.log 2>&1 & echo $! > server.pid)
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8861/    # harus 200
```
2. Bila aplikasi punya perintah start sendiri, bungkus dengan pengelola siklus hidup (server mati sendiri):
```bash
python3 scripts/with_server.py --server "npm run dev" --port 5173 -- python3 scripts/uji_halaman.py --url http://127.0.0.1:5173/
```
3. Tulis harapan sebagai argumen, bukan mata: teks yang wajib ada, selektor yang dihitung, ambang minimum.
4. Jalankan uji dengan `wait_until="networkidle"` lalu `wait_for_selector` — jangan membaca DOM sebelum itu:
```bash
python3 scripts/uji_halaman.py --url http://127.0.0.1:8861/ --tunggu '#daftar li' \
  --harap-teks "siap" --selektor '#daftar li' --min 3 --outdir bukti-positif
```
5. Baca `bukti-positif/hasil.json`: `status` < 400, `jumlah` ≥ `--min`, `error_js` kosong. Konsol boleh
   memuat 404 favicon; selain itu selidiki.
6. Jalankan kontrol negatif pada halaman yang sama — teks mustahil + ambang mustahil:
```bash
python3 scripts/uji_halaman.py --url http://127.0.0.1:8861/ --tunggu '#daftar li' \
  --harap-teks "teks-yang-tidak-ada" --selektor '#daftar li' --min 5 --outdir bukti-negatif   # harus exit 1
```
7. Uji satu halaman statis (`/statis`, tanpa JS) untuk memastikan skrip juga menangani jalur non-dinamis.
8. Bila server dijalankan manual, matikan setelah bukti tercatat:
```bash
kill "$(cat server.pid)" && rm -f server.pid
```

## Kriteria bukti

- `hasil.json` uji positif: `status` 200, `jumlah` ≥ ambang, `error_js: []`.
- `layar.png` ada dan bisa dibuka (bukan berkas 0 byte).
- Uji negatif mencetak `GAGAL:` dan exit 1 — bukan lulus karena selektor tidak pernah dicek.
- Uji halaman statis mencetak `LULUS` tanpa error JS.
- `konsol.txt` memuat pesan aplikasi (bukti JS benar-benar berjalan), bukan hanya 404 favicon.

## Jebakan

- `page.content()` sebelum `networkidle` mengembalikan kerangka kosong; elemen dinamis belum ada.
- 404 `favicon.ico` muncul sebagai error konsol di hampir semua halaman — jangan dihitung sebagai bug.
- Sebagai root, Chrome tanpa `--no-sandbox` gagal `Running as root without --no-sandbox`.
- Playwright tanpa `executable_path` mencari browser unduhan sendiri yang belum ada di VPS ini.
- Aplikasi ber-websocket tidak pernah `networkidle`; ganti ke `domcontentloaded` + `wait_for_selector`.
- `networkidle` resmi berlabel *discouraged* dan baru selesai setelah 500 ms tanpa koneksi — halaman yang polling berkala juga tidak pernah mencapainya.
- Port bentrok menghasilkan halaman server lain yang juga 200 — cek judul di `hasil.json`, bukan hanya status.

## Verifikasi

- Ulangi uji positif dua kali; `jumlah` harus sama. Beda hasil = selektor tidak deterministik.
- Pastikan uji negatif exit 1 dengan `echo $?` tepat setelah perintah (pipa `| tail` menelan kode keluar).
- Buka `layar.png` dan cocokkan dengan `judul` di `hasil.json`; salah judul berarti port tertukar.
- Hapus `bukti-*` lama sebelum menjalankan ulang supaya tidak terbaca bukti basi.

## Rujukan

- `references/dorks.md` — pola grep pencari selektor, teks, dan pemicu error konsol.
- `references/lab-web.md` — fixture 8861, isi skrip, dan arti tiap medan `hasil.json`.
- `provenance.md` — sumber, SHA, lisensi Apache-2.0, dan perubahan.

## Sumber diperiksa

- `https://playwright.dev/python/docs/api/class-page` — `page.goto(waitUntil="networkidle")` dan `waitForLoadState("networkidle")` berlabel DISCOURAGED; state itu selesai setelah tidak ada koneksi jaringan selama 500 ms (dibuka 2026-12-21).
- `https://siterender.cc/blog/playwright-networkidle-what-to-wait-for` — docs menyarankan assertion/locator, bukan `waitForSelector`; `goto` + `locator.waitFor` mengembalikan isi, bukan kerangka (dibuka 2026-12-21).
- `https://playwright.dev/python/docs/api/class-browsertype` — `browser_type.launch()` menerima `executable_path`/args untuk memakai Chrome sistem (dibuka 2026-12-21).
