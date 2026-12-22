---
name: hx-ffuf-kalibrasi
description: 'Use when fuzzing: pisah hasil asli dari soft-404 palsu.'
version: 1.1.0
author: kurasi-hermes
license: NO-LICENSE
category: security
tags: [ffuf, fuzzing, soft-404, autocalibration, filter, recon]
triggers: [ffuf semua 200, soft-404, kalibrasi ffuf, buang false positive]
dependencies: [ffuf, curl, python3]
metadata:
  hermes:
    category: security
    tags: [ffuf, fuzzing, soft-404, autocalibration, filter, recon]
    related_skills: [hx-nuclei-pilih-template, hx-dork-mesin-banyak]
---

# Kalibrasi ffuf: buang soft-404, jangan buang temuan

ffuf cepat, tapi daftar hasilnya penuh haluan begitu target menjawab **200 untuk semua path**
(soft-404) atau memvariasikan panjang body tiap request. Skill ini menetapkan urutan kalibrasi yang
terbukti: ukur baseline dulu, pilih filter yang tahan jitter, lalu saring artefak kalibrasi ffuf sendiri.

Scan **aktif** tapi ringan: `-rate 20`, `-t 10` untuk lab, `-t 5 -rate 10` untuk target publik.
Satu scan aktif per waktu; lab lokal pakai docker/python, bukan VPS orang.

## When to use

- Fuzzing direktori/file dan hasilnya "semua 200" atau jumlahnya ratusan tanpa arti.
- Butuh memisahkan halaman nyata (`/admin`, `/backup.zip`) dari halaman error berpola.
- Sebelum menyerahkan daftar endpoint ke tahap PoC: daftar kotor = laporan kotor.

Bukan untuk: subdomain brute (pakai `-H "Host: FUZZ"` tetapi kalibrasi sama), atau ffuf tanpa target lab.

## Prasyarat

- ffuf 2.1.0 terpasang dan versinya dipatok:
```bash
cd /root/.hermes/cache/scratch && curl -sSL -o ffuf.tgz \
  https://github.com/ffuf/ffuf/releases/download/v2.1.0/ffuf_2.1.0_linux_amd64.tar.gz \
  && tar xzf ffuf.tgz ffuf && ./ffuf -V    # ffuf version: 2.1.0
```
- Dua lab: hard-404 berukuran acak (port 8891) dan soft-404 semua-200 (port 8893). Skrip ada di
  `references/lab-soft404.md`; jalankan dengan `python3 srv.py` di latar.
- Wordlist kecil 10 baris, satu di antaranya **pasti ada** dan satu **pasti tidak ada** (kontrol).

## Prosedur

1. Ukur baseline tanpa filter; catat jumlah baris dan sebaran ukuran:
```bash
F=/root/.hermes/cache/scratch/ffuf
$F -w words.txt -u http://127.0.0.1:8891/FUZZ -mc all -t 10 -of json -o r1.json
python3 -c "import json;d=json.load(open('r1.json'));print(len(d['results']));[print(r['status'],r['length'],r['input']['FUZZ']) for r in d['results']]"
```
2. Tentukan jenis haluan: kalau mayoritas `404` dengan ukuran berubah → hard-404 berjitter; kalau
   mayoritas `200` dengan body berbeda-beda → soft-404. Cek manual dua path acak:
```bash
for p in zz1 zz2 zz3; do curl -s -o - -w " $p %{http_code} %{size_download}\n" "http://127.0.0.1:8891/$p"; done
```
3. Jalankan dengan `-ac` hanya bila haluan hard-404 **dan** ukurannya stabil (probe kalibrasi memakai strategi di `$XDG_CONFIG_HOME/ffuf/autocalibration/`, mis. `basic.json`/`advanced.json`):
```bash
$F -w words.txt -u http://127.0.0.1:8891/FUZZ -ac -t 5 -rate 20 -of json -o r2.json
```
4. Buang artefak kalibrasi: entri yang `input.FUZZ` berakhiran sufiks acak (mis.
   `.htaccesszBbgWpyO`) adalah request kalibrasi ffuf, bukan temuan:
```bash
python3 - <<'EOF'
import json
d = json.load(open('r2.json'))
for r in d['results']:
    k = r['input']['FUZZ']
    tag = 'ARTEFAK' if k[-8:].isalnum() and any(c.isupper() for c in k[-8:]) else 'TEMUAN'
    print(tag, r['status'], r['length'], k)
EOF
```
5. Untuk soft-404, `-fc 404` tidak menolong (statusnya 200). Cari **penanda stabil** di body error
   (judul, kata "not found"), lalu filter dengan regex berjangkar:
```bash
curl -s http://127.0.0.1:8893/zz9 | head -c 120; echo
$F -w words.txt -u http://127.0.0.1:8893/FUZZ -fr '^soft ' -t 5 -rate 20 -of json -o r4.json
```
6. Bila penanda tidak ada, pakai ukuran hasil sampling (3 path acak) sebagai `-fs` — tapi ukur ulang
   setelah 25 request; jitter > 20 byte membuat `-fs` rapuh.
7. Verifikasi tiap temuan dengan `curl` manual sebelum masuk laporan:
```bash
curl -s -o /dev/null -w "%{http_code} %{size_download}\n" http://127.0.0.1:8891/admin
```
8. Simpan `r1.json`/`r2.json`/`r4.json` sebagai bukti; rekap: jumlah mentah, jumlah setelah kalibrasi,
   jumlah yang lolos verifikasi manual.

## Kriteria bukti

- Ada perbandingan angka: tanpa filter vs setelah kalibrasi vs setelah verifikasi manual.
- Setiap temuan yang dilaporkan dibuka ulang dengan `curl` dan statusnya bukan haluan error.
- Artefak kalibrasi dibuang; tidak ada nama acak di daftar akhir.
- Kontrol negatif: hitungan temuan tetap 0 untuk path yang memang tidak ada setelah verifikasi.

## Jebakan

- `-ac` pada soft-404 berjitter bisa memfilter **semua** hasil (0 temuan, termasuk yang nyata).
- `-fc 404` sia-sia saat target menjawab 200 untuk semua path.
- `-fs` tunggal gagal bila panjang body berubah tiap request; pakai daftar atau regex.
- ffuf mencetak request kalibrasinya sebagai hasil; anggap temuan bila tidak disaring.
- `-mc all` wajib dicoba sekali; default ffuf menyembunyikan status di luar 200-299/301/302/403.
- Target di balik WAF: `-rate 20` ke atas memicu 429 dan ukuran body berubah karena halaman blokir.

## Verifikasi

- Ulangi langkah 3 dua kali; jumlah temuan harus sama (stabil), bukan berubah-ubah.
- Kontrol negatif: jalankan `-fr '^soft '` pada lab hard-404 (8891) — hasil harus tetap 10 baris
  karena tidak ada body berawalan `soft` (regex tidak cocok = tidak memfilter).
- Kontrol positif: `-fr '^soft '` pada lab soft-404 (8893) harus menyisakan hanya `admin` dan
  `backup.zip` (2 baris dari 10).
- Cocokkan jumlah baris JSON dengan jumlah baris stdout `-s`; beda = ada entri terpotong.

## Rujukan

- `references/lab-soft404.md` — dua server lab + port + cara mematikan.
- `references/dorks.md` — pola path dan perintah siap pakai (≤25 baris).
- `verification.md` — keluaran asli 3 baris + kontrol.
- `provenance.md` — URL verbatim, sha256, lisensi, perubahan.

## Sumber diperiksa

- `https://github.com/ffuf/ffuf/wiki/Autocalibration` — `-ac` mengirim probe path acak sebelum run; atribut dicek berurutan: response size → word count → line count; kalibrasi hanya berlaku untuk respons yang lolos matcher (dibuka 2026-12-21).
- `https://raw.githubusercontent.com/ffuf/ffuf/v2.1.0/pkg/ffuf/autocalibration.go` — implementasi autocalibration v2.1.0 (sumber perilaku `-ac` dan berkas strategi) (dibuka 2026-12-21).
