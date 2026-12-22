## 6. Fee adalah lawan yang sama besarnya dengan arah — struktur exit menentukan hasil

Ukur dulu, jangan menebak: **jumlahkan `fee` di histori dan bandingkan dengan `gross`.** Angka nyata dari 52 transaksi:
`gross +$24,83` vs `fee −$23,70` → **net +$1,10**. Artinya 95% keuntungan kotor diserahkan ke bursa, sementara WR 51,9%
terlihat "hampir impas" — sebab aslinya struktur exit, bukan analisa arah.

Sebab mekanisnya: tiap posisi bisa membayar fee **lebih dari dua kali** kalau keluar bertahap.
Pola `TP1 50% → SL ke BE` menghasilkan: fee masuk + fee keluar TP1 + fee keluar BE = 3–4 kali pembayaran per posisi,
dan leg BE selalu merugi tepat sebesar fee.

Aturan yang dipakai:

1. **Utamakan SATU TP** (mis. `1,9×ATR`) ketika `fee_2_sisi / ATR` besar. Satu kaki = dua pembayaran fee; dua kaki = sampai empat.
2. **Hitung fee dalam satuan ATR, bukan rupiah.** Contoh: `fee 0,10% notional × 20× leverage = 2% margin`; ATR 0,7% harga = 14% margin;
   jadi fee ≈ **0,14×ATR**. Sisa EV (`WR×TP − (1−WR)×SL`) harus masih positif setelah dikurangi angka itu.
3. **Leg BE yang membayar fee itu bukan "aman" — itu kerugian terjamin.** Kalau histori menunjukkan banyak `BE` dengan PnL
   ≈ −fee dan hampir tanpa pemenang dari leg itu, hapuslah mekanisme BE-nya, bukan memperkecil TP1.
4. **Jangan naikkan frekuensi untuk menutup fee.** Menambah trade memperbanyak pembayaran fee; yang menaikkan hasil adalah
   WR di atas impas `SL/(SL+TP)` dengan TP yang cukup jauh.

