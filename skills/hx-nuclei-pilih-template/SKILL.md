---
name: hx-nuclei-pilih-template
description: 'Use when memilih template nuclei yang tepat sasaran.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: security
tags: [nuclei, template, scan, exposure, dork]
triggers: [pilih template nuclei, verifikasi exposure, daftar template per tag]
dependencies: [nuclei, curl, git, jq]
metadata:
  hermes:
    category: security
    tags: [nuclei, template, scan, exposure, dork]
    related_skills: [hx-dork-mesin-banyak, hx-ffuf-kalibrasi]
---

# Pilih & jalankan template nuclei tanpa menembak buta

nuclei berguna hanya bila template dipilih berdasarkan teknologi target, bukan seluruh ribuan template bawaan.
Alurnya: sidik teknologi → pilih tag/direktori → validasi → jalankan dengan rate terbatas → saring hasil.

Sifat scan: **aktif**, satu URL per batch. Rate limit: `-rl 20` (request/detik), `-c 10`.

## When to use

- Sudah tahu teknologi target (Laravel, WordPress, Jenkins, dsb) dan ingin cek exposure khasnya.
- Perlu verifikasi ulang temuan exposure (`/.env`, `/actuator`, `/.git/config`).
- Perlu daftar template per tag sebelum menembak.

Bukan untuk: enumerasi subdomain (recon) atau eksploitasi manual berantai.

## Prasyarat

- `nuclei -version` (pasang: unduh rilis `nuclei_<ver>_linux_amd64.zip` dari projectdiscovery/nuclei, `unzip`, taruh di `/usr/local/bin`).
- Template lokal: `git clone --depth 1 https://github.com/projectdiscovery/nuclei-templates ~/.hermes/labs/nuclei`.
- Satu URL target yang jelas (lab atau publik).

## Prosedur

1. Pastikan versi dan bahwa template bisa dibaca:
```bash
nuclei -version | head -1; ls ~/.hermes/labs/nuclei/http | head -3
```
2. Template bawaan (`-t` default) sudah jalan tanpa `-t`, tetapi template `code`, `headless`, dan `fuzz` tidak ikut
   kecuali diberi `-code` / `-headless` / `-fuzz` — hasil kosong bisa karena flag ini, bukan karena aman. Hitung template per tag sebelum memilih (jangan asal tembak semua):
```bash
cd ~/.hermes/labs/nuclei && nuclei -tl -tags exposure | wc -l && nuclei -tl -tags cve | wc -l
```
3. Validasi template yang akan dipakai (menangkap template rusak lebih awal):
```bash
nuclei -validate -t http/exposures/configs/laravel-env.yaml 2>&1 | tail -1
```
4. Jalankan satu template pada satu URL dengan rate terbatas:
```bash
nuclei -t http/exposures/configs/laravel-env.yaml -u "$URL" -rl 20 -c 10 -silent
```
5. Bila hasil kosong padahal teknologi dicurigai, cek manual dulu berkasnya, lalu pilih template lebih umum
   (`http/exposures/configs/`), bukan mengulang template yang sama.
6. Saring hasil ke tingkat yang berguna (`-severity high,critical`) dan simpan JSON:
```bash
nuclei -t http/exposures/configs/ -u "$URL" -rl 20 -severity high,critical -json -o /tmp/nuclei-$(date +%s).json
```

## Kriteria bukti

- Template lolos `-validate` dengan `All templates validated successfully`.
- Ada baris hasil berbentuk `[template] [http] [severity] URL [variabel=…]` untuk temuan nyata.
- Untuk `.env`: baris memuat `paths="/.env"` dan severity `high`.
- Tanpa hasil = kosong jujur, bukan kegagalan otomatis (cek manual sebelum menyimpulkan).

## Jebakan

- `-silent` menyembunyikan ringkasan; jangan pakai saat butuh statistik (berapa request, berapa error).
- Menjalankan seluruh tag `cve` (ribuan template) ke satu host bisa berjam — pakai tag/direktori sempit.
- Template yang di-`.nuclei-ignore` tidak pernah ikut default; cek daftar itu sebelum menyimpulkan "tidak ada temuan".
- Template yang butuh interaksi (login, OAST) tidak jalan dengan `-u` saja.
- `-rl` terlalu tinggi memicu WAF; turunkan ke 5 untuk target publik.
- Hasil `info` level sering derau; saring `-severity` sebelum menilai.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Rate dibatasi `-rl 20 -c 10` (turunkan ke 5 untuk target publik); 429/WAF = berhenti, bukan naikkan rate.
- Tidak memakai `-fuzz`, `-code`, `-headless` ke host luar tanpa izin eksplisit: ketiganya menembak payload nyata.
- Hasil `info` disaring sebelum dilaporkan; kosong ditulis "kosong", bukan "aman".

## Verifikasi

- Jalankan template yang sama dua kali pada target yang sama; baris temuan harus sama.
- Uji kasus salah: hapus berkas `.env` dari lab → hasil harus kosong.
- Cocokkan `-validate` sebelum dan sesudah (tetap lulus).
- Simpan 3 baris bukti (versi, hasil temuan, exit code) di laporan.

## Rujukan

- `references/dorks.md` — pemilihan tag/direktori (≤25 baris).
- `provenance.md` — sumber nuclei-templates dan perubahan.

## Sumber diperiksa

- `https://docs.projectdiscovery.io/opensource/nuclei/running` — cara menjalankan nuclei; template code/headless/fuzz butuh flag masing-masing (dibuka 2026-12-21).
- `https://docs.projectdiscovery.io/templates/faq` — `-tags` memilih template per tag; `-t` per direktori/berkas (dibuka 2026-12-21).
