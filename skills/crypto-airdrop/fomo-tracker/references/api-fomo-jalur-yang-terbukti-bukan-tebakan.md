## API FOMO — jalur yang TERBUKTI (bukan tebakan)
- Host: `https://prod-api.fomo.family`. Butuh header `Authorization: Bearer <access token>`.
- **`GET /v2/users/{uuid}/activity` → 200** — inilah feed beli/jual (100 item terbaru,
  `hasNextPage`). Field penting: `inTokenAddress/outTokenAddress` (arah trade),
  `inHumanAmount/outHumanAmount`, `humanUsdAmountIn/Out`, `createdAt`, `signature`,
  `networkId`, `activityType`.
- **`GET /v2/users/{uuid}` → 200** (profil: `userHandle`, `displayName`, `address` (Solana),
  `evmAddress`, `numTrades`, `followers`, `totalPnL`).
- **`GET /v2/users/current` → 200** — siapa pemilik token.
- **Pencarian username TIDAK ADA**: `/v2/users/<username>` → 400/404,
  `/v2/users/search` → 400 (`params.userId must be a uuid`), v1 → 404. Satu-satunya cara:
  ubah handle → uuid dari app (tab Network) atau pindai `/v2/leaderboard?limit=100&page=N`
  (param `search`/`sort` DIABAIKAN, hanya 100 baris per halaman).
- **Arah beli/jual dari in/out**: `in` = quote (USDC/USDT/SOL) → BELI, `out` = quote → JUAL.
  **Jebakan fatal**: set pembanding quote WAJIB huruf kecil dan stringnya disalin dari
  respons API. Salah satu karakter hilang pada mint USDC (43 vs 44 char) membuat semua
  trade terdeteksi "tukar" dan yang tampil justru USDC-nya, bukan koinnya.
- Rate limit nyata: percobaan beruntun cepat → **Cloudflare 429/1015**. Beri jeda ≥1,5 s
  antar panggilan saat memetakan jalur.

