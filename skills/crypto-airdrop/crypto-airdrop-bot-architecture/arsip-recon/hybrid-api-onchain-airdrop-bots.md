# Hybrid API + On-Chain Airdrop Bots (JoinCare Pattern)

## Kapan pola ini muncul

Platform airdrop yang **registrasi/login via backend API** (REST, wallet signature auth) tapi **core action-nya on-chain** (check-in, claim, mint via smart contract). Contoh terverifikasi: **JoinCare Labs** (`joincarelabs.com`, BSC chainId 56, Sep 24 2026).

Pola ini sangat umum — dipakai Layer3, Galxe, QuestN, dan sebagian besar platform DeSci/L2 points farming. Bukan murni API (seperti 9Chain) dan bukan murni on-chain (seperti SwarmBase).

---

## 1. Riset: cara baca SPA bundle tanpa headless browser

JoinCare pakai Vue 3 + Vite (SPA). Semua API endpoint, auth flow, dan konfigurasi kontrak ada di JS bundle. Tanpa Playwright/Chromium (sering crash di VPS mini), pakai metode ini:

```bash
# 1. Curl index.html → extract JS bundle path
curl -sL "https://joincarelabs.com/" | grep -oP 'src="[^"]*index-[^"]*\.js"' | head -1

# 2. Download bundle (bisa 1-2 MB, mentok ~10 MB)
curl -sL "https://joincarelabs.com/assets/index-XXXXXXXX.js" -o /tmp/platform.js

# 3. Ekstrak endpoint API — cari path pattern
grep -oP '"[^"]*/(client|api|v1|auth|user|task|login|register)[^"]*"' /tmp/platform.js | sort -u

# 4. Cari konfigurasi env — VITE_ vars berisi kontrak address, chainId, dll
grep -oP 'VITE_[A-Z_]+:"[^"]*"' /tmp/platform.js

# 5. Cari flow register/login — cari pattern nonce → sign → register
#    Biasanya: tG("GET","/client/auth/v1/nonce") → signMessage → 
#              rG("POST","/client/login/v1/register", {walletAddress, message, signature, inviteCode})
```

Pitfall: response API sering bersarang di `data`:
```
res.data → { status: true, data: { uid, signature, ... } }
```
Bukan `res.data.signature` langsung. Selalu cek `res.data.data` dulu.

---

## 2. Auth flow: wallet signature via REST

JoinCare auth adalah **EIP-4361 style** (Sign in with Ethereum) lewat REST, bukan Web3 wallet connect:

| Langkah | Endpoint | Body/Params | Response |
|---------|----------|-------------|----------|
| 1. Nonce | `GET /client/auth/v1/nonce?walletAddress=0x...&action=register` | — | `{ message: "JoinCare wants you to sign in...\\nNonce: xxx" }` |
| 2. Sign | `wallet.signMessage(message)` | — | `signature: "0x..."` |
| 3. Register | `POST /client/login/v1/register` | `{ walletAddress, message, signature, inviteCode }` | `{ data: { uid, signature: "JWT", type: "BACKER" } }` |
| 4. Login | `POST /client/login/v1/login` (sama) | `{ walletAddress, message, signature }` | `{ data: { uid, signature: "JWT" } }` |
| 5. Auto-login | `POST /client/login/v1/autoLogin` | `{}` (dengan header Jc-Sign, Jc-Person, dll) | Token refresh |

Key insight: **JWT disimpan di JS sebagai variable `ol` (jc_token) dan `Sf` (jc_uid/uc_uid)** — bukan cookie. HTTP header untuk auth:

```
Jc-Sign: <token>
Jc-Person: <uid>
Jc-Request-Id: <uuid>
Jc-Time: <unix_timestamp>
Jc-Signature: HMAC-SHA256(token + method + path + body + timestamp + uid)
Jc-Language: en-us
```

HMAC signature dihitung dari `token` sebagai key, concatenation request + timestamp + uid sebagai message. Tanpa HMAC yang benar, endpoint authenticated return 401.

---

## 3. Endpoint penting untuk bot referral & check-in

Dari JS bundle JoinCare (tersimpan di `/tmp/joincare.js`):

| Method | Endpoint | Auth | Fungsi |
|--------|----------|------|--------|
| GET | `/client/auth/v1/nonce` | No | Dapatkan message untuk signing |
| GET | `/client/login/v1/registrationStatus` | No | Cek status registrasi wallet |
| POST | `/client/login/v1/register` | No | Register wallet (isi inviteCode untuk referral) |
| POST | `/client/login/v1/login` | No | Login wallet |
| GET | `/client/taskhall/v1/info` | Yes | Cek info quest / XP / streak |
| GET | `/client/taskhall/v1/tasks` | No | List available tasks per platform |
| GET | `/client/taskhall/v1/xBinding` | Yes | Cek status binding X/Twitter |
| POST | `/client/taskhall/v1/checkIn` | Yes | Submit tx hash check-in on-chain |
| POST | `/client/taskhall/v1/checkIn/reconcile` | Yes | Reconcile check-in (kalau backend missed event) |
| POST | `/client/taskhall/v1/completeTask` | Yes | Claim task reward (Twitter/Telegram) |
| GET | `/client/taskhall/v1/pointFlows` | Yes | Riwayat point/XP |
| POST | `/client/login/v1/autoLogin` | Yes | Auto-login with existing token |

Endpoint non-auth (tanpa token) bisa diakses langsung. Endpoint withSign:true perlu header auth + HMAC.

---

## 4. Referral mechanics — invite code di sessionStorage

JoinCare referral flow:

```
1. User buka URL: joincarelabs.com/?invite_code=IMRZXL
2. Frontend simpan ke sessionStorage: jc_invite_code = "IMRZXL"
3. Pas user register via /client/login/v1/register, inviteCode dikirim di body
4. Referrer (pemilik kode) dapat +50 XP setelah teman first sign-in
5. Teman dapat +10 XP welcome
```

**Anti-sybil:** 1 wallet = 1 akun. Referral hanya kredit setelah teman benar-benar sign-in on-chain (butuh tx hash). Jadi referral yang cuma register tapi gak pernah check-in on-chain gak menghasilkan XP.

Bot referral bisa:
- Generate wallet baru (Wallet.createRandom())
- Dapatkan nonce → sign dummy message → register dengan inviteCode
- Simpan wallet + token ke file JSON
- **Per 5 wallet = +250 XP** potensial (kalau semuanya check-in)

Formula referral value: `(5 × 50) + bonus streak teman` = minimal 250 XP per batch.

---

## 5. Check-in on-chain: daily tx ke BSC

Check-in JoinCare adalah **on-chain transaction** ke kontrak:

- **Kontrak:** `0xE029161be55922edf3eC9D222142edf057d196ee` (BSC chainId 56)
- **Function selector:** `0x38e3ae54` (kemungkinan `dailyCheckIn()` — tanpa parameter)
- **Gas:** ~100,000 gas (~0.0002 BNB per tx)
- **Flow:** Kirim tx on-chain → dapet txHash → POST ke `/client/taskhall/v1/checkIn` dengan body `{ txHash }`
- **Reward:** +10 XP per hari + streak bonus

⚠️ **Butuh BNB asli di wallet utama.** Tanpa BNB, tx gak bisa dikirim. Solusi:
- Isi BNN wallet utama (min 0.01 BNB untuk ~50 check-in)
- Kalau BNB habis, tx gagal → wallet stuck. Pakai reconcile endpoint kalau perlu.

---

## 6. Arsitektur bot hybrid

Bot untuk JoinCare punya dua komponen terpisah:

```
/root/joincare-bot/
├── utils.js           # Shared: axios instance, API call wrappers, HMAC sign
├── referral.js        # Auto referral: generate wallet → register → simpan
├── checkin.js         # Auto check-in: login → kirim tx on-chain → submit hash
├── status.js          # Read-only: cek XP, streak, task status
├── referred-wallets.json   # Database wallet referral (chmod 600)
├── checkin-state.json      # State: streak, lastCheckIn, total
├── main-account.json       # Private key wallet utama (TIDAK di git)
└── package.json
```

### Pola referral (stateless, per-batch):

```js
// Tiap batch: generate 5 wallet → register → simpan
for (let i = 0; i < 5; i++) {
  const w = Wallet.createRandom();
  const nonce = await api.get('/client/auth/v1/nonce', { params: { walletAddress: w.address, action: 'register' } });
  const message = nonce.data.data.message;
  const signature = await w.signMessage(message);
  const reg = await api.post('/client/login/v1/register', { walletAddress: w.address, message, signature, inviteCode });
  // simpan w.privateKey + reg.data.data.signature (token) ke JSON
}
```

### Pola check-in (stateful, perlu wallet utama):

```js
// 1. Login
const nonce = await api.get('/client/auth/v1/nonce', { params: { walletAddress: wallet.address, action: 'login' } });
const sig = await wallet.signMessage(nonce.data.data.message);
const login = await api.post('/client/login/v1/login', { walletAddress: wallet.address, message, signature: sig });
const token = login.data.data.signature;
const uid = login.data.data.uid;

// 2. Kirim tx on-chain
const tx = await signer.sendTransaction({ to: CHECKIN_CONTRACT, data: '0x38e3ae54', gasLimit: 100000 });

// 3. Submit hash ke backend
await api.post('/client/taskhall/v1/checkIn', { txHash: tx.hash }, {
  headers: { 'Jc-Sign': token, 'Jc-Person': String(uid), 'Jc-Request-Id': crypto.randomUUID(), 'Jc-Time': String(Math.floor(Date.now()/1000)) }
});
```

---

## 7. Deploy sebagai Hermes cron job

Bot referral jalan setiap 4 jam pakai Hermes cron (bukan PM2, karena one-shot):

```bash
# 1. Buat bash wrapper di ~/.hermes/scripts/
cd /root/joincare-bot && node referral.js 2>&1

# 2. Buat cron job
cronjob(action='create', name='joincare-referral-bot', schedule='every 4h', script='joincare-referral.sh')
```

Bot check-in jalan sekali sehari jam 7 UTC (14:00 WIB):

```bash
cronjob(action='create', name='joincare-checkin-bot', schedule='0 7 * * *', script='joincare-checkin.sh')
```

Hermes cron `script` path harus relatif ke `~/.hermes/scripts/`. Script bash dipakai sebagai bridge ke Node.js.

Perbedaan dengan PM2: Hermes cron cocok untuk one-shot job periodik. PM2 cocok untuk daemon (while-true loop).

---

## 8. Pitfall umum hybrid API + on-chain

### 8.1 Response wrappers

JoinCare API merespon dengan wrapper:
```json
{ "status": true, "data": { "uid": 4212, "signature": "eyJ..." }, "message": "", "code": "" }
```
Kode yang **salah** (langsung akses `res.data.signature`):
```js
if (loginRes?.signature) // WRONG — signature ada di dalam .data
```

Kode yang **benar**:
```js
if (loginRes?.status === true && loginRes?.data?.signature) // OK
```

### 8.2 Private key sudah ada prefix 0x

`Wallet.createRandom().privateKey` dari ethers SUDAH menghasilkan `0xabcdef...` — jangan tambah `0x` lagi. Normalisasi:

```js
function normalizeKey(k) {
  return k.startsWith('0x') ? k : '0x' + k;
}
```

### 8.3 Auto-claim referral butuh on-chain activity

Referral XP hanya dikredit kalau referral melakukan sign-in on-chain. Bot referral saja (register tanpa check-in) **belum menghasilkan XP** ke referrer. Bot referral menghasilkan XP ke referrer hanya kalau:
1. Wallet referral register (via invite code)
2. Wallet referral isi BNB dan kirim tx check-in on-chain
3. Backend mengkredit +50 XP ke referrer

### 8.4 HMAC auth untuk endpoint authenticated

JoinCare pakai HMAC-SHA256 untuk authenticated request. Kalkulasi:

```js
const message = (body || '') + path + requestId + (token.slice(-8)) + uid + timestamp;
const hmac = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(message));
const signature = Array.from(new Uint8Array(hmac)).map(b => b.toString(16).padStart(2,'0')).join('');
```

Tanpa HMAC: endpoint withSign:true return 401. Simulasikan dengan ethers Wallet untuk endpoint publik dulu.