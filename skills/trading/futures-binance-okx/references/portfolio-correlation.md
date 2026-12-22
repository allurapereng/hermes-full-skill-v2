# SKILL: portfolio-correlation
Tujuan: mencegah "3 posisi terasa 3, kenyataannya 1 taruhan".

## 1. MATRIKS KORELASI
Hitung korelasi return 30 hari pada TF 4H antar simbol watchlist.
- korelasi > 0,8 → anggap SATU posisi; total risiko keduanya ≤ 1 × risiko normal
- korelasi 0,5–0,8 → total risiko 1,5 ×
- korelasi < 0,4 → boleh masing-masing risiko penuh
Altcoin cenderung > 0,85 terhadap BTC; perlakuan khusus wajib.

## 2. BETA HEDGE
$$\text{qty}_{hedge} = \beta \times \frac{\text{notional}_{alt}}{P_{BTC}}$$
Gunakan beta dari regresi 30 hari. Hedge parsial (50–70%) untuk mengurangi risiko arah,
bukan menghilangkannya.

## 3. DELTA NETRAL
Bila bot punya beberapa posisi, hitung delta portofolio bersih dalam USD.
Target: |delta bersih| ≤ 30% dari total risk notional. Bila lebih → seimbangkan.

## 4. ATURAN KORELASI KRISIS
Saat panic (BTC turun > 5% dalam 1 jam), semua korelasi menuju 1.
Aksi: kurangi posisi alt lebih dulu, pertahankan posisi BTC/ETH.

## 5. ADL & RISIKO BURSA
- Diversifikasi antar bursa: rasio Binance:OKX target 60:40.
- Jangan simpan 100% margin di satu bursa.
- Pantau `adlQuantile` Binance; turunkan size bila skor tinggi.
- Pantau jadwal maintenance bursa; hindari entry 30 menit sebelum maintenance.

## 6. BATAS SEKTOR
Maksimum 2 posisi dari sektor yang sama (L1, DeFi, AI, meme, RWA, L2).
Meme coin: selalu size lebih kecil (volatilitas lebih tinggi, likuiditas lebih tipis).
