# PoW mining faucet — pola riset dan garap

Kelas: faucet yang bukan sekali-klik melainkan sesi mining browser
(PoWFaucet: paste address + Turnstile -> startSession -> /mine/<sid> ->
miner Argon2 via WebSocket -> balance naik -> tutup sesi -> claimReward
-> QUEUED -> SENDING -> SENT). QWAP/QMS adalah contoh live.

## 1. Bedah bundle dulu, jangan nebak endpoint

- Simpan bundle JS utama ke /tmp, lalu grep pola ini:
  `startSession(`, `claimReward(`, `getSessionStatus`, `closeSession`,
  `isClaimable`, `stopButtonCaption`, `requiredForStart`,
  `requiredForClaim`, `CONCURRENCY`, `powTimeout`, `maxClaim`,
  `workerCount`, `hardwareConcurrency`, `throttle`, `hashrateLimit`,
  `"QUEUED"`, `claimIdx`, `requestAmount`, `requestCircle`.
- Kunci alur ada di tiga tempat: pemanggil API (startSession/claimReward),
  tombol stop (caption berubah jadi "Stop Mining & Claim Rewards" saat
  `isClaimable`), dan auto-close (`balance >= maxClaim` -> closeSession()).
- `isClaimable = balance >= minClaim` — di bawah min, stop manual
  memunculkan dialog "balance too low" dan reward hangus.

## 2. Ambil config live, jangan hardcode

- `GET /api/getFaucetConfig?cliver=2.5.1` = sumber kebenaran:
  minClaim, maxClaim (wei, 18 desimal), sessionTimeout, powTimeout,
  powIdleTimeout, argon2 params (m/t/p), powDifficulty, powHashrateLimit,
  captcha `{provider, siteKey, requiredForStart, requiredForClaim}`.
- `/config.json` publik memberi limit request (`requestAmount` per
  `requestCircle` jam, mis. 4 request / 24 jam).
- Klaim tanpa captcha itu normal bila `requiredForClaim: false` —
  captcha hanya di start. Jangan anggap bug.

## 3. Aturan sesi yang mematikan bot

- Satu sesi aktif per IP (`CONCURRENCY_LIMIT`): sesi nyangkut yang idle
  tetap memblokir alamat lain sampai `powIdleTimeout` menutupnya.
  Bot WAJIB garap berurutan, tutup sesi lama dulu, lalu ulangi wallet
  YANG SAMA — jangan lanjut ke wallet berikut saat kena limit.
- Sebelum start, baca sesi yang app simpan sendiri di `localStorage`
  (mis. key `powSessionStatus`). Milik wallet INI yang masih
  `running`/`claimable`/`claiming` -> resume (buka halaman mining-nya,
  lanjut mining). Milik wallet LAIN yang masih aktif -> TUNGGU lepas,
  JANGAN kirim `closeSession` ke sesi orang: sesinya mati di tengah
  dengan saldo bawah minimum (`AMOUNT_TOO_LOW`) dan kedua wallet rugi.
- Tangkap session id dari respons asli `startSession` via event browser
  `page.on("response")` + `resp.json()`, BUKAN override `window.fetch`
  lewat `page.evaluate`: app modern menyimpan referensi `fetch` asli
  duluan sehingga override tidak pernah kerekam — sesi kebuka di server
  tapi bot buta dan menandainya gagal. Jangan menebak sid dari URL;
  halaman bisa gagal navigasi walau sesi sudah kebuka (sesi yatim =
  pemblokir).
- Urutan klaim: tunggu status `claimable` (auto-close saat max) atau
  kirim `closeSession` via WS, BARU `claimReward`. Klik Send tanpa sesi
  mining = QUEUED palsu tanpa token masuk.
- Status klaim `QUEUED/SENDING/SENT` dihitung dari
  `claimIdx` vs `processedIdx` + `claimHash`, bukan dari HTTP 200 —
  verifikasi delta saldo on-chain sebelum/sesudah.

## 4. Worker dan estimasi

- Default worker = `navigator.hardwareConcurrency || 4`, bisa diubah via
  `setWorkerCount()` + `throttle`; server membatasi via `hashrateLimit`.
- Pembanding hashrate: ukur H/s per worker dari sesi referensi
  (mis. total H/s / jumlah worker), lalu hitung mundur:
  `jam per klaim = target / (H/s-per-worker x worker x rate-per-share)`.
  Sampaikan estimasi sebagai rentang, bukan angka pasti.

## 5. Probe on-chain pendamping

- Sebelum klaim massal: `getCode` router/factory/token, `allPairsLength` +
  `allPairs(i)` + `getReserves` untuk peta pair likuid, `getAmountsOut`
  untuk quote nyata, `estimateGas` swap/LP untuk biaya per tx.
- Cek simbol/desimal token dari kontrak — nama variabel di script lama
  bisa menipu (mis. alamat bernama WETH ternyata simbol WQMS).
- Gas testnet bisa nyaris nol (mis. 7 wei/gas) — jangan asumsikan biaya
  mainnet; ukur dulu baru hitung modal per wallet per hari.
