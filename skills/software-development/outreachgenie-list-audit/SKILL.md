---
name: outreachgenie-list-audit
description: 'Use when auditing OutreachGenie lists for stale data.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [outreachgenie, linkedin, list-audit, data-hygiene, audit]
triggers:
  - audit snapshot list OutreachGenie sebelum kampanye
  - mencari duplikat, URL LinkedIn hilang, atau baris konflik di CSV tersimpan
  - memverifikasi cakupan capture sebelum menyimpulkan kualitas list
dependencies:
  - python3 >= 3.10 (stdlib saja)
  - snapshot JSON hasil capture pengguna (references/capture.md)
metadata:
  hermes:
    category: software-development
    tags: [outreachgenie, linkedin, list-audit, data-hygiene]
---

# outreachgenie-list-audit — audit list tersimpan OutreachGenie

OutreachGenie adalah workspace prospecting LinkedIn milik LeanOrchestr; paket
gratis dibatasi 80 outreach action dan 500 prospek baru per minggu, dan batas
LinkedIn tetap berlaku. Skill ini mengaudit **snapshot** list/template yang
sudah tersimpan secara offline: duplikat, URL hilang, baris konflik, dan temuan
lain dari `scripts/audit.py`. Tidak ada panggilan ke LinkedIn.

## When to use

- Sebelum kampanye: memeriksa list hasil import/CSV checker untuk duplikat URL
  profil, URL kosong, dan baris yang saling bertentangan.
- Setelah respons turun: menemukan masalah data atau template di snapshot
  alih-alih langsung menulis ulang copy.
- Memverifikasi bahwa capture mencakup semua membership yang dipilih sebelum
  menyatakan list "bersih".

**Bukan untuk:** scraping LinkedIn langsung atau otomasi akun; audit
deliverability email (ini LinkedIn outreach, bukan email); memperbaiki bug UI
produk. Untuk membership yang belum ter-capture, lengkapi snapshot dulu.

## Langkah kerja

1. Siapkan snapshot sesuai `references/capture.md` dan simpan di path privat.
   Jangan menambahkan data yang tidak pernah tersimpan di akun.
2. Uji pada fixture fiktif dulu; direktori output harus belum ada:

```bash
python3 scripts/audit.py --input assets/fictional-snapshot.json \
  --output-dir /private/path/new-demo-report
```

3. Jalankan pada snapshot nyata dengan direktori output baru:

```bash
python3 scripts/audit.py --input /private/path/snapshot.json \
  --output-dir /private/path/new-audit-report
```

4. Baca ringkasan JSON di stdout: `findings` dan `coverage_complete`. Lalu buka
   `audit-report.md` di direktori output (direktori 0700, berkas 0600).
5. Bila `coverage_complete` false, catat membership yang hilang dan ulangi
   capture; jangan mengklaim audit penuh.
6. Sebelum mengubah skrip, jalankan `python3 scripts/test_audit.py` (26 tes).

## Contoh

Keluaran sukses memuat `report_directory`, `findings`, dan `coverage_complete`.
Fixture `assets/fictional-snapshot.json` memberi jalur aman untuk melihat bentuk
laporan tanpa data pelanggan.

## Edge case

- `--output-dir` yang sudah ada ditolak (`exist_ok=False`); pakai nama baru.
- Input rusak atau JSON invalid → exit 2 dengan pesan `Audit could not run`.
- Snapshot memuat nama/email/profil (PII); jangan taruh di repo publik.
- `coverage_complete: false` membatasi kesimpulan pada membership ter-capture.
- Skrip tidak menghapus data asli; temuan hanya berupa laporan.

## Guardrail

- Jangan automasi LinkedIn atau login; skill ini offline terhadap snapshot.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan hapus baris asli otomatis; biarkan pengguna memutuskan perbaikan.
- Jangan menyebut list "bersih" bila coverage tidak lengkap.

## Kriteria selesai

- `audit.py` exit 0 dan direktori laporan privat berisi JSON + Markdown.
- Jumlah temuan dan status coverage dilaporkan ke pengguna.
- `test_audit.py` lulus bila skrip disentuh.

## Sumber

- https://www.outreachgenie.ai/ai-info — definisi produk dan batas paket gratis
- https://outboundry.com/cold-email-audit-checklist/ — perbaiki masalah hulu dulu
- https://www.valimail.com/blog/email-list-hygiene/ — data list menua ~23%/tahun
