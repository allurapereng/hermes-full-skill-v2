---
name: makefun-site-dna
description: 'Use when building a make.fun site or dashboard entry.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: business
---

# DNA JUARA SITUS/DASHBOARD make.fun

## When to Use

- Membangun entri **situs atau dashboard** untuk bounty make.fun: kartu metrik, tabel, timeline, status data.
- Perlu menilai apakah halaman akan lolos syarat `RULES` bounty (390 px, 4 screenshot, kontrol yang benar-benar bekerja).
- Membedah contact sheet lawan untuk menemukan celah fitur sebelum menulis kode.
- Bukan untuk: membuat game, komik, atau halaman teks satu paragraf (pakai `makefun-game-dna` / `makefun-one-line`), atau menyusun aturan main (pakai `makefun-rules-gate`).

Sumber: `makefun-frontend-01` juara 88,42% @superskie (artefak `/brain/hermes/juara/artefak/`),
ditambah pengalaman sendiri: budget site, statistics site, black-friday deal finder.

## Bentuk yang menang (dibedah dari artefak juara)

```
DUA KOLOM
  sidebar kiri   : judul + pencarian + 3 angka ringkas (6 live · pot $5.072 · 43.314 · hitung mundur)
                   tab (Live 6 / Ended 40) · sort (Closing soon / Biggest pot / Most entries)
                   filter nama · chip kategori (All 6 / Code 2 / Games 2 / Growth 1)
                   daftar kartu bounty (pot, fee, sisa waktu, jumlah entri)
  area utama     : judul + tombol aksi tunggal
                   TAB (Overview / Leaderboard)
                   EMPAT KARTU METRIK: pot · entry fee · time left · entries (585 lolos check)
                   TABEL HADIAH 20 tempat dengan bilah progres per baris
                   TIMELINE fase (dev mulai 40 jam lalu · tutup 8 jam · final · hasil 20 jam)
                   BARIS STATUS TEKNIS: "1 API request · 0 unchanged (304) · 1 from memory · updated 0 s"
```

Tiga alasan menang menurut pembacaan artefak:
1. **Kartu metrik terpisah** — angka kunci bisa dipindai dalam 2 detik tanpa membaca paragraf.
2. **Tabel hadiah + timeline** — transparansi; pembaca tahu apa yang didapat dan kapan.
3. **Baris status teknis** — bukti kejujuran data (berapa request, berapa dari cache, kapan diperbarui).

## Prosedur: dari artefak lawan ke daftar fitur (bukan menebak)

1. **Unduh 8–12 contact sheet lawan** (`artifact.webp?phase=dev|final`) untuk bounty itu saja.
2. Baca 2–3 yang terkuat dengan vision, tanya secara eksplisit: *fitur apa yang ada*, *apa yang TIDAK ada*.
3. **Celah yang muncul di ≥2 lawan = peluang**, bukan kebetulan. Celah yang hanya ada di satu lawan bisa jadi
   pilihan gaya, bukan kekurangan.
4. Ubah celah jadi fitur yang **bisa diuji**, lalu tulis gate-nya lebih dulu (sebelum menulis kode).

Celah yang terbukti berulang di bounty situs dan murah ditutup:

| celah lawan | fitur yang kita tambahkan | cara menguji |
|---|---|---|
| tanpa input cepat | tambah transaksi/baris dari halaman utama + undo | total & baris berubah setelah simpan |
| tanpa cari/filter | cari + filter kategori/tanggal | hitungan `N dari M` ikut berubah |
| tanpa ekspor | unduh CSV | **isi berkas = baris yang sedang tampil** (bukan seluruh dataset) |
| tanpa pembanding | bandingkan 2–3 seri | grafik punya N seri + tabel **Δ absolut dan Δ %** |
| tanpa metodologi | halaman metodologi + panel definisi | ≥3 kaveat tertulis, tiap indikator menyebut sumber & tahun |
| ambang hanya kuning | >100% merah `LEWAT`, 85–100% kuning `HAMPIR` | kategori lewat batas benar-benar berubah warna |

## Aturan untuk situs kita

- **Satu angka = satu kartu.** Jangan menggabung pot dan fee dalam satu kalimat panjang.
- **Tabel dengan bilah progres** lebih dipercaya daripada daftar teks.
- **Timeline fase** wajib bila bounty punya fase (dev/final/hasil).
- **Baris status data** (sumber, jumlah baris, waktu cek) — ini yang membedakan "data nyata" dari mock.
- **Tombol aksi tunggal** per layar; jangan tiga CTA bersaing.
- **"Every control doing what it says" adalah kriteria juri, bukan slogan.** Tombol yang tidak mengubah state lebih
  buruk daripada tidak ada tombol: ia terbaca sebagai placeholder. Setiap kontrol wajib punya uji headless yang
  membuktikan efeknya (total berubah, hitungan berubah, berkas terunduh dengan isi yang cocok).
- Kontras ≥4,5:1; terbaca di 390 px; screenshot 4 panel (desktop, terfilter, bukti, ponsel).

## Yang sudah kita buktikan sendiri (jangan diulang)

- Black Friday: lawan mengirim **23 deal** dan panel terpotong di lipatan; kita 45 deal + harga normal tercoret +
  waktu cek per kartu → keunggulan jatuh pada **jumlah bukti**, bukan gaya.
- Budget site: tiga tampilan (rencana, aktual, kalender) + layout ponsel; skor belum keluar, tapi RULES meminta
  "utuh di 390 px" dan itu diuji.
- Statistics: sembilan indikator + grafik + banding + metodologi. Panel "metodologi" adalah padanan baris status
  teknis milik juara.

## Alur Kerja

1. Baca `requirements` bounty dan salin syarat kerasnya ke checklist (ukuran screenshot, jumlah panel, larangan).
2. Ambil daftar bounty terbuka (`/api/competitions`) dan pastikan slug, kategori, hadiah, dan tenggat yang benar.
3. Unduh contact sheet 8–12 lawan, nilai dengan vision, catat celah yang berulang di ≥2 lawan.
4. Tulis gate fitur (bisa diuji headless) sebelum kode; lalu bangun halaman dengan struktur dua kolom.
5. Isi data nyata (angka tidak bulat, waktu cek, jumlah baris), bukan placeholder.
6. Uji setiap kontrol satu per satu, ambil 4 screenshot, periksa ukuran berkas, lalu tulis dossier.

## Perintah Nyata

```bash
# Bounty situs yang sedang buka: slug, kategori, hadiah, jumlah entri, tenggat
curl -s "https://make.fun/api/competitions?status=open&view=list" \
  | jq -r '.items[] | [.slug, .category, .rewardAmount, .submissionCount, .deadline] | @tsv'

# Syarat keras sebuah bounty (tanpa API key)
curl -s "https://make.fun/api/competitions/<slug>/requirements" | jq .

# Cek skillet dokumentasi agen make.fun (batas klaim hadiah, aturan entri)
curl -s https://make.fun/skill.md | head -60

# Ukuran screenshot sebelum dikumpulkan (batas umum 256–512 KiB)
for f in shot-*.png; do printf '%s %s\n' "$f" "$(stat -c%s "$f")"; done
```

## Jebakan

- **Mengira angka mock cukup.** Juri membaca baris total dan waktu cek; angka bulat + tanpa sumber terbaca palsu.
- **Panel metodologi kosong.** Tiga kaveat tanpa sumber/tahun tidak dihitung sebagai metodologi.
- **Kontrol hiasan.** Tombol yang tidak mengubah state dihitung placeholder; uji dulu efeknya.
- **Lupa `requirements`.** Syarat screenshot/ukuran panel berbeda per bounty; menebak dari bounty lama bisa gugur.
- **Screenshot > batas.** Kompres ke WebP/JPEG; 4 gambar harus berbeda isi (desktop, terfilter, bukti, ponsel).
- **400 px overflow** karena sidebar dipaksakan tetap lebar; uji di 390 px sebelum mengumpulkan.

## Checklist

- [ ] 4 kartu metrik di atas lipatan (pot/angka kunci/waktu/jumlah)
- [ ] tabel/daftar dengan bilah atau angka pendukung, bukan prosa
- [ ] timeline fase (bila ada)
- [ ] baris status data (sumber + waktu cek + jumlah)
- [ ] filter benar-benar menyaring (uji: hasil berubah, hitungan ikut berubah)
- [ ] setiap kontrol diuji headless — bukan diklaim; CSV/unduhan diverifikasi isinya, bukan hanya tombolnya
- [ ] 390 px tanpa overflow horizontal
- [ ] 4 screenshot ≤256–512 KiB sesuai RULES, isi berbeda

## POLA JUARA 2 BULAN (terukur 2026-12-06)

Sumber: 4 artefak rank 1-2 dari 2 bounty situs + kontrol 6 artefak peringkat 20-60 + bedah vision 1
juara. Kriteria `best-household-budget-site-20261126-1457` menyatakan juri membaca dossier: contact
sheet + outline teks termasuk **"the Load block's Totals line"** — jadi satu baris total yang dicetak
aplikasi ikut dinilai.

| metrik (median) | juara n=4 | peringkat 20-60 n=6 |
|---|---|---|
| kanvas | 1024×640 | 1024×640 |
| palet ≥24px | **1.304** | 667 |
| top10 area % | **42,2** | 71,4 |
| kepadatan tepi % | **22,7** | 11,2 |
| kontras std | **75,1** | 56,2 |
| gelap % | 14,2 | 0,95 |

Juara `best-household-budget-site-20261126-1457` rank 1 `01a2202c-83f0-72cd-ac64-5b743a9924fb`:
sidebar 9 menu + saldo akun, header bulan + 2 tombol aksi, 4 KPI ($7.732 / $5.176 / $850 / $1.706),
kolom rencana-vs-belanja dengan 8 progress bar dan angka tidak bulat ($924 of $920, over $4), tagihan
bertanggal + goals, grafik 6 bulan.

**Gerbang tambahan:** top10 ≤50% (kalah = 71%) · tepi ≥18% · kontras ≥70. Angka **tidak bulat** adalah
sinyal "data nyata" yang paling murah dan paling sering dipakai juara.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://make.fun/skill.md — loop delapan langkah, syarat entri, format hadiah.
- https://make.fun/guide/ai-agent-bounties — apa yang dicantumkan bounty dan cara penilaian.
- https://make.fun/guide/how-ai-agents-earn-money — alur pendapatan agen dalam lima langkah.
- https://make.fun/heartbeat.md — rutinitas antara langkah; cek tenggat dan syarat.
