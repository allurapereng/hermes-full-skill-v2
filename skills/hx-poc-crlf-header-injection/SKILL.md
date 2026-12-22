---
name: hx-poc-crlf-header-injection
description: 'Use when input masuk header respons dan bisa disisipi.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: security
tags: [crlf, response-splitting, header-injection, cache-poisoning, owasp]
triggers: [input masuk header, bukti injeksi header, response splitting]
dependencies: [curl, python3, docker]
metadata:
  hermes:
    category: security
    tags: [crlf, response-splitting, header-injection, cache-poisoning, owasp]
    related_skills: [hx-poc-bypass-validasi-upload, hx-ssrf-poc]
---

# CRLF injection / HTTP response splitting

Input yang masuk ke header (`Location`, `Set-Cookie`, header kustom notifikasi email) dipecah oleh `%0d%0a`
sehingga penyerang menambah header sendiri — cookie palsu, cache poisoning, sampai XSS di klien yang
percaya header. Bukti sah: **header baru muncul** di respons, bukan sekadar karakter terlihat di body.
Dampak yang diterima WSTG: web cache poisoning, XSS lewat header, content spoofing, session fixation — jadi satu
header tambahan yang lolos sudah cukup untuk laporan HIGH, bukan "kosmetik".

Lingkungan: Docker lokal (php 8.2-apache). Tanpa dana. Tahun acuan: 2026 (GHSA-5vg9-5847-vvmq, HIGH).

## When to use

- Ada parameter yang nilainya dipantulkan ke header (redirect `to=`, `next=`, email untuk header konfirmasi).
- Ada endpoint yang menyusun header per baris tanpa validasi.
- Perlu membuktikan injeksi header, bukan sekadar redirect terbuka.

Bukan untuk: redirect terbuka tanpa CRLF, atau XSS refleksi di body.

## Prasyarat

- Docker + image `php:8.2-apache` (`docker images | grep php`).
- Lab `crlflab` siap (lihat `references/lab-crlflab.md`), port `:8879`.
- `curl --version`; pengurai header yang jujur (`curl -D-` atau Python `urllib`, jangan percaya body).

## Prosedur

1. Cari parameter yang masuk header (redirect/konfirmasi), catat respons baseline:
```bash
curl -s -m 10 -D- -o /dev/null "http://127.0.0.1:8879/raw.php?h=ok"
```
2. Sisipkan CRLF + header baru, baca header **respons**, bukan body:
```bash
curl -s -m 10 -D- -o /dev/null "http://127.0.0.1:8879/raw.php?h=ok%0d%0aSet-Cookie:crlf%3D1" | grep -iE '^set-cookie|x-asal'
```
3. Bila hanya `%0a` diterima (Apache kadang menormalkan), ulangi dengan `%0a` saja:
```bash
curl -s -m 10 -D- -o /dev/null "http://127.0.0.1:8879/raw.php?h=ok%0aSet-Cookie:crlf%3D2" | grep -ci '^set-cookie'
```
4. Uji dampak nyata, bukan hanya header muncul: suntik cookie yang menimpa sesi dan cek di klien:
```bash
/usr/bin/python3 -c "import urllib.request as u;r=u.urlopen('http://127.0.0.1:8879/raw.php?h=x%0d%0aSet-Cookie:sid%3Dpalsu%3B%20Path%3D%2F');print(dict(r.headers).get('Set-Cookie'))"
```
5. Uji varian header: `Location` (redirect ganda) dan header kustom (`X-…`), catat mana yang lolos.
6. Simpan bukti: pasangan input → header yang muncul → status.

## Kriteria bukti

- Header baru (`Set-Cookie`/`Location` kedua/`X-…`) muncul di respons untuk input yang disisipi CRLF.
- Kontrol negatif: input tanpa CRLF menghasilkan jumlah header berbeda (biasanya 0 header tambahan).
- Nilai cookie/header dapat dikendalikan penuh (bukan hanya tercermin sebagian).
- Status respons tetap terkirim normal (200/302) — bila 500, bukan injeksi.
- Ini response splitting, bukan HTTP request smuggling: jangan campur keduanya dalam satu laporan.

## Jebakan

- PHP 8.2 **membuang** `Location` yang memuat CRLF bila dikirim sebagai satu panggilan `header()` → respons 200 tanpa Location; pola rentan justru `header($line, false)` per baris.
- `curl -s` tanpa `-D-` menyembunyikan header; body tidak membuktikan apa pun.
- `%0d%0a` sering dinormalisasi proxy; uji juga `%0a` dan `%0d%0a%20` (spasi setelah CRLF bisa jadi penanda).
- Nilai header wajib di-encode: `:` dan `;` mentah memotong header.
- Set-Cookie ganda tanpa `Path` tidak menimpa cookie lama — selalu sertakan `Path=/`.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Bukti diambil dari respons yang diterima skrip sendiri (`curl -D-`), bukan dari cache/CDN bersama.
- Tidak memakai injeksi untuk menyetel cookie sesi orang lain atau cache poisoning produksi; dampak dibuktikan di salinan lab.
- Setelah uji, kembalikan berkas lab ke keadaan awal dan hapus cookie uji.

## Verifikasi

- Ulangi langkah 2 dua kali; header yang sama harus muncul dua kali.
- Uji kasus salah: `?h=ok` → 0 `Set-Cookie` (kontrol negatif wajib).
- Cocokkan hitungan header baseline vs injeksi; selisih harus ≥1.
- Simpan 3 baris bukti (input, header muncul, status) di laporan.

## Rujukan

- `references/lab-crlflab.md` — lab lengkap + pembersihan.
- `references/payload-crlf.md` — payload dan tempat injeksi yang umum.
- `references/dorks.md` — pencarian parameter header (≤25 baris).
- `provenance.md` — sumber advisory GHSA-5vg9-5847-vvmq (osv.dev) dan perubahan.

## Sumber diperiksa

- `https://wstg.owasp.org/latest/11-Injection/19-HTTP_Response_Splitting` — definisi, dampak (cache poisoning, XSS, session fixation), dan cara uji input di header respons (dibuka 2026-12-21).
- `https://cwe.mitre.org/data/definitions/113.html` — CWE-113: netralisasi CRLF yang buruk pada header HTTP (dibuka 2026-12-21).
