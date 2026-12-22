# 0. Gerbang sebelum menembak (10 menit, hemat berjam)

## 0. Gerbang sebelum menembak (10 menit, hemat berjam)
1. **Metadata program dulu** dari API, bukan halaman render:
   `curl -s https://hackenproof.com/programs-api/programs/<slug>` → `min_reputation_points`, `submission_cost`, `max_bounty`, `kyc_required`, `poc_required`, `start_date`, dan `focus_area`.
2. **Baca `focus_area` sampai habis** — di situ tertulis severity yang dibayar (banyak program hanya bayar Critical), cap sub-target, dan paragraf OOS eksplisit. Salin OOS ke ledger sebagai daftar "jangan dilaporkan".
3. **Pastikan host hidup**: `socket.getaddrinfo`/`cepat.py`. Host yang tidak resolve bukan temuan; jangan habiskan putaran di situ.
4. **Baseline soft-404 wajib per-prefix**: ambil path acak (`/zz-<rand>.txt`). SPA membalas 200 dengan ukuran identik untuk **semua** path → `200` bukan bukti.
5. **Tentukan apakah kelas yang dibayar butuh akun.** Kalau ya, tulis blocker + langkahnya di ledger dan lanjut ke kelas yang bisa diuji tanpa auth, jangan mengarang cakupan.
6. **Putuskan gerbangnya SEBELUM putaran pertama habis.** Bandingkan `min_reputation_points` dengan poin operator sekarang, dan `submission_cost` dengan saldo. Gate terpenuhi + biaya nol → layak dikejar sampai laporan. Gate **belum** terpenuhi → tulis satu baris di `scope.md` ("gate X poin, poin sekarang Y — belum bisa kirim") dan tetap simpan tiap temuan sebagai **form siap-tempel** supaya tinggal kirim saat poin naik; jangan berhenti mengaudit, tapi jangan juga menghabiskan beberapa putaran tanpa tahu laporannya akan tertahan. Biaya submit juga gerbang: temuan berplafon Low di program berbiaya = kerugian ganda (bayar + kemungkinan Informative).

