# Momentum scanner — SCAN PRA-SYARAT (domain/X/anti-rug) & cara ambil metadata pump.fun

Modul `/root/momentum-scanner/lib/pra/` = gerbang WAJIB sebelum filter momentum.

## 1. Metadata token: IPFS gateway dari VPS
- `ipfs.io` → 403 "blocked"; `dweb.link`, `w3s.link`, `nftstorage.link` → 403 Cloudflare
  "Just a moment" (challenge). Jangan jadi gateway utama.
- **Yang TEMBUS dari VPS (2026-10-13):** `gateway.pinata.cloud/ipfs/<cid>`,
  `ipfs.filebase.io/ipfs/<cid>`, `4everland.io/ipfs/<cid>` → 200 (205 byte JSON).
- URI pump.fun bentuknya `https://ipfs.io/ipfs/<cid>` → WAJIB pecah CID lalu failover ke
  gateway yang tembus, jangan GET uri apa adanya (mesti 403).
- `api.dexscreener.com/latest/dex/tokens/<mint>` BALIK KOSONG (`pairs: []`) untuk koin
  umur < beberapa menit → tidak berguna untuk scanner real-time.

## 2. Sumber uri TERCEPAT & UNIVERSAL: akun mint (Token-2022)
`getAccountInfo(mint, jsonParsed)` → `data.parsed.info.extensions[]` ada
`extension: "tokenMetadata"` dengan `state.name/symbol/uri` — **45 ms**, tanpa API key,
berlaku walau `CreateEvent` tak terbaca. Ini ganti ketergantungan pada decode event WS.
Token lama (SPL) tak punya ekstensi ini → fallback ke laporan RugCheck / uri dari event.

## 3. Jalur RPC (create tak ter-decode) mudah kena mint KUOTASI
`postTokenBalances` sering memberi WSOL/USDC (bukan koin baru) → 86 "koin" sampah.
Filter: buang mint kuotasi (`So111…112`, `EPjF…1v`, `Es9v…NYB`), pilih kandidat yang
`owner` akun mint-nya = `TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb` (Token-2022).

## 4. Anti-rug cepat (2 sumber paralel)
- on-chain: `mintAuthority` & `freezeAuthority` HARUS null.
- RugCheck **laporan PENUH** `api.rugcheck.xyz/v1/tokens/<mint>/report` (200, ±5 KB):
  `risks[]`, `score`, `score_normalised`, `tokenMeta.uri`, `totalHolders`, `creator`,
  `deployPlatform`. Tolak bila ada `risks[].level` = danger/critical/high
  (contoh nyata: "Single holder ownership"). Endpoint `/report/summary` (137 B) cuma
  kasih risks+score — tak ada `tokenMeta.uri`, jadi pakai `/report` saja.

## 5. Gerbang & satuan
- `pra_umur_domain_hari: 40`, `pra_umur_x_hari: 60` — `domain_age.check()` dan
  `x_age.check()` mengembalikan **HARI** (bukan jam). Salah label "h" bikin bingung
  (nilai 315 = 315 hari = 10 bulan).
- Wajib punya domain & akun X; domain platform (pump.fun, dexscreener, dst) TIDAK dihitung.
- Indeks pemakaian-ulang lokal `data/reuse.json` {domain:{d:[mints]}, x:{h:[mints]}} —
  catat SEBELUM putuskan, supaya koin sendiri tak dihitung "dipakai orang lain".
- Lama scan nyata: rata ~3,8 s (min 0,5 s, max 9 s) — gerbang momentum "masuk ≤3 s"
  harus dilonggarkan batas waktunya (dipakai 12 s) TAPI bukti permintaan tetap dihitung
  hanya dari trade detik 0-3.

## 6. Pitfall kode
- `from lib.pra import periksa` mengambil **MODUL** (`lib.pra/periksa.py`), bukan fungsi →
  `TypeError: 'module' object is not callable`. Pakai
  `from lib.pra.periksa import periksa` atau ekspor di `lib/pra/__init__.py`.
- `lib/sim.py` yang memanggil `log()` tanpa mendefinisikannya → `NameError` tepat saat
  tembakan pertama. Selalu `node --check`/`ast.parse` + uji jalur nyata sebelum restart.
- Detik bukti vs detik masuk: hitung `beli/wallet/rasio` HANYA untuk trade `t - t0 <= 3`,
  tapi evaluasi masuk di setiap trade (scan 4-5 s tetap boleh masuk selama mcap ≤ +20%).

## 7. Hasil nyata (13 Okt 2026, 7 menit, 94 koin)
`tanpa web/X 66 · umur 13 · rug 7 · uri 2 · lain 6` → **0 lolos** (1 koin OLYL lolos di
uji manual: domain 5 jam, X 2,4 jam, rugcheck aman, 2,7 s). Lolos = langka; 70% koin
pump.fun memang tak punya website sendiri di metadata.
