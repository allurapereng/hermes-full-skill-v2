## Procedure

1. **Saring pool**: buang `liquidity()==0`, `sqrtPriceX96 <= 4295128740` (belum init), dan pasangan
   yang hanya punya satu venue. **Sebelum mengutip harga, pastikan ada JALUR MASUK-KELUAR**: salah satu token
   harus punya pool WETH/USDC di venue mana pun, atau token yang dipinjam ada di vault Balancer. Gap tanpa jalur
   masuk tidak bisa diambil walau persennya ratusan.
2. **Ukur, jangan menebak**: QuoterV2 dua arah, cari **ukuran optimal** (ternary search) karena laba
   memuncak di titik tertentu lalu turun.
3. **Model biaya penuh**: gas L2 (`gasPrice × gasLimit`) + **L1 fee** + fee 2 swap
   (`feeA + feeB`, ppm) + premium pinjaman (Balancer 0; Aave V3 0,05%) + slippage yang tersisa.
4. **Gerbang kelayakan** (semua wajib):
   - laba bersih deterministik > 0, dan > `5× (gas L2 + L1 fee)`;
   - laba > $0,10 untuk rantai murah, > $1 untuk rantai mahal;
   - ukuran ≤ 2% kedalaman pool tujuan;
   - saldo gas ≥ 0,0008 ETH (Base) atau setara nilai gas 30 transaksi.
5. **Simulasi gratis** ke kontrak eksekutor lewat `eth_call`; fungsi eksekutor **mengembalikan laba**
   sehingga hasil simulasi = angka nyata, bukan tebakan. Wajibkan **ada data kembalian**: `stdout` kosong
   dianggap gagal (RPC bermasalah), bukan lolos.
6. **Re-quote sebelum kirim**: harga bergerak antar blok. Kalau re-quote < 70% nilai simulasi, batalkan.
7. **Kirim** dengan gas limit tetap, lalu verifikasi: saldo kita **naik** dan/atau log `Transfer` ke kita.
   Status 1 saja bukan bukti.
8. **Ulang otomatis** tiap 5 menit; tulis tiap upaya ke ledger, termasuk yang kosong.

