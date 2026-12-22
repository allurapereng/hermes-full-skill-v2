## Fakta yang sudah dibuktikan (jangan diulang)

1. **Pasangan buku teks sudah mati.** Repo riset Arbitrum menguji 33 kombinasi rute/ukuran dan
   menemukan **nol rute untung**, terbaik −$1,08; dua-hop WETH/USDC struktural negatif. Kita mengukur
   hal sama di Base: gap 0,323% vs fee 0,35% = net **−0,027%**.
2. **Persen besar di pool tipis = jebakan.** DEGEN tampak 0,8%, tetapi setelah diuji Quoter pada lima
   ukuran (0,002–1 WETH) semuanya rugi; pool penjualnya hanya 2,85e19 likuiditas.
3. **Biaya data L1 di Base nyata** dan harus masuk model. Ambil dari GasPriceOracle
   `0x420000000000000000000000000000000000000F` `getL1Fee(bytes)`.
4. Pool yang lebih baru menyimpan selisih lebih besar daripada pool matang — penangkap pool baru
   (event factory) adalah sumber peluang utama, bukan pemindaian pasangan populer.
5. **Sapuan penuh Base sudah dilakukan dan hasilnya nol.** 2.820 token → 385 pool hidup → 153 lolos sanity →
   328 kutipan swap nyata di fork → 547 kombinasi round-trip → **0 positif**, terbaik −0,0557%. Sebabnya aritmetika:
   gap antar-pool terbaik hanya **+0,075%** sementara fee dua swap **0,131%** — gap harus > 2× fee sebelum gas
   dibicarakan. Gas BUKAN penghalang (686k gas = $0,0057 di Base); fee + impact yang menghabisi margin.
   Konsekuensinya: pada pasar tenang mesin yang benar adalah mesin yang **diam**; jangan longgarkan gerbang
   supaya "ada tembakan".
6. **Kalau nol sudah terbukti di ≥2 rantai, pindah kelas — bukan menambah frekuensi.** Scanning ulang dengan
   aturan yang sama membakar waktu; kelas yang secara DESAIN membayar pemanggil siapa pun ada tiga: **tip keeper**
   (`harvest`/`poke` yang mentransfer ke `msg.sender`), **bonus likuidasi** (meminjam token utang, melunasi posisi
   di bawah ambang, ambil 5–10%), dan **bounty on-chain**. Itu yang dituju setelah arbitrase kosong, dan biayanya
   diukur per kelas (modal minimum vs bayaran) sebelum satu tx pun dikirim.

