---
name: newsroom-desk
description: "Use when drafting a dated, verified news item."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [research, journalism, verification, news, indonesian, claim-check]
triggers: ["buat berita edisi hari ini", "cari berita hari ini", "tulis judul dan lede berita", "koreksi berita yang salah", "cek angka berita"]
dependencies: [python3]
metadata:
  hermes:
    category: research
---

# Newsroom Desk

Meja redaksi satu orang: panen feed, buktikan angkanya, tulis judul yang
menyebut peristiwa, buka dengan aritmetika hari itu, dan koreksi terbuka.
Skill ini soal **isi dan bukti**; menggambar halaman ada di `news-image-dna`.

## When to use

- "Cari berita hari ini" / "buat berita edisi <tanggal>".
- Memutuskan apakah satu klaim boleh jadi fakta, perlu atribusi, atau tidak
  dimuat.
- Menyusun judul + lede untuk entri berita (lomba make.fun news-image atau
  halaman sendiri).
- Ada salah tulis terbit dan harus dikoreksi.

**Bukan untuk:** verifikasi klaim tunggal sampai sumber primer (→
`veritas-research`); riset multi-sumber panjang (→ `deepsearch-uncensored`,
`research-hub`); feed watching jangka panjang (→ `blogwatcher`); menggambar
kartu/halaman (→ `news-image-dna`); sitasi gaya akademik (→
`grounded-citations`).

## Langkah kerja

1. **Panen kandidat** dari feed hidup: `feed_harvest.py --daftar feeds.txt --jam
   24 --cari "…" --out kandidat.jsonl`; uji feed dulu dengan `--uji`.
2. **Pilih peristiwa, bukan tema.** Buang item tanpa tanggal/jam atau tanpa
   angka yang bisa dicek.
3. **Kumpulkan bukti** — minimal satu sumber untuk tiap angka; dua sumber
   independen untuk angka yang menentukan kesimpulan. Simpan teks sumber.
4. **Jalankan gerbang angka**: `claim_check.py --draf draf.md --bukti
   kandidat.jsonl bukti/*.md --ketat` → exit 0 sebelum terbit.
5. **Tulis** dengan aturan bagian 3–6 di bawah; judul ≤ 34 karakter.
6. **Periksa ulang** dengan checklist bagian 9; catat feed yang gagal.

## 3. Disiplin tanggal & jam

- Setiap item **wajib** bertanggal sampai jam (UTC) **dan** WIB (`UTC+7`).
  Judul tanpa tanggal itu topik, bukan berita.
- Tulis "per 30 Nov 2026, 23.32 WIB" — bukan "hari ini" (pembaca membacanya besok).
- Jendela: sebut jam buka-tutup edisi ("peristiwa 00.00–24.00 UTC 30 Nov").
- Kalau sumber hanya memberi tanggal tanpa jam, tulis "30 Nov" dan jangan
  mengarang jam.

## 4. Judul: sebut peristiwa, bukan tema

| Salah (tema) | Benar (peristiwa) |
|---|---|
| "Ketegangan di Timur Tengah" | "Gencatan senjata Gaza runtuh setelah 11 hari" |
| "Ekonomi Indonesia" | "Inflasi November 2,86%, tertinggi sejak Maret" |
| "Cuaca ekstrem" | "Banjir Semarang: 1.240 mengungsi, jalan utama putus 6 jam" |

Aturan panjang: **3–6 kata, ≤ 34 karakter** untuk kartu berita (terukur di entri
kita: judul lebih panjang mulai terpotong di kartu 243 px). Judul juara make.fun
median 39 karakter — batas atas praktis.

## 5. Lede: aritmetika hari itu

Lede = satu kalimat yang memuat angka terpenting hari itu dan sebabnya:

> "Hujan 6 jam memutus jalan utama dan menggeser 1.240 orang; 12 dari 34
> kecamatan masih tergenang."

Bukan: "Hujan deras melanda kota dan warga kesulitan." (tidak ada angka, tidak
ada akibat).

## 6. Koreksi terbuka

Kalau angka salah dan sudah terbit:

1. Perbaiki di teks, **jangan** hapus jejaknya.
2. Tambahkan kotak `CORRECTIONS` yang menyebut apa yang salah, angka lama,
   angka benar, dan sumber koreksi.
3. Kalau koreksi mengubah kesimpulan, ubah judul juga.

Reuters menuntut koreksi "promptly, clearly and comprehensively"; AFP
menunjukkan bukti (tautan, arsip, tangkapan layar) agar pembaca bisa mengulang
langkahnya. Bukti lokal: edisi berita kami naik dari 97,7084 (rank 650) ke
98,0407 (rank 225) setelah menambah bar indeks region **dan** kotak koreksi.

## 7. Atribusi dan sumber

- Sumber anonim hanya bila perlu dan informasinya kepentingan publik; Reuters
  menyebut sumber tunggal anonim sebagai pengecualian dengan otorisasi khusus,
  AFP umumnya tidak memakainya.
- Jangan sebut "sumber-sumber" bila hanya satu (Reuters: jangan mengutip plural
  untuk satu sumber).
- Beri konteks siapa sumbernya, tanggal, dan apa yang **tidak** diketahui.
- Agregator/thread bukan fakta; atribusikan ("menurut …").

## 8. Prosedur harian singkat

```bash
S=~/.hermes/skills/research/newsroom-desk/scripts
python3 $S/feed_harvest.py --daftar feeds.txt --uji
python3 $S/feed_harvest.py --daftar feeds.txt --jam 24 --cari "banjir|gempa" --out kandidat.jsonl
python3 $S/claim_check.py --draf draf.md --bukti kandidat.jsonl bukti/*.md --ketat
```

`claim_check.py` (diuji 2026-12-21) menandai angka `[SATU SUMBER]` /
`[TANPA SUMBER]` dan exit 1 bila ada angka tanpa sumber dengan `--ketat`.

## 9. Gerbang keras

- [ ] Semua angka di draf berstatus ≥ SATU SUMBER (`claim_check.py --ketat` exit 0).
- [ ] Setiap item bertanggal sampai jam, UTC + WIB.
- [ ] Judul ≤ 34 karakter, menyebut peristiwa + angka bila ada.
- [ ] Lede memuat minimal satu angka dan satu akibat.
- [ ] Tidak ada klaim dari agregator yang ditulis sebagai fakta.
- [ ] Kalau ada koreksi: kotak CORRECTIONS ada, judul ikut diperiksa.
- [ ] Feed yang gagal dicatat (mis. `feeds.reuters.com` mati) — bukan disembunyikan.

## Edge case

- **Angka berubah setelah terbit** → koreksi terbuka, jangan edit diam-diam.
- **Sumber hanya memberi persentase tanpa basis** → sebut basis/populasi atau
  jangan muat.
- **Dua sumber berbeda angka** → muat keduanya dengan atribusi; jangan rata-rata.
- **Berita malam WIB, tanggal UTC masih kemarin** → tulis kedua zona; jangan
  memilih yang lebih nyaman.
- **Feed mati** → catat di referensi/jurnal edisi; cari jalur resmi lain.
- **Klaim viral tanpa sumber awal** → lacak ke postingan asal; kalau tidak ada,
  tandai tidak terverifikasi dan jangan jadi judul.

## Guardrail

- Angka tanpa bukti tidak boleh dimuat sebagai fakta.
- Jangan mengarang jam, kutipan, atau nama; lebih baik item dipangkas.
- Jangan menyamarkan opini/agregator sebagai laporan.
- Koreksi tidak boleh menghapus kesalahan lama dari catatan.

## Kriteria selesai

- [ ] `claim_check.py --ketat` exit 0; keluaran disimpan.
- [ ] Judul ≤ 34 karakter; lede berangka + akibat; tanggal UTC + WIB.
- [ ] Checklist bagian 9 lulus; koreksi (bila ada) lengkap.

## Sumber

- AP News Values & Principles — Telling the Story:
  https://www.ap.org/about/news-values-and-principles/telling-the-story
- Reuters Journalistic Standards — accuracy, corrections, sourcing:
  https://reutersagency.com/about/standards-values/
- AFP Fact Check — How we work (two independent sources, no anonymous sources
  as a rule, evidence shown): https://factcheck.afp.com/how-we-work
- Local: `scripts/claim_check.py` run 2026-12-21 (`--ketat` exit 1 on unsourced
  figure, exit 0 with source line).

## Referensi

- `references/1-tangga-sumber.md`
- `references/2-aturan-dua-sumber-untuk-angka.md`
- `references/7-tata-letak-yang-membedakan-naik-dan-turun-.md`
- `references/8-prosedur.md`
- `references/10-jebakan-gejala-sebab-perbaikan.md`
- `references/source-ladder.md`
- `references/layout-and-score.md`
