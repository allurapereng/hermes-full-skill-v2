# Waitlist / Referral Site Reconnaissance — Crypto & Web3

## Trigger
Gunakan ketika user drop URL waitlist/referral (biasanya `?ref=...`) dan minta "riset ini kabarin ke gue hasilnya".  
JANGAN langsung bikin bot — riset dulu, lapor komprehensif, tunggu diskusi + perintah gas.

---

## Urutan Riset

### 1. Download HTML Page
```bash
curl -sL "https://waitlist.example.com/?ref=KODE" | head -200
```

Cari di HTML:
- `<title>` — nama proyek
- `<meta name="description">` — tagline
- `<meta property="og:*">` — OpenGraph data
- `<script>` dengan src berisi `/assets/main-*.js` atau `/assets/index-*.js` — entry point SPA
- `<script type="module" crossorigin src="/assets/main-...">` — React/Vue bundle

### 2. Ekstrak JS Bundle — Cari env/config
```bash
curl -sL "https://waitlist.example.com/assets/env-XXXXX.js"
```

Yang dicari di file `env-*`:
| Variable | Arti |
|----------|------|
| `auth0Domain` | Domain Auth0 untuk login email |
| `auth0ClientId` | Client ID Auth0 |
| `walletConnectProjectId` | Project ID WalletConnect |
| `defaultReferralCode` | Kode referral default platform |
| `apiUrl`, `ledgerApiUrl` | Backend API endpoints |
| `evmRpcUrl` | RPC endpoint EVM |
| `isDevnetBuild` | Apakah ini build devnet/testnet |

### 3. Analisis Auth Methods — cari `wallet-providers-*` atau `auth-*`
```bash
curl -sL "https://waitlist.example.com/assets/wallet-providers-XXXXX.js"
```

Pola yang dicari:
- **Auth0 login** (email) — cari `Auth0WalletSync`, `auth0Domain`, `authorizeJwt`
- **WalletConnect** (EVM) — cari `WalletConnectAdapter`, `walletConnectProjectId`
- **Canton Wallet** — cari `canton-wallet-*`, `Ed25519`, `partyId`, `DappClient`
- **Reown/Web3Modal** — cari `ReownWalletSync`, `wagmiConfig`, `createWeb3Modal`
- **Loop Wallet** — cari `loop-wallet-*`, `connectLoopWallet`

### 4. Analisis Session & API Endpoints — cari `session-*`
```bash
curl -sL "https://waitlist.example.com/assets/session-XXXXX.js"
```

Yang diekstrak:
- Base URL API (`const v = 'https://...'`)
- Endpoints: `/v1/auth/session`, `/v1/waitlist/...`, `/v1/referral/...`
- Signing scheme: Ed25519, ECDSA, JWT
- Session expiry, maxNotional, dll.

### 5. Analisis Referral Mechanics — cari `referral-*`
```bash
curl -sL "https://waitlist.example.com/assets/referral-XXXXX.js"
```

Cari:
- Regex validasi kode referral: `^[a-z0-9_-]{3,32}$`
- Endpoint bind referral: `/v1/referral/bind`
- Endpoint claim referral: `/v1/referral/claim`
- Fungsi `signedReferralBind()`, `signedReferralClaim()`

### 6. Cek API Endpoint (jika ada)
```bash
curl -sL "https://waitlist.example.com/api/waitlist/stats"
curl -sL "https://waitlist.example.com/api/waitlist/position?ref=KODE"
```

---

## Pola Laporan ke User

Setelah semua data terkumpul, lapor pake format:

```
# 🏛️ [NAMA PROYEK] — RISET LENGKAP

## 📌 APA ITU?
[deskripsi dari meta tags + title]

## 🔐 METODE AUTH YANG TERSEDIA
- ✅ Email (Auth0) — login pake email, no wallet needed
- ✅ WalletConnect — MetaMask/Rabby dkk
- ✅ Canton Wallet / Loop Wallet

## 🆔 REFERRAL SYSTEM
- Kode lo: `KODE`
- Link: `https://...?ref=KODE`
- Regex validasi: [ada/tidak]
- Bind endpoint: [ada/tidak]

## 🟢 POTENSI (Join aja / Skip)
[penilaian — lihat siapa di belakang proyek, jaringan apa, funding]
[rekomendasi join/kumpulin referral/tunggu]

## 🤖 RENCANA BOT (setelah diskusi)
[draft arsitektur bot referral — flowchart / diagram]
```

---

## Pitfalls

- **Auth0 pake JWT** — session terbatas waktu (default ~5 menit), perlu refresh token
- **Canton Network pake Ed25519** — key pair digenerate di browser, perlu simpen private key di DB
- **JS bundle mungkin di-minify** — pake `grep` buat pola, jangan baca semua
- **API mungkin require session signature** — setiap request harus ditandatangani
- **Rate limit** — jangan spam API referral bind/claim
- **CORS** — API mungkin block non-browser request (cek header)
- **Fingerprinting** — beberapa platform detect headless browser via canvas/fingerprint

---

## Tools Flags

```bash
# Download semua JS bundle
curl -sL "https://waitlist.example.com/" | grep -oP 'src="/assets/[^"]+\.js"' | cut -d'"' -f2 | while read f; do curl -sL "https://waitlist.example.com$f" > "/tmp/$(basename $f)"; done

# Cari string tertentu di semua bundle
grep -l 'auth0\|walletconnect\|referral\|partyId\|session' /tmp/assets-*.js

# Extract readable strings dari bundle minified
cat /tmp/main-xxxxx.js | tr ';' '\n' | grep -i 'api\|url\|endpoint\|referral' | head -30
```