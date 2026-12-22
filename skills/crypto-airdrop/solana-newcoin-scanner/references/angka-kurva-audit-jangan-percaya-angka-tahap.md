## Angka kurva & audit: jangan percaya angka tahap kurva dari RugCheck

- Akun kurva WAJIB disahkan sebelum dibaca: `owner == program pump.fun` dan
  `len(data) >= 48`. Alamat dari feed kadang menunjuk akun lain; kalau dipaksa
  dibaca, hasilnya sampah (pernah 17 miliar SOL, harga 2e-11 SOL/token).
- Panjang akun kurva = 166 byte, jadi jangan pasang batas atas (48–64) — itu
  justru menolak kurva yang SAH.
- Harga dari kurva = `(virtualSolReserves/1e9) / (virtualTokenReserves/1e6)`.
  Kurva pump.fun selalu mulai dari 30 SOL virtual; kalau bacaannya < 10 SOL,
  jangan pakai harganya (sumber luar yang mengisi).
- Koin yang MASIH DI KURVA: `totalMarketLiquidity` dan `price` RugCheck sampah
  (pernah liq $0,000003). Pakai `realSolReserves/85` untuk bonding dan
  `sol_kurva x harga_sol` untuk likuiditas.
- `topHolders` RugCheck termasuk akun kurva -> `top10` bisa >100% (pernah 113%).
  Buang entri yang `owner`-nya alamat market dan entri `uiAmount == 0`, lalu
  batasi 100; jumlah pemegang juga dikurangi 1 (akun kurva bukan dompet).

