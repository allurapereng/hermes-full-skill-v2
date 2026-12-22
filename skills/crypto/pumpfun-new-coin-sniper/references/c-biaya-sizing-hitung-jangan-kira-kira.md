## C. Biaya & sizing (hitung, jangan kira-kira)

Angka fee di bawah **terverifikasi live 2026-12-14** dari `pump.fun/docs/fees`; tetap ambil ulang sebelum dipakai untuk keputusan uang.

| Via | Beli | Jual | Total fee | + slippage & priority |
|---|---|---|---|---|
| Web/mobile app, tanpa referral | 1.25% + 0.45% | 1.25% + 0.45% | **3.40%** | +2-6% tipikal untuk coin baru |
| Web/mobile app, dengan referral | 1.25% + 0.40% | 1.25% + 0.40% | 3.30% | sama |
| Terminal / interface pihak ketiga | 1.25% + fee interface | 1.25% + fee interface | ~2.5% + fee interface | sama |
| Blok 0 (sama dengan creation) | + Block0 Fee (~1%, berubah) | — | — | jangan |

Hitung dan tampilkan ke user:

- `break_even_move = 1/(1 - total_cost) - 1` → dengan total cost 6% (fee + slippage), harga harus naik ~6,4% hanya untuk impas.
- Price impact di curve: beli 1 SOL saat curve terisi 10 SOL jauh lebih mahal dibanding saat terisi 50 SOL. Lebih awal = slippage lebih besar. Ingatkan.

**Sizing:** per coin **0,5-2% bankroll** (1% maksimum untuk skor 10-13, 2% untuk skor ≥ 14) · batas harian: berhenti setelah kehilangan 5% bankroll atau 3 loss beruntun · jangan menambah posisi ke coin yang merah — averaging down di curve = memberi makan sniper.

