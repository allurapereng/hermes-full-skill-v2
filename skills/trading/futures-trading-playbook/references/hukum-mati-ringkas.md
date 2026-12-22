# Hukum mati (ringkas)

## Hukum mati (ringkas)
1. Tanpa **lokasi + pemicu + invalidasi (SL) + target** → tidak ada trade.
2. Risiko 0,5–2%/trade; portfolio heat ≤ 5–6%; posisi berkorelasi = satu taruhan.
3. SL objektif (balik struktur / luar sweep / 1,5×ATR), jauh di atas liq price.
4. Isolated margin; `SL% × leverage ≤ 20–30%`; swing 3–5×, scalp 10–20×.
5. HTF menentukan arah, LTF eksekusi.
6. 3 loss beruntun dalam sehari = stop; tanpa averaging rugi tanpa rencana.
7. Size naik hanya setelah statistik 100 trade membuktikan expectancy.
8. Data dulu (funding, OI, likuidasi, RS vs BTC), opini belakangan.
9. **TP wajib lolos gerbang expectancy.** `W_BE` dihitung dengan biaya lalu dibandingkan dengan win rate yang
   **benar-benar** dicapai. RR 0,5 + fee 0,08R → W_BE 72%; bot ber-WR 66% tetap rugi walau terlihat “sering menang”.
   Urutan perbaikan: naikkan RR → kecilkan biaya → baru perketat filter entry.
10. **Kerugian ekor dikunci mekanisme, bukan harapan.** BE-stop setelah +0,3–0,35R (SL pindah ke entry atau di atas
    titik impas), time-stop di bawah titik peluruhan edge, dan batas jumlah posisi **per arah** supaya satu rally/dump
    tidak menghantam semua posisi sekaligus.
11. **Arah FADE ditentukan dorongan BERTANDA, bukan osilator.** SHORT sah hanya bila perpindahan 8 candle ≥ +0,5 ATR
    (harga benar-benar naik); LONG hanya bila ≤ −0,5 ATR. StochRSI tinggi bisa muncul saat harga sedang jatuh (Stoch
    mengukur posisi RSI, bukan harga) → short setelah dump kena bounce lalu SL. Tolak entri bila dorongan berlawanan
    arah, sebesar apa pun skor osilatornya.
12. **TF acuan entry adalah hakim, bukan penasihat.** Komposit TF entry > +5 → short diblokir; < −5 → long diblokir.
    Beri bobot terbesar pada TF entry di skor, dan jadikan syarat itu **penolakan keras** — bukan pengurangan poin,
    karena skor yang masih bisa lolos akan tetap menembak melawan acuan.

