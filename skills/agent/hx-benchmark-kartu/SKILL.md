---
name: hx-benchmark-kartu
description: "Use when scoring rivals into a 9-dimension profile card."
version: 2.0.0
author: hermes
license: MIT
vendor: hers-ditulis-ulang
tags: [benchmark, competitor, scorecard, rubric, positioning]
triggers: ["kartu profil kompetitor", "skor 9 dimensi", "benchmark pesaing", "competitor scorecard", "plot 2x2 harga vs client tension"]
dependencies: ["python3 (hitung rata-rata terbobot)", "akses sumber primer tiap pesaing"]
metadata:
  hermes:
    category: agent
    related_skills: ["hx-competitive-platform-analysis", "hx-competitive-report-structure", "hx-brand-discovery"]
---

# Kartu benchmark kompetitor — 9 dimensi berbobot 1–5

> Ditulis ulang dari `benchmark-methodology` (ECC/oh-my-agent): output berupa kartu profil per pesaing yang bisa dibandingkan, dengan rubrik berjangkar bukti, bukan opini.

## When to use

- Membandingkan 3–6 pesaing (produk/agen/API) dalam satu kategori untuk dipakai memutuskan harga/posisi.
- Sebelum menetapkan harga atau klaim pembeda produk sendiri.
- Menyusun matriks perbandingan untuk laporan bos/klien yang harus tahan banting saat ditanya "dasarnya apa".
- **Bukan untuk:** riset pasar luas / sizing TAM-SAM-SOM (`hx-market-research`, `market-sizing-analysis`), analisis keuangan (`comps-analysis`), atau penentuan pesaing mana yang relevan (`hx-competitive-platform-analysis`).

## Sembilan dimensi (bobot)

| Dimensi | Bobot | Yang dinilai (bukti) |
|---|---|---|
| positioning | 15 | janji posisi, segmen sasaran, pembeda yang diklaim |
| voice | 10 | nada, konsistensi, kejelasan pesan |
| visual craft | 10 | kualitas visual/UI, konsistensi desain |
| offer packaging | 15 | kemasan penawaran, tier, trial, jaminan |
| evidence | 15 | studi kasus, angka, logo, sertifikasi yang bisa diverifikasi |
| enterprise readiness | 10 | SSO, audit log, SLA, kepatuhan, region |
| thought leadership | 5 | publikasi orisinal, riset, komunitas |
| pricing | 10 | transparansi + posisi harga relatif |
| client tension | 10 | kedekatan dengan masalah mendesak klien |

Total 100.

## Rubrik 1–5 (berjangkar)

- 1 tidak ada bukti · 2 ada sebutan tanpa bukti · 3 bukti satu sumber · 4 bukti + konsisten · 5 bukti + terukur.
- Setiap nilai wajib menunjuk bukti (URL, kalimat, angka). Tanpa bukti = tulis `n/b`, skor dibuang dari rata-rata.

## Alur

1. Tetapkan brief posisi klien (segmen, harga, pembeda yang diklaim).
2. Kumpulkan bukti per dimensi dari sumber primer (halaman harga, dokumentasi, changelog, pers, review) — sumber yang sama untuk semua pesaing.
3. Skor tiap pesaing per dimensi; hitung rata-rata terbobot.
4. Susun plot 2×2: sumbu-X harga, sumbu-Y kedekatan/kepuasan layanan (client tension).
5. Kartu profil: nama · posisi · skor per dimensi · bukti terkuat · celah yang bisa diserang.

## Langkah kerja

1. Tulis brief satu paragraf (klien, segmen, harga, pembeda).
2. Buat tabel bukti `pesaing × dimensi` di berkas kerja; isi URL + kutipan + tanggal.
3. Skor 1–5 dengan rubrik; `n/b` bila bukti tidak ada.
4. Hitung rata-rata terbobot dengan perintah di bawah; simpan juga rata-rata per dimensi.
5. Buat plot 2×2 dan kartu profil per pesaing.
6. Cek silang: dua penilai independen, selisih ≤1; bila >1, tinjau buktinya.
7. Lampirkan tanggal pengambilan dan daftar sumber.

## Contoh

```bash
# simpan bukti per dimensi ke JSON lalu hitung terbobot
python3 -c "
w={'positioning':15,'voice':10,'craft':10,'packaging':15,'evidence':15,'enterprise':10,'leadership':5,'pricing':10,'tension':10}
s={'positioning':4,'voice':3,'craft':4,'packaging':3,'evidence':4,'enterprise':2,'leadership':3,'pricing':2,'tension':3}
print(round(sum(w[k]*s[k] for k in w)/sum(w.values()),2))"
```

Kartu contoh:

```text
Pesaing B — posisi: mid-market API gateway
positioning 4 · voice 3 · craft 4 · packaging 3 · evidence 4 · enterprise 2 ·
leadership 3 · pricing 2 · tension 3  →  3.38 / 5
Bukti terkuat: halaman harga transparan (diambil 2026-12-18), 3 studi kasus berangka.
Celah: tanpa SSO/audit log; enterprise readiness 2.
```

## Kontrol bias

- Sumber sama untuk semua pesaing (jangan satu pesaing pakai dokumentasi, lain pakai blog).
- Tandai tanggal pengambilan; harga bisa berubah mingguan.
- Jangan jatuh ke skor sendiri lebih tinggi dari bukti — bukti dulu, skor kemudian.
- Skor `n/b` jangan diisi 3 sebagai "netral"; buang dari rata-rata dan sebut celah bukti.

## Edge case

- Pesaing tidak punya halaman harga publik → pricing `n/b`, catat "kontak sales" sebagai bukti.
- Dua dimensi tarik-menarik (harga murah vs enterprise readiness) → tetap dinilai terpisah, jangan dikompensasi.
- Klaim pemasaran tanpa angka → maksimal skor 2.
- Bukti berubah saat verifikasi → catat tanggal dan pakai versi terbaru, sebut perbedaannya.
- Pesaing <3 atau >6 → keluar dari definisi skill ini; persempit atau pecah per kategori.

## Kriteria selesai

- Tiap skor punya bukti yang bisa dibuka ulang; dua penilai independen selisih ≤1.
- Kartu memuat tanggal dan daftar sumber; rata-rata terbobot + plot 2×2 ada.
- Tidak ada skor tanpa bukti (harus `n/b`).

## Sumber

- https://raw.githubusercontent.com/affaan-m/ecc/main/skills/benchmark-methodology/SKILL.md
- https://umbrex.com/resources/frameworks/competitive-intelligence-frameworks/competitor-benchmarking-scorecard/
- https://www.competitiveintelligencealliance.io/how-to-use-competitor-scorecards/
