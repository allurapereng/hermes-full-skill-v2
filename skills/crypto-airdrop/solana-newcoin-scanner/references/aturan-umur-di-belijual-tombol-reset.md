## Aturan umur di /belijual + tombol reset

- **Gerbang = LABEL, bukan pembuangan** (aturan operator terbaru). Koin tidak lagi dibuang karena umur atau
  audit rendah: SEMUA koin lolos (`total_lolos` bisa belasan ribu) dan yang dipersempit hanya jumlah yang
  DIKIRIM ke browser (mis. 300 teratas setelah diurutkan). Pengganti saringan: field `telat` (umur > 30 mnt)
  dan `audit_rendah` (audit < 7) supaya panel bisa mewarnai, bukan menyembunyikan.
- Di `/analisa` dua penyaring lama harus ikut dimatikan: `UMUR_MAKS_MENIT` (jadikan besar) dan handler
  `/api/data` yang memaksa `mode_naik = (mode != "semua")` — membalik logika itu (`mode == "naik"`) yang
  membuat default benar-benar "semua". Tanpa keduanya hasilnya tetap 0 koin walau `_MODE_NAIK` sudah False.
- **Saringan yang dipindah ke label harus tetap dihitung**: hitung berapa yang dibuang per sebab
  (`disembunyikan_bukan_naik`, `dibuang_audit`) dan kirim angkanya di `ringkas` — operator menilai dari angka.
- Umur diambil dari `umur_pool` Dexscreener (`(now - pairCreatedAt)/60`), fallback `umur_menit` dari `t_rilis`
  scanner. Koin tanpa umur (data kosong) tetap ditampilkan.
- `GET /api/reset` = buang cache + hitung ulang; UI punya tombol “🗑 Reset analisa” (dengan konfirmasi).

