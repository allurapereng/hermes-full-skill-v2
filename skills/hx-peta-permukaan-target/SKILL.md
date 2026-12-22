---
name: hx-peta-permukaan-target
description: 'Use when memetakan target dari subdomain sampai parameter.'
version: 2.1.0
author: kurasi-hermes
license: MIT
category: security
tags: ["recon", "subdomain", "certspotter", "openapi", "permukaan-target"]
triggers: ["petakan subdomain target", "cari endpoint tersembunyi", "enumerasi parameter", "cek .well-known openapi"]
dependencies: ["curl", "jq", "sha256sum", "dig"]
metadata:
  hermes:
    category: security
    tags: [recon, subdomain, certspotter, openapi, permukaan-target]
    related_skills: [hx-subdomain-takeover, hx-ffuf-kalibrasi, hx-poc-idor-bola]
---

# Peta permukaan target: subdomain → endpoint → parameter → storage

Satu alur berurutan untuk menjawab “apa saja yang terbuka di target ini” **sebelum** menembak exploit.
Empat tahap, tiap tahap punya kontrol negatif. Tanpa kontrol, 200 dari SPA akan menipu di semua tahap.

Sifat scan: tahap 1 **pasif** (0 request ke target); tahap 2–4 **aktif ringan** — 1 request/detik, maksimal
40 probe per tahap. Hentikan tahap 2 kalau target membalas 429 dua kali berturut.

## When to use

- Target baru, belum tahu permukaannya sama sekali.
- Perlu bukti tertulis “yang ada / yang tidak ada” sebelum lapor.
- Perlu bahan untuk memilih kelas uji (BOLA, upload, parameter, bucket).

Bukan untuk: menembak payload (itu skill `hx-poc-*`), atau brute force kamus besar.

## Prasyarat

- `curl --version`, `jq`, `sha256sum`, `dig`/`getent`.
- Domain di `$D`, hasil disimpan di direktori kerja (bukan /tmp agar tidak hilang).
- Satu berkas kontrol: ambil baseline **sebelum** semua probe.

## Prosedur

1. **Baseline + kontrol negatif** (wajib, sekali):
```bash
mkdir -p peta && cd peta
curl -s -m 15 -o base -w "%{http_code} %{size_download}\n" "https://$D/"; sha256sum base
curl -s -o neg404 -w "%{http_code}\n" "https://$D/tidak-ada-$(date +%s)"; sha256sum neg404
```
2. **Tahap 1 — subdomain pasif** (tanpa menyentuh target):
```bash
curl -s -m 25 "https://api.certspotter.com/v1/issuances?domain=$D&include_subdomains=true&expand=dns_names" \
  | jq -r '.[].dns_names[]?' | sed 's/^\*\.//' | sort -u > sub.txt
curl -s -m 20 "https://api.hackertarget.com/hostsearch/?q=$D" | cut -d, -f1 | sort -u >> sub.txt
sort -u sub.txt | grep "\.$D$" > sub-bersih.txt; wc -l < sub-bersih.txt
```
3. **Tahap 2 — permukaan**: spec, well-known, arsip. Bandingkan dengan `neg404` (sha sama = bukan bocoran):
```bash
for p in openapi.json swagger.json .well-known/openapi.json .well-known/x402.json api-docs graphql; do
  printf "%-28s " "$p"; curl -s -o o -w "%{http_code} %{size_download} " "https://$D/$p"; sha256sum o | cut -c1-12; sleep 1
done
```
4. **Tahap 3 — parameter**: baseline stabil dulu, lalu uji satu per satu; sha **harus** beda untuk dianggap temuan:
```bash
for p in "debug=1" "test=1" "admin=1" "role=admin"; do
  printf "%-12s " "$p"; curl -s -o o -w "%{http_code} %{size_download} " "https://$D/?$p"; sha256sum o | cut -c1-12; sleep 1
done
```
5. **Tahap 4 — storage**: uji nama bucket turunan domain; klasifikasi dari isi XML, bukan status:
```bash
B=${D%%.*}; for n in "$B" "$B-dev" "$B-backup"; do printf "%-18s " "$n"; curl -s -m 15 -o o -w "%{http_code} " "https://$n.s3.amazonaws.com/?list-type=2&max-keys=2"; grep -o 'ListBucketResult\|AccessDenied\|NoSuchBucket' o | head -1 || echo "-"; sleep 1; done
```
5b. **Tahap 4b — repo bocor** (`.git` terbuka). Urutannya menentukan: metadata dulu, objek belakangan:
```bash
for p in .git/HEAD .git/config .git/refs/heads/main .git/logs/HEAD; do printf "%-22s " "$p"; curl -s -m 8 -o o -w "%{http_code} %{size_download}\n" "https://$D/$p"; done
R=$(curl -s -m 8 "https://$D/.git/refs/heads/main"); curl -s -o /dev/null -w "objek: %{http_code}\n" "https://$D/.git/objects/${R:0:2}/${R:2}"
```
Objek `200` = repo bisa di-dump utuh: `pip install git-dumper && git-dumper "https://$D/.git/" ./dump`. Sesudah dump, cari rahasia di **riwayat**, bukan cuma working tree: `git log --all --diff-filter=A --name-only | grep -iE '(^|/)\.env'`.

6. Susun tabel akhir: tahap | temuan | bukti (kode, ukuran, sha12) | makna. Tandai tiap baris dengan dasar buktinya.
7. Serahkan ke tahap berikut: path hidup → `hx-poc-*` sesuai kelas; host NXDOMAIN → `hx-subdomain-takeover`.

## Kriteria bukti

- Tahap 1: daftar nama hasil ≥2 sumber, wildcard dibuang, tiap nama berstatus ADA/NXDOMAIN.
- Tahap 2: tiap path berstatus + `sha12`; path yang sha-nya sama dengan `neg404` ditandai “404 palsu”.
- Tahap 3: minimal satu parameter beda sha dari baseline = temuan; yang sama = diabaikan.
- Tahap 4: klasifikasi `ListBucketResult`/`AccessDenied`/`NoSuchBucket`, bukan hanya kode HTTP.
- Tabel akhir punya kolom bukti; tanpa bukti baris tidak sah.

## Jebakan

- `.git/info/refs` dan `.git/objects/info/packs` 404 = bukan smart HTTP; `git clone` langsung akan gagal (`repository not found`) walau `HEAD` menjawab 200 — jangan simpulkan repo tidak ada, uji objek lewat `refs/heads/<branch>` seperti langkah 5b.
- `.git/objects` hilang tetapi `config`/`HEAD`/`logs` ada: yang didapat hanya metadata (remote, email deploy, host internal, hash + pesan commit); token di `config` sering sudah dimask `***`. Repo privat ber-remote GitHub tidak bisa di-clone tanpa kredensial, tapi nama repo publik yang sama bisa dicoba langsung.
- SPA membalas 200 `text/html` untuk hampir semua path — sha sama dengan kontrol = bukan temuan.
- `crt.sh` sering 502; certspotter menolak TLD karangan (`not_allowed_by_plan`).
- Parameter yang hanya mengubah query di body membuat sha selalu beda — pakai isi penanda bila halaman mencetak URL.
- `AccessDenied` pada bucket = bucket ADA (jangan dilaporkan tidak ada).
- Target bisa 429 bila tahap 2–4 dijalankan terlalu cepat; jeda 1 detik wajib.
- Semua hasil adalah kandidat, bukan bukti kerentanan; jangan mencampur dengan hasil exploit.
- HackerTarget hostsearch membalas CSV `host,ip` (contoh `example.com,172.66.147.243`), bukan JSON — parsing pakai `cut -d, -f1`; `/.well-known/x402` masih usulan (RFC 8615), jadi uji juga `openapi.json`.

## Verifikasi

- Ulangi satu path dan satu parameter; hasil harus sama dengan putaran pertama.
- Uji kontrol: path acak dan parameter acak harus sha-nya = `neg404`/baseline.
- Cocokkan ukuran di tabel dengan `wc -c` berkas `o` yang tersimpan.
- Simpan 3 baris bukti (jumlah subdomain, path hidup pertama, parameter yang beda) di laporan.

## Rujukan

- `references/dorks.md` — sumber pasif + path permukaan (≤25 baris).
- `provenance.md` — asal empat skill yang digabung (URL, sha, lisensi).

## Sumber diperiksa

- `https://api.hackertarget.com/hostsearch/?q=example.com` — respons CSV `host,ip` tanpa header — sumber subdomain pasif (dibuka 2026-12-21).
- `https://github.com/x402-foundation/wg-domain-discovery/issues/11` — diskusi penempatan `/.well-known/x402` di bawah RFC 8615; masih usulan, belum standar final (dibuka 2026-12-21).
