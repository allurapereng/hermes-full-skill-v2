# Referensi platform

## Referensi platform

Angka di bawah ini **terverifikasi live 2026-12-14** dari `https://pump.fun/docs/fees` (halaman yang jadi bagian dari Terms of Use) — tetapi tetap cek ulang sebelum dipakai untuk keputusan uang, karena halaman itu menyatakan fee bisa berubah kapan saja tanpa pemberitahuan.

### Launch & bonding curve

- Buat coin: tanpa platform fee. Hanya tx fee Solana + deposit rent akun.
- Supply 1 miliar, constant-product curve, langsung tradable. Curve penuh (~85 SOL pembelian riil) → graduate otomatis ke PumpSwap. Migrasi **0.015 SOL**. LP milik protokol, bukan creator.
- Pair: SOL, USDC, atau custom asset.

### Fee bonding curve (SOL & USDC pair)

| Creator | Protocol | LP | Total |
|---|---|---|---|
| 0.30% | 0.95% | 0% | **1.25%** |

**Block0 Fee** (berlaku sejak 4 Des 2026; rate 1% saat dicek 7 Des 2026): fee tambahan untuk trade di blok yang sama dengan pembuatan coin, ditambahkan ke Protocol fee, dan berlaku di interface mana pun. Tidak kena untuk wallet creator saat pembuatan, tidak untuk blok berikutnya, tidak untuk PumpSwap (kecuali sebagai bagian rute bersambung). Rate diubah sesuka protokol.

### Fee PumpSwap canonical pool (SOL pair, tier by market cap)

| Market cap (SOL) | Creator | Protocol | LP | Total |
|---|---|---|---|---|
| 0 – 420 | 0.300% | 0.930% | 0.020% | 1.250% |
| 420 – 1.470 | **0.950%** (puncak) | 0.050% | 0.200% | 1.200% |
| 1.470 – 2.460 | 0.900% | 0.050% | 0.200% | 1.150% |
| 2.460 – 3.440 | 0.850% | 0.050% | 0.200% | 1.100% |
| 3.440 – 4.420 | 0.800% | 0.050% | 0.200% | 1.050% |
| 4.420 – 9.820 | 0.750% | 0.050% | 0.200% | 1.000% |
| 9.820 – 14.740 | 0.700% | 0.050% | 0.200% | 0.950% |
| 14.740 – 19.650 | 0.650% | 0.050% | 0.200% | 0.900% |
| 19.650 – 24.560 | 0.600% | 0.050% | 0.200% | 0.850% |
| 24.560 – 29.470 | 0.550% | 0.050% | 0.200% | 0.800% |
| 29.470 – 34.380 | 0.500% | 0.050% | 0.200% | 0.750% |
| tier tinggi | 0.05% | 0.05% | 0.20% | 0.300% |

- Non-canonical pool: creator 0%, protocol 0.05%, LP 0.25%, total 0.30%.
- USDC pair bentuknya sama: 0.30% di bawah 59k USDC, 0.95% di 59k-300k, menurun ke 0.05% di 20M+.
- Custom pair: curve 1.25% (creator 0.30%), PumpSwap flat 0.30% (creator 0.05%).
- Rute melalui lebih dari satu pool: Protocol fee diambil di quote asset pool PERTAMA, Creator/Holder Rewards + LP fee di asset pair coin yang ditradingkan.

### Platform Fee (sejak 17 Okt 2026)

- **0.45%** per trade lewat web app/mobile app; **0.40%** bila wallet memakai referral code. Termasuk first buy creator saat launch dan conditional/limit order. Juga 0.45%/0.40% atas pembelian Pack dan hasil penjualannya.
- Sebagian Platform Fee dialirkan ke referrer (porsi ditetapkan pump.fun, bisa berubah).
- **Tidak dikenakan di Terminal atau interface pihak ketiga** (mereka mungkin punya fee sendiri).
- Implikasi round trip di curve lewat app: 1.25% + 0.45% beli, 1.25% + 0.45% jual, ≈ **3.4%** sebelum slippage dan priority fee.

### Income creator

- Creator fee di setiap trade seumur hidup coin, curve + PumpSwap.
- Creator dan admin CTO bisa split fee ke beberapa wallet.
- **Holder Rewards**: creator fee dialihkan ke holder dengan ≥ ~US$20 coin, pro rata, dipotong biaya distribusi (reserve sampai US$0.01/holder SOL pair, US$0.20/holder token pair); distribusi tidak jalan bila vault < reserve + minimum (kini US$20) atau holder melebihi batas platform. Custom pair: rate flat 0.01%-3% ditentukan saat launch.
- Charity coin: fee ke charity. Cashback: tutup untuk launch baru.

### Referral

Referrer dapat porsi Platform Fee dari semua trader yang memakai kodenya, selama mereka trading, tanpa cap. Porsi bisa berubah. Satu-satunya income stream besar tanpa price risk bagi yang punya audiens.

### Attention layer

- **Livestream**: broadcast menempel ke coin; audiens stream = gelombang buyer pertama dan penggerak fee volume.
- **Mayhem Mode**: opt-in saat launch, bot trading otomatis + alokasi token ekstra untuk bot; punya screener & leaderboard sendiri.
- **GO**: marketplace bounty. Reward di-escrow, submit bukti, approval pump.fun final. Mayoritas stunt perhatian untuk coin.

### Produk lain

- **Perps** (via Hyperliquid): Perps Fee **0.05% dari notional** (0.045% dengan referral), dikenakan saat transfer aset melalui Pump Bridge, **bukan per fill**. Tidak ada builder fee saat ini. Platform Fee tidak berlaku. Contoh: notional $10k, deposit $1k → fee $5.
- **Predict** (Polymarket): Platform Fee **tidak** dikenakan pada order Event Contract itu sendiri; fee bisa dikenakan lewat mekanisme fee Polymarket. Platform Fee tetap berlaku atas dana yang masuk/keluar lewat bridge (0.45%/0.40%).
- **Packs**: Platform Fee 0.45%/0.40% dalam USDC saat beli pack / jual collectible.
- **Cross-chain swap**: Bridge Fee tetap (<$1) + Platform Fee atas jumlah yang dipindah.

### `$PUMP`

Token native. Sekitar setengah revenue protokol dipakai buyback + burn PUMP. Value-accrual token yang terikat volume platform, bukan klaim atas revenue.

