# Oracle lanjutan (bukan spot)

## TWAP lintas observasi (Uniswap V3)
- `observe(,consult(,period,secondsAgo)` — TWAP = akumulator harga×detik. Kalau window observasi < umur posisi, rata-rata bisa digeser murah lalu posisi ditutup sebelum akumulator membaik.
- Periksa `cardinality`: 2–3 slot = observasi mudah ditimpa.
- Hitung biaya geser: butuh trade ≥ beberapa % reserv; pool dalam = mati.

## Chainlink (bug klasik yang masih hidup di fork)
```solidity
(uint80 roundId, int256 answer,, uint256 updatedAt, uint80 answeredInRound) = feed.latestRoundData();
require(answer > 0, "neg");
require(updatedAt != 0 && block.timestamp - updatedAt <= HEARTBEAT, "stale");
require(answeredInRound >= roundId, "stale round");
require(answer >= minAnswer && answer <= maxAnswer, "band");
```
Yang sering hilang: cek `updatedAt`, cek `minAnswer/maxAnswer` (pembekuan di batas → LUNA/UST, stETH depeg), dan **uptime feed sequencer** di L2:
```solidity
(, int256 up,, uint256 upAt,) = sequencerFeed.latestRoundData();
require(up == 1 && block.timestamp - upAt <= GRACE, "sequencer down");
```
Tanpa ini, di Arbitrum/Optimism bisa meminjam saat sequencer mati dan oracle masih menyajikan harga pra-mati.

## Pyth / Redstone (push feed)
- Relayer push `updateData`; kalau kontrak tidak memeriksa `publishTime` dan `conf` → harga basi / confidence lebar.
- Serangan favorit: front-run tx `updatePriceFeeds` di mempool → ambil posisi sebelum update mendarat, tutup sesudahnya.
- Cari `getPriceUnsafe`, `publishTime`, `updateData`.

## LST / rebasing
- Protokol yang benar: `getPooledEthByShares`; yang bisa dimanipulasi: `get_dy` dari pool Curve tipis (`stEthPerToken` tidak ikut bergerak).

## Fallback oracle chain
- `try/catch` di jalur harga: kalau primary bisa dipaksa revert (griefing), fallback yang lebih lemah otomatis aktif. Griefing tanpa modal.
