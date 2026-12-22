---
name: flight-fare-research
description: 'Use when mencari tiket pesawat PP termurah + jadwalnya.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: research
---

# Riset tiket pesawat PP — jadwal + harga termurah

## When to Use

- "cari maskapai & jadwal PP dari <kota> ke <negara/kota> untuk 1 bulan ke depan, yang termurah".
- Operator minta per negara/kota: 1 jadwal berangkat + pulang, nama maskapai, jam, transit, dan harga — plus alternatifnya.
- Bukan untuk: memantau harga berkelanjutan (pakai `product-price-monitor` + cronjob), atau memesan tiket langsung.

## Aturan keluaran (mengikat)

- **Harga yang dilaporkan harus hasil render nyata hari itu** — sebut tanggal penarikan dan sumbernya. Jangan mengarang
  angka atau menyalin harga lama tanpa menyebut kapan diambil.
- **Pisahkan harga sekali-jalan dari pulang-pergi.** Pencarian arah balik (untuk mengambil jadwal pulang) menghasilkan
  harga sekali-jalan — pakai JAM-nya saja, jangan harga itu sebagai PP.
- Selalu sajikan **dua pilihan per tujuan** bila ada: **termurah mutlak** dan **pilihan wajar** (transit terpendek).
  "Termurah" di rute jarak jauh sering berarti transit 17–23 jam; operator berhak memilih.
- Sebut yang **belum termasuk**: bagasi tercatat LCC, kursi, asuransi. Jangan mengarang angka bagasi — tulis "cek saat memesan".
- Tutup dengan **link pencarian ulang per rute** + peringatan harga bergerak.
- Bentuk jawaban: Bahasa Indonesia, **blok kode per negara** (bukan tabel markdown), lalu peringkat harga, lalu catatan.
  Simpan ringkasan ke berkas (`/root/tiket/<topik>.md`) dan sebut jalurnya.

## Prosedur

1. **Hitung rentang tanggal dari HARI INI** (bukan dari tanggal di ingatan): tanggal lampau menghasilkan halaman kosong.
   Rentang diminta = hari ini s/d +30 hari.
2. **Tentukan bandaranya.** Default ibukota (CGK). Kalau operator tinggal di daerah (mis. Sumatera Selatan), uji juga
   bandara terdekatnya (PLM) — bandara daerah kadang lebih murah daripada terbang ke ibukota dulu.
3. **Buka Google Flights lewat browser tool** dengan pola URL:
   `https://www.google.com/travel/flights?q=Flights%20to%20<DEST>%20from%20<ORIG>%20on%20<YYYY-MM-DD>%20through%20<YYYY-MM-DD>&curr=IDR&hl=id`
   Hasilnya default pulang-pergi; angka di header (`mulai Rp X`) = kandidat termurah.
4. **Ekstrak** dari `document.body.innerText` (normalisasi NBSP dulu) lalu parse dengan `scripts/parse_flights.py`
   atau regex yang sama: baris `–` tunggal adalah pemisah jam, jam berangkat di baris sebelumnya dan jam tiba di baris
   berikutnya; maskapai/durasi/transit/harga ada di 10–16 baris setelah jam tiba. **Urutkan sendiri secara numerik** —
   daftar bawaan diurut "Terbaik", bukan harga.
5. **Probe 2–4 pasangan tanggal per rute** (mis. −9..−2 hari, lalu jendela minggu berikutnya) untuk menemukan yang
   termurah; harga bergerak harian. Hasil 0 → render gagal, ulangi sekali; kalau tetap 0 → cek apakah bandara itu
   memang tidak dilayani dari asal (uji bandara utama kota itu, mis. BKK menggantikan DMK).
6. **Jadwal pulang**: cari arah dibalik pada tanggal pulang (DEST→ORIG). Ambil 2–3 termurah untuk menunjukkan jam
   kepulangan yang tersedia.
7. **Simpan & laporkan ringkas**: per negara → maskapai, jam berangkat→tiba (+1 bila lewat tengah malam), durasi,
   transit + lama transit, tanggal, harga PP, jadwal pulang, cadangan, link.

## Perintah nyata

```bash
# 1) tanggal selalu dari hari ini
python3 -c "import datetime as d; t=d.date.today(); print(t.isoformat(), (t+d.timedelta(days=30)).isoformat())"

# 2) URL yang dibuka di browser (ganti ORIG/DEST dan tanggal)
# https://www.google.com/travel/flights?q=Flights%20to%20CGK%20from%20PLM%20on%202026-12-21%20through%202027-01-20&curr=IDR&hl=id

# 3) parse dump innerText (normalisasi NBSP dulu)
sed 's/\xc2\xa0/ /g' dump.txt > dump_clean.txt
python3 scripts/parse_flights.py dump_clean.txt --n 8
```

## Jebakan (dengan sebabnya)

- **Satu panggilan browser untuk 4–6 halaman rute, bukan satu panggilan per rute.** Tiap render butuh ±10 detik
  untuk stabil (`wait_for_load()` + jeda), jadi memanggil satu rute per tool call menghabiskan anggaran waktu dan
  memicu timeout. Loop rute + tanggal DI DALAM satu `browser_exec`, cetak satu baris JSON ringkas per rute, baru
  parse di luar.
- **NBSP.** Harga di DOM memakai `\u00a0`; tanpa normalisasi ke spasi biasa, regex `^Rp\s*[\d.]+$` gagal dan daftar
  tampak kosong padahal harga ada di halaman.
- **Jam dan maskapai ada di BARIS TERPISAH dari harga.** Parser yang berharap satu baris berisi "jam maskapai harga"
  akan mengembalikan daftar kosong; pemisah yang benar adalah baris berisi hanya `–`.
- **Maskapai sering kosong pada hasil transit** (nama dirakit/codeshare, mis. "EtihadDioperasikan oleh Hifly for Etihad
  Airways"). Ambil blok mentah ±16 baris sebelum baris harga untuk identifikasi, jangan biarkan kolom maskapai kosong
  di laporan.
- **Harga dinamis.** String harga yang diambil beberapa menit lalu sering tidak ketemu saat render ulang; jangan
  simpulkan "harga hilang" — ambil ulang daftar lalu urutkan ulang. Laporan dari blok teks mentah lebih tahan daripada
  pencocokan string harga.
- **"Terbaik" bukan "Termurah".** Kolom kanan Google Flights diurut kenyamanan; harga termurah biasanya di posisi lain
  atau di halaman "Termurah". Selalu sort numerik.
- **Bandara tidak dilayani ≠ tidak ada tiket.** DMK (Don Mueang) tidak dilayani dari Jeddah; sebelum melaporkan nol,
  uji BKK dan sebutkan bandaranya di laporan.
- **Puncak musim menggandakan harga.** Desember (umrah + libur akhir tahun) 1,5–2× lebih mahal; sebut penyebabnya dan
  tawarkan menggeser tanggal ke jendela yang lebih murah.
- **Nonstop 2–3× harga transit.** Jangan disembunyikan: tulis terpisah sebagai opsi "cepat tapi mahal" dengan angkanya,
  supaya operator bisa menilai waktu vs uang.

## Verifikasi

- [ ] Tanggal berangkat & pulang di masa depan dan di dalam rentang yang diminta.
- [ ] Tiap tujuan punya: maskapai, jam berangkat & pulang, durasi, transit, harga PP, tanggal.
- [ ] Harga dari render hari itu; tanggal penarikan disebutkan.
- [ ] Ada link cek-ulang per rute + catatan biaya tambahan (bagasi/kelas).
- [ ] Rute yang hasilnya nol dijelaskan sebabnya, bukan didiamkan.

## Detail

- `scripts/parse_flights.py` — parse dump `innerText` Google Flights → daftar penerbangan terurut harga
  (`python3 parse_flights.py dump.txt --n 8`).

## Sumber

- https://www.google.com/travel/flights — halaman yang di-render untuk harga dan jadwal.
- https://www.iata.org/en/publications/directories/code-search/ — kode bandara IATA untuk ORIG/DEST.
- https://www.kayak.com/flights — pembanding harga pihak ketiga saat meragukan render.
