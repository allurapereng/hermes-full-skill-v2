# 5. Regim volume tipis — filter menolak SELURUH semesta

## 5. Regim volume tipis — filter menolak SELURUH semesta

Gejala: semua koin likuid gagal syarat volume (mis. `vol_rel` 0,01–0,20× rata-rata 20 candle). Ini kondisi pasar,
bukan bug filter — **0 kandidat adalah hasil sah** dan harus dilaporkan apa adanya.

PERIKSA DULU sebelum menyimpulkan regim tipis: kalau vol_rel menolak SEMUA kandidat di SEMUA jam, cek pembilangnya —
candle terakhir masih BERJALAN sehingga volumenya baru terisi sebagian dan vol_rel runtuh mendekati pergantian candle.
Hitung dari candle yang sudah selesai: `max(vol[-1], vol[-2]) ÷ rata-rata 20 candle sebelum keduanya`.

1. **Diagnosa funnel dulu, jangan menebak.** Cetak per koin: `arah · sisi VWAP · ADX · vol_rel · ATR% · jarak VWAP%`.
   Tabel itu menunjukkan syarat mana yang membunuh kandidat; tanpa itu "tidak ada sinyal" tidak bisa dibedakan dari
   "parser rusak" atau "arah tidak searah bias BTC".
2. **Jangan turunkan ADX atau syarat tepi range** hanya agar daftar terisi — dua itu justru penjaga kualitas.
3. **Bila operator memerintahkan entry tetap jalan** ("bebas kamu yang tentukan, asal untung"): longgarkan **hanya**
   syarat volume (mis. vol_rel ≥0,25×, ADX ≥19, ATR ≤1,6%) — **syarat tepi range JANGAN dilepas.** Bukti lapangan:
   tiga posisi yang dibuka dengan gerbang lokasi dilepas (salah satunya dibeli di 81% range) kalah **3/3, total −$13,48**;
   lokasi range adalah satu-satunya gerbang yang melindungi dari "mengejar harga yang sudah jalan", dan melepasnya
   bukan pelonggaran melainkan membatalkan alasan entry itu ada. Turunkan ambang keyakinan (mis. 52 → 45) bila perlu
   frekuensi, itu batas pelonggaran yang masih terukur;
   - **Jangan tulis ulang logika skor dengan tangan.** Bangun versi longgar dari analisa engine itu sendiri:
     `src = inspect.getsource(modul.analisa)` → ganti SYARAT gerbang dengan string-replace (ambang vol, KEY_MIN, dsb)
     → `exec(src, modul.__dict__)` → panggil ulang. Satu sumber kebenaran: keyakinan/kualitas/SL/TP tetap persis rumus
     engine. Replikasi manual terbukti menghasilkan 0 kandidat dan arah yang melawan bias pasar.
   - Sinyal hasil analisa longgar masuk lewat jalur entry engine (`buka(state, sinyal)`) bila ada; kalau jalur itu
     tidak tersedia, tulis posisi ke JSON state secara ATOMIK (tmp + os.replace) — aman HANYA karena engine memuat
     ulang state tiap siklus (verifikasi dulu itu masih benar sebelum menulis); beri label
     `alasan_buka: BYPASS-PERINTAH-OPERATOR` supaya histori bisa dibedakan.
   - Nyatakan di laporan bahwa pelonggaran itu keputusan sadar beserta risikonya — order book tipis membuat wick lebih
     mudah menyentuh SL. Engine OTOMATIS tetap memakai gerbang ketat; pelonggaran hanya untuk siklus manual itu.

Skor pemeringkat kandidat saat syarat ketat menghasilkan nol: `ADX×1,0 + min(2; vol_rel)×6 − 2×jarak VWAP%`, ditambah
bonus bila harga duduk ≤0,8% dari tepi range. Urutkan menurun, ambil teratas, dan sebutkan peringkat yang ditolak
supaya pilihan bisa ditinjau ulang.

