# 9. PAPAN HIDUP — TAMPILKAN YANG SEDANG DIKERJAKAN, BUKAN RINGKASAN LAMA

## 9. PAPAN HIDUP — TAMPILKAN YANG SEDANG DIKERJAKAN, BUKAN RINGKASAN LAMA
Kalau operator bertanya "apa yang sedang berjalan / jangan tampilkan laporan basi", **baca keadaan sekarang** lalu sajikan angkanya. Jangan mengulang ringkasan hasil sebelumnya.
Perintah yang dipakai (semua read-only):
- proses + lama naik: `pm2 jlist` → nama · status · `pm_uptime` (selisih detik) · `restart_time`
- putaran mesin sapu: berkas state JSON (`putaran`, daftar target selesai) + 5 baris terakhir log mesin
- anak delegasi yang BENAR-BENAR aktif: umur file log per anak — `$(date +%s) - $(stat -c %Y log)`; di bawah ~300 detik = masih bekerja; sebut target terakhir dari ekor log
- bukti "hasil lama tidak hilang": daftar direktori target + tanda `scope✓ ledger✓ form` per target, dan hitungan entri tag gelombang di `PROGRESS.md`
Sajikan sebagai papan: baris mesin (nama · status · lama naik · angka putaran), baris anak aktif (sunyi berapa detik · target sekarang), lalu blok "hasil tidak hilang" berisi path. Tanpa narasi proses.

**Aturan isi papan (preferensi tetap operator):**
1. **Yang SEDANG berjalan** → bar + persentase + langkah/target berikutnya.
2. **Yang SUDAH selesai** → **hanya hasilnya**; baris prosesnya TIDAK ditampilkan walau mesinnya masih terdaftar di PM2.
3. **Antrean selalu tampil**: sisa jumlah target, beberapa target berikutnya, dan status penambal antrean — supaya operator tahu pekerjaan tidak akan habis.
4. Sumber "sedang berjalan" = `ps` (proses nyata), BUKAN status PM2: daemon loop selalu `online` walau sedang menganggur, dan skrip sekali-jalan bisa tampak `online` padahal sudah selesai.
Implementasi rujukan: `tools/scan_board.py` (papan periodik) + `tools/finding_alert.py` (temuan ≥ Low instan).

