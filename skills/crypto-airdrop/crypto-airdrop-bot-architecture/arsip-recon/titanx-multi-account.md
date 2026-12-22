# TitanX Multi-Account (2026-10-04, LIVE)

Format .env: `OX_ACCOUNTS=email1|pass1;email2|pass2` (fallback OX_EMAIL/OX_PASS lama). Tambah akun ke-3/4 = edit .env aja, nol edit kode.

Struktur daemon (titanx-daemon.js):
- `ACCS[]` per akun: {email, key=unameOf(email), acc:TitanAccount, jwt}
- `PB[user][pair]` = PairBot per akun — masing-masing punya acc instance sendiri
- `cycleAccount(a)` (rename dari cycle()) — loop per akun + `ACCOUNT_STAGGER_MS` (2,5s) antar akun, anti rate-limit
- 1 akun error GAK matiin akun lain (try/catch per akun di main loop)
- State per akun: `S.accounts[user] = {balance,pnl,points,volume,phase}`; DAILY_LOSS_LIMIT PER AKUN
- `inventory-state.json` format baru `{perAccount:{user:{pairs,dailyLoss}}}` — legacy fallback ke akun pertama
- pollPortfolio/loadMeta/ensureAuth semua terima arg user

API /api/state:
- `accounts:[{user,email,party,sessionOk,authFailed,phase,balance,pnl,points,volume,pairs[...]}]`
- `total:{balance,accValue,unrealized,realized,fees,funding,pnl,points,tickets}`
- Backward-compat: pairs/balance/pnl/points tetap ada (dari akun pertama) biar widget lama gak blank

Dashboard:
- Section per akun (saldo/acc value/unreal-realized/fees/poin/tiket/party/session status)
- `pairCardHTML(p)` reusable per kartu pair
- Header = TOTAL gabungan semua akun

Pitfall: saat rename cycle→cycleAccount, SEMUA referensi state global (S.balance, S.pnl, invFor, checkDailyLoss) harus di-scope per akun — audit pake grep setelah patch. Backup dulu: backups/*-pre-multiacc.

## Add-on akun baru (alur terbukti, urut)
1. Tambah `email|pass` ke `OX_ACCOUNTS` di `.env` (chmod 600) → `pm2 restart titanx --update-env`. Restart 3 akun login barengan bisa sesaat 429 — bot auto-backoff, tunggu ~1 menit sebelum panik.
2. Akun baru saldo 0 → faucet `POST /v1/me/faucet` (lihat ref titanx-perp-signing-and-auth.md § faucet). +10.000 USDCX, nextClaimAt ~24 jam, klaim berikutnya auto via cycle.
3. Verifikasi hidup: log `ORDER ... 200 resting` + `[INV] ENTRY` per akun baru, `pm2 logs titanx | grep <username>`. Bukti sukses = order 200, BUKAN cuma session OK.
4. Akun testnet Auth0 terima password sama antar akun — gak masalah, tiap akun tetap party/kredensial terpisah.
