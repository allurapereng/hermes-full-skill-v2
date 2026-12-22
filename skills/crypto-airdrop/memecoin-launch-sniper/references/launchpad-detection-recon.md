# Launchpad Detection & Recon

## Prosedur umum (berlaku untuk launchpad apa pun)

1. **Resolve domain dulu.** `https://dns.google/resolve?name=<d>&type=A` → `Status: 3` = NXDOMAIN.
   Coba varian (apex, `www.`, TLD lain) sebelum menyatakan proyeknya mati.
2. **Ambil HTML app-nya**, tarik daftar chunk JS (`/_next/static/immutable/chunks/*.js` untuk Next.js,
   `assets/*.js` untuk Vite), lalu grep isi chunk untuk path `"/api/..."` dan host absolut.
   Nama chunk ber-hash dan berubah tiap deploy — selalu turunkan ulang, jangan hafal.
3. **Probe kandidat dengan GET biasa dan BACA STATUS-nya:**
   - `200` = ada
   - `405` = ada tapi butuh method lain (POST)
   - `404` + shell HTML Next.js = itu catch-all client-side routing, BUKAN route API
   - `530` / `404` di `frontend-api.*.pump.fun` = jalur lama sudah tidak dipakai
4. **200 kosong tidak berarti endpoint-nya tidak ada.** Feed yang benar bisa ada di nama sibling
   (mis. `/api/tokens` balas `{"tokens":[]}` sementara `/api/launches` justru berisi 100 entri).
5. Semua langkah di atas read-only. Jangan kirim transaksi saat recon.

## Alamat & endpoint terverifikasi

### pump.fun (Solana)
- Program: `6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P`
- Global account: `4wTV1YmiEkRvAtNtsSGPtUrqRYQMe5SKy2uB4Jjaxnjf` (PDA `["global"]`)
- Deteksi: `logsSubscribe` ke program; tiap koin baru punya instruksi create + dev buy di tx yang sama.
- Halaman `/api/*` di `frontend-api.pump.fun` sudah tidak melayani (530).

**Cara baca konstanta biaya dari Global account (tanpa API pihak ketiga):**
```
getAccountInfo(GLOBAL, {encoding:"base64"})  -> base64
raw = base64.b64decode(data)
skip 8 byte anchor discriminator
layout lanjutan:  initialized u8 | authority 32 | feeRecipient 32 |
                  virtualTokenReserves u64 | virtualSolReserves u64 | realTokenReserves u64 |
                  totalSupply u64 | feeBasisPoints u64 |
                  withdrawAuthority 32 | enableMigrate u8 | poolMigrationFee u64 | creatorFeeBasisPoints u64
semua u64 little-endian (`<Q`)
```
Nilai terukur (bukan asumsi): `virtualSolReserves` = **30 SOL**, `feeBasisPoints` = **95**,
`creatorFeeBasisPoints` = **5** → **1,00% per transaksi**, dibayar di sisi beli dan sisi jual.

### Raydium LaunchLab (Solana) — dipakai banyak launchpad pihak ketiga
- Program: `LanMV9sAd7wArD4vJFi2qDdfnVhFxYSUg6eADduJ3uj`
- Cek hidup: `getSignaturesForAddress(<program>, {limit:1})` → lihat `blockTime` entri terbaru.
- `api-v3.raydium.io` tidak punya route `launchlab/*`; jangan andalkan itu.

### StonkFun (Solana)
- Domain benar: **`stonkfun.xyz`** (apex + `www`). `stonk.fun` = NXDOMAIN, jangan dipakai.
- Koin dipasangkan dengan **aset dunia nyata yang di-tokenisasi** (xStocks): SPYX (S&P500),
  NVDAX, GOOGLX, QQQX, TSLAX, CRCLX, COINX, MSTRX, AMZNX, OPENAI, DOGE, USDC, SOL, MET.
- Launch lewat **Raydium LaunchLab**; `launchpad` di feed bernilai `launchlab`.
- `baseTokenProgram` = **Token-2022** (`TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb`) untuk semua token.
- `transferTaxBps` bervariasi (0 / 100 / 300) — mayoritas 100 (1%). Masukkan ke model biaya.
- API JSON hidup di domain yang sama:
  - `GET /api/launches` → `{launches:[...]}` 100 launch terbaru. Field: `mint`, `pool`, `creator`,
    `name`, `symbol`, `logoUrl`, `quoteMint`/`quoteSymbol`, `createdAt` (ISO, real-time),
    `launchpad`, `isRewardLaunch`, `transferTaxBps`, `flywheelShareBps`, `creatorShareBps`,
    `communityShareBps`, `airdropBps`, `baseTokenProgram`, `startMarketCapUsd`, `targetMarketCapUsd`.
  - `GET /api/quote-tokens` → daftar aset pasangan (`quoteMint`, `symbol`, `name`, `category`, `launchLabReady`)
  - `GET /api/v2/featured-pool` → token unggulan + `status` (`graduated`), `graduationProgress`, market cap
  - `GET /api/live-config` → flag platform (`{"enabled":false}` saat mainnet nonaktif)
  - `GET /api/asset/quote-logo/<mint>` → asset logo
- **Catatan penting:** field feed ini TIDAK memuat link X/website. Sosial ada di metadata
  (`gateway.irys.xyz/...`), jadi gerbang sosial harus diambil dari metadata URI atau on-chain, bukan dari feed.
- **Feed JSON-nya berada di balik bot-checkpoint WAF (kelas Vercel).** Gejala persisnya: `403` yang
  datang dalam ~30 ms, header `x-vercel-mitigated: challenge` + `x-vercel-challenge-token`, dan body
  halaman HTML "Security Checkpoint". Ini tembok WAF per-IP-datacenter, BUKAN endpoint mati dan BUKAN
  bug kode — jangan simpulkan feednya hilang. Memutar User-Agent/host/path saja tidak menembusnya
  (sudah dicoba), jadi jangan habiskan sesi di situ. Yang dibutuhkan: egress residential, ATAU cookie
  challenge yang didapat dari browser yang benar-benar menjalankan JS — dan cookie itu **wajib diuji
  dulu** mengembalikan `200` sebelum dipercaya bot (jangan asumsikan lolos). Selama belum ada jalur
  yang terbukti, pakai sumber lain (pump.fun via `logsSubscribe`) dan pastikan kegagalan telinga ini
  tidak menahan telinga yang lain.

### Robinhood Chain (EVM, chainId 4663)
- RPC: `https://rpc.mainnet.chain.robinhood.com`, `https://robinhood-rpc.publicnode.com`
- Launchpad: Pons. **Factory yang ada di dokumentasi bisa sudah berhenti memproduksi launch** —
  verifikasi dengan `eth_getLogs` pada topik `TokenLaunched` sebelum memakai alamat itu.
- Alamat factory aktif bisa dibaca dari payload frontend app-nya (feed launch ikut ter-embed di HTML SSR).

## Pitfall

- Domain, alamat kontrak, dan endpoint API dari catatan lama/gambar/dokumentasi pihak ketiga harus
  diverifikasi ulang tiap kali. Yang paling sering basi: alamat factory/launchpad dan nama endpoint.
- Jangan simpulkan "tidak ada API" hanya dari hasil probe nama path tebakan. Path yang benar sering
  beda nama (`/api/launches` vs `/api/tokens`), dan jawaban 404 ber-HTLM shell bukan bukti.
- **`programSubscribe`/`accountSubscribe` cuma mengirim akun yang DIMILIKI program itu.** Program
  launchpad bisa cuma jadi PEMICU, sementara akun pool yang menarik dimiliki program lain — contoh
  nyata: pool Raydium LaunchLab dipegang AMM v4 `675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8`,
  sehingga `programSubscribe(<program LaunchLab>)` balas SUKSES tapi **senyap total (0 notifikasi)** —
  tanpa error, jadi mudah disalahartikan "programnya sepi". Sebelum menyimpulkan: `getAccountInfo(<akun
  yang kamu pedulikan>)`, baca field `owner`, lalu subscribe ke program PEMILIK akun itu.
