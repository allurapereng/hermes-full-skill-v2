## Likuidasi berbonus (Aave V3) ber-modal-nol — yang sudah terbukti

Kelas ini memang membayar pemanggil siapa pun, dan mesinnya bisa dibangun sekali lalu dibiarkan berjaga.
Resep yang sudah jalan (Base 8453, Aave V3 Pool `0xA238Dd80C259a72e81d7e4664a9801593F98d1c5`, Balancer Vault `0xBA12…F2C8` fee 0):

1. **Kontrak eksekutor generik** (`run(Job)` mengembalikan laba): flashloan Balancer → `liquidationCall(coll,debt,user,amount,false)` → `swapTo.call(swapData)` → bayar → sisa ke owner. Simpan `Job` di `userData`/`params` callback, **bukan** di storage, supaya bytecode kecil (biaya deploy ikut ukuran). Beri penjaga `_active` agar callback tak bisa dipicu pihak luar saat kita tidak menjalankan apa pun.
2. **Swap: pakai target+kalldata generik dari off-chain**, dan pilih pool **berdasar `liquidity()`**, bukan fee tier pertama yang ada. Pool fee 100 bisa punya liquidity ~3e6 (debu) sementara fee 500 punya ~6e11; memilih yang tipis menghasilkan revert "bayar kurang" walau ukuran transaksi kecil.
3. **Hitung sitaan jaminan dengan rumus Aave**, jangan dikira-kira:
   `sitaan = amount × harga_utang / harga_jaminan × (1 + (bonus−1e4)×(1e4−lpFee)/1e4)`,
   `bonus` dan `lpFee` diambil dari `getReserveData` (bit 32–47 dan 152–167). Bonus cbBTC 6 % nyata hanya **5,4 %** karena `liquidationProtocolFee` 10 % memotong bonusnya. Rumus ini cocok sampai satuan wei dengan hasil `liquidationCall` sungguhan.
4. **Jangan pakai debug_traceCall sebagai alat ukur sitaan**: kalau panggilan terluar revert (mis. "bayar kurang" saat probe), seluruh log ikut di-rollback sehingga Transfer jaminan tak terlihat. Pakai rumus di (3), lalu buktikan lewat simulasi `eth_call`.
5. **Pindai HF massal**: `Multicall3` `0xcA11…CA11` dengan 1.000 `getUserAccountData` per `eth_call`. **Sertakan `gas` eksplisit** di objek eth_call (mis. `0x77359400`); anvil/RPC dengan batas gas blok akan merevert multicall besar dengan "Multicall3: call failed" tanpa penjelasan.
   Tambahkan pemotongan otomatis (halve) saat satu elemen membal, supaya satu akun rusak tidak menghentikan seluruh skan.
6. **Riwayat penuh butuh RPC arsip**: RPC publik gratis membatasi/menolak `eth_getLogs` lama. Gateway Tatum (`https://base-mainnet.gateway.tatum.io`, header `x-api-key`) mengembalikan log arsip penuh dengan jendela 10.000 blok — 68 juta blok (~6.900 permintaan, 12 utas) kelar < 7 menit. Peringatan: Tatum membatasi laju endpoint tertentu (5 permintaan/menit); **jangan pakai Tatum sebagai `--rpc-url` deploy forge/cast** karena poller receipt-nya langsung kena 429 — kirim lewat RPC publik.

> lanjut: `references/likuidasi-berbonus-aave-v3-ber-modal-nol-2.md`
