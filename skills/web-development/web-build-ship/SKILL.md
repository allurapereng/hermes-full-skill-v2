---
name: web-build-ship
description: "Use when building and shipping a real static site."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [web, static-site, performance, accessibility, deploy]
triggers:
  - "operator minta membuat website, panel, atau halaman yang benar-benar dipakai"
  - "halaman lambat, luber di HP, atau teks sulit dibaca"
  - "akan deploy ke Cloudflare Pages/Worker, GitHub Pages, atau hosting sendiri"
  - "butuh bukti rilis berupa angka dan tangkapan layar"
dependencies: [python3, curl, playwright]
metadata:
  hermes:
    category: web-development
    tags: [web, static-site, performance, accessibility]
    related_skills: [web-visual-elite, publish-site, live-web-dashboard]
---

# Web Build & Ship

Membangun halaman yang benar-benar dipakai lalu mengirimkannya ke hosting nyata: satu halaman
menjawab tiga hal, byte dijaga dengan angka, kontras diukur, dan bukti rilis berupa dua tangkapan
layar (1440 dan 390 px). Soal rupa ada di `web-visual-elite`; deploy berversi ada di `publish-site`.

## When to use

- Operator meminta website/panel/halaman yang harus dipakai, bukan mockup.
- Halaman sudah ada tetapi lambat, overflow di ponsel, atau ada teks tak terbaca.
- Akan deploy ke Cloudflare Pages/Worker, GitHub Pages, atau hosting sendiri.
- Perlu membuktikan rilis dengan angka (byte, kontras, overflow), bukan "sudah bagus".
- **Bukan untuk:** sekadar eksplorasi visual tanpa niat rilis (pakai `web-visual-elite` atau
  `sketch`); deploy berversi/tag dan rollback (pakai `publish-site`); aplikasi dengan server runtime
  persisten.

## Langkah kerja

1. Tulis tiga baris "siapa/apa · bukti · aksi" sebelum menulis HTML.
2. Bangun statis: `index.html` + CSS + JS + `data.json`; jangan menambah framework bila tidak perlu.
3. Audit byte aset sebelum browser (`asset_scan.py`), perbaiki aset di atas cap.
4. Audit halaman di 1440 dan 390 px (`page_audit.py --lebar 1440,390 --ketat`).
5. Perbaiki pelanggaran sampai LULUS; ulangi setelah tiap perubahan tata letak.
6. Deploy lewat jalur di tabel, verifikasi URL publik dengan `curl -sI` (status, content-type,
   cache-control), lalu audit URL publik sekali lagi.
7. Simpan dua tangkapan layar dan keluaran audit di laporan.

## Contoh

```bash
# 1) bangun statis minimal, tanpa framework
#    index.html + style.css + app.js + data.json
# 2) audit byte sebelum browser
python3 scripts/asset_scan.py ./site --cap-kb 300
# 3) audit dua viewport: 1440 dan 390 px
python3 scripts/page_audit.py http://127.0.0.1:8080/ --lebar 1440,390 --ketat
# 4) deploy + verifikasi header publik
curl -sI https://contoh.example/ | grep -Ei 'content-type|cache-control'
```

Keluaran yang diharapkan: `asset_scan.py` menampilkan total byte per jenis aset lalu `LULUS` atau
daftar berkas di atas cap; `page_audit.py` mencetak jumlah pelanggaran kontras/overflow per lebar
dan berhenti dengan kode keluar bukan nol bila `--ketat` gagal. Simpan kedua keluaran itu dan dua
tangkapan layar di laporan rilis.

## Edge case

- **Font/iframe pihak ketiga**: bisa menggeser layout dan menaikkan CLS; pasang dimensi eksplisit
  atau preload font.
- **Gambar tanpa width/height**: penyebab CLS; beri ukuran atau aspect-ratio.
- **Kontras di atas gambar**: rasio teks vs latar harus diukur di area tergelap/terang.
- **Halaman sangat ringan tetapi lambat**: cek TTFB/server dan cache, bukan hanya ukuran aset.
- **Deploy sukses tetapi 404**: periksa base path, routing SPA, dan nama berkas huruf besar/kecil.
- **Cache lama**: HTML sebaiknya revalidate; aset ber-hash boleh immutable. Jangan cache HTML lama.

## Guardrail

- Jangan merilis `localhost`, IP internal, token, atau `.env` ke hosting publik.
- Jangan mengklaim lulus tanpa menjalankan audit dan menyimpan keluarannya.
- Jangan mengorbankan keterbacaan demi animasi atau skor; hormati `prefers-reduced-motion`.
- Jangan menambah dependensi berat tanpa alasan yang diukur.
- Hanya deploy ke akun/infrastruktur yang diizinkan pengguna.

## Kriteria selesai

- [ ] `page_audit.py --ketat` keluar 0 untuk 1440 dan 390 px.
- [ ] 0 galat konsol, 0 respons ≥ 400 (kecuali favicon), 0 overflow horizontal di 390 px.
- [ ] 0 teks di bawah 4,5:1 (teks besar ≥ 24 px boleh 3:1).
- [ ] LCP ≤ 2,5 dtk, INP ≤ 200 ms, CLS ≤ 0,1 pada pengukuran yang tersedia.
- [ ] Tidak ada localhost/IP internal; cache-control sesuai; dua tangkapan layar tersimpan.

## 1. Aturan satu halaman

Satu halaman = satu pekerjaan. Sebelum menulis HTML, jawab tiga baris ini:

1. **Siapa + apa**: satu judul yang menyebut subjek dan pekerjaannya
   ("ANAZMEDIA MONITORING SYSTEM · CCR1009"), bukan "Dashboard".
2. **Bukti**: angka/isi nyata di layar pertama (341 sesi, 367 online, 10 ms),
   bukan ilustrasi atau slogan.
3. **Aksi berikutnya**: satu tombol/tautan yang jelas (Segarkan, Buka panel, Unduh).

Kalau salah satu tidak ada, halaman itu belum jadi — apa pun bagusnya warna.

## 8. Prosedur

1. Tulis tiga baris "siapa/apa · bukti · aksi" (bagian 1).
2. Bangun statis: `index.html` + `app.css` + `app.js` + `data.json` (bagian 2).
3. Audit byte statis sebelum browser: `asset_scan.py <dir>` (menemukan aset > cap).
4. Audit halaman: `page_audit.py <url> --lebar 1440,390 --ketat`.
5. Perbaiki pelanggaran sampai **LULUS**; ulangi setelah tiap perubahan tata letak.
6. Deploy lewat jalur di tabel; verifikasi URL publik dengan `curl -sI` (status,
   `Content-Type`, `Cache-Control`) lalu audit URL publik itu sekali lagi.
7. Simpan dua tangkapan layar + keluaran audit di laporan.

## 9. Gerbang keras

- [ ] `page_audit.py --ketat` keluar **0** untuk 1440 dan 390 px.
- [ ] 0 galat konsol, 0 respons ≥ 400 (selain `favicon.ico`, yang bukan bug).
- [ ] 0 luber horizontal di 390 px.
- [ ] 0 teks di bawah 4,5:1 (kecuali teks ≥ 24 px, ambang 3:1).
- [ ] Tidak ada `localhost`/IP internal di berkas yang dirilis.
- [ ] `Cache-Control` terpasang sesuai tabel; HTML tidak di-cache lama.
- [ ] Dua tangkapan layar tersimpan dan angkanya disebut.

## Perintah

```bash
S=~/.hermes/skills/web-development/web-build-ship/scripts
python3 $S/page_audit.py http://127.0.0.1:8080/mikrotik/ --lebar 1440,390 --ketat
python3 $S/page_audit.py https://data-bot.my.id/mikrotik/ --tunggu 2000 --json
python3 $S/asset_scan.py /root/mikrotik-php/hosted --cap-kb 300
python3 $S/cek_visual_ketat.py https://data-bot.my.id/ --lebar 1440,390 --json
python3 $S/cek_visual_ketat.py https://data-bot.my.id/x402/katalog.html --lebar 390
curl -sI --http1.1 https://data-bot.my.id/mikrotik/ | grep -Ei 'cache-control|strict-transport|content-type'
curl -s --http1.1 -o /dev/null -w '%{http_code} %{size_download} %{time_total}\n' https://data-bot.my.id/mikrotik/
```

## Verifikasi

- Jalankan `scripts/asset_scan.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/10-jebakan-gejala-sebab-perbaikan.md` — 10. Jebakan (gejala → sebab → perbaikan)
- `references/2-arsitektur-statis-dulu.md` — 2. Arsitektur: statis dulu
- `references/9b-halaman-ada-tapi-lambat-bengkak-audit-sis.md` — 9b. Halaman ada tapi lambat/bengkak — audit sisi server dulu
- `references/7b-animasi-interaksi-lenis-rive-di-halaman-n.md` — 7b. Animasi & interaksi (Lenis/Rive) di halaman nyata
- `references/7-aturan-tangkapan-layar.md` — 7. Aturan tangkapan layar

## Rujukan lanjutan

- `references/6-deploy-pilih-jalur-lalu-buktikan.md`
- `references/2b-halaman-bukti-status-untuk-penjual-api-an.md`
- `references/referensi.md`
- `references/4-cls-lcp-yang-boleh-jadi-gerbang-yang-tidak.md`
- `references/5-kontras-diukur-bukan-dikira.md`
- `references/3-anggaran-aset-gerbang-keras.md`

## Sumber

- `https://web.dev/articles/vitals` — ambang Core Web Vitals: LCP 2,5 dtk, INP 200 ms, CLS 0,1
  (dibuka 2026-12-21).
- `https://w3.org/WAI/WCAG22/Understanding/contrast-minimum.html` — WCAG 2.2 SC 1.4.3 kontras teks
  minimum 4,5:1 (3:1 untuk teks besar) (dibuka 2026-12-21).
- `https://developer.mozilla.org/en/docs/Web/HTTP/Headers/Cache-Control` — direktif Cache-Control
  dan perilaku cache browser (dibuka 2026-12-21).
