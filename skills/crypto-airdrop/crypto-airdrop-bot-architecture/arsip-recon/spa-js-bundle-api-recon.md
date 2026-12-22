# SPA JS Bundle API Recon — Endpoint & Flow Extraction dari Minified Frontend

## Kapan pakai
Ketika platform target adalah **SPA (Vue/React/Vite)** dan API docs tidak tersedia. Daripada trial-error headless browser, download JS bundle dan ekstrak endpoint langsung.

## Teknik Dasar

```bash
# 1. Download halaman utama untuk tau path JS bundle
curl -sL "https://target.com/" | grep -oP 'src="[^"]*\.js[^"]*"' | head -5

# 2. Download bundle (bisa 1.6 MB+ untuk Vue3 production build)
curl -sL "https://target.com/assets/index-xxxxx.js" -o /tmp/bundle.js

# 3. Ekstrak semua endpoint paths
grep -oP '["'\''](/[a-zA-Z0-9/_-]*)["'\'']' /tmp/bundle.js | sort -u | head -50

# 4. Ekstrak HTTP methods + path pairs
grep -oP '["'\''](GET|POST|PUT|DELETE)["'\''"]\s*,\s*["'\''"]/[^"'\'']+["'\''"]' /tmp/bundle.js | head -30

# 5. Ekstrak function names terkait keyword tertentu
python3 -c "
import re
kw = 'register|login|checkIn|claim|task|referral|invite|wallet'
with open('/tmp/bundle.js') as f: js = f.read()
for m in re.finditer(r'(async\s+)?function\s+(\w*(' + kw + r')\w*)\s*[=\(]', js, re.I):
    print(m.group(2))
"
```

## JoinCare Case Study (Vue3 + Vite + viem/wagmi)

### Dapet dari 1 file JS bundle (1.6 MB):

| Informasi | Sumber di Bundle |
|-----------|-----------------|
| Backend base URL | Variable `Yz`, resolver `Mz()` → environment `prod` → `apiBaseUrl` dari `VITE_API_BASE_URL` |
| Auth flow | Function `tG()` = GET nonce, `rG()` = POST register, `sG()` = POST login |
| HTTP wrapper | Function `Xe(method, path, {body, query, withSign})` — otomatis inject header Jc-Sign, Jc-Person, Jc-Request-Id, Jc-Time, Jc-Signature (HMAC-SHA256) |
| Signature HMAC | Function `Zz()` — concat body+path+requestId+token_suffix+uid+time, HMAC-SHA256 with token as key |
| Register body | `{walletAddress, message, signature, inviteCode}` — signature dari `personalSign(nonceMessage, privateKey)` |
| Check-in on-chain | Contract `0xE029161...` di BSC chainId 56, function selector `0x38e3ae54` |
| Task system | `GET /client/taskhall/v1/info`, `POST /client/taskhall/v1/checkIn({txHash})`, `POST /client/taskhall/v1/completeTask({platform, task_id, task_key, reply_text})` |
| Flow register | `GET nonce → personalSign(message) → POST register({walletAddress, message, signature, inviteCode})` |
| Flow login | `GET nonce(action=login) → personalSign → POST login` |

### Keyword Penting Waktu Analisis

```python
keywords = ['checkin', 'daily', 'task', 'signup', 'register', 'login', 'auth', 'verify',
            'wallet', 'invite', 'referral', 'claim', 'VITE_', 'apiUrl', 'baseURL',
            'writeContract', 'simulateContract', 'encodeFunctionData', 'personalSign',
            'signMessage', 'nonce', 'chainId', '0x[a-f0-9]{40}']
```

### Endpoint Pattern JoinCare

Endpoint JoinCare berbentuk `/client/{domain}/v1/{action}`:
- `/client/auth/v1/nonce` — dapatkan message untuk signing (GET, ?walletAddress=&action=)
- `/client/login/v1/register` — daftar wallet baru (POST, {walletAddress, message, signature, inviteCode})
- `/client/login/v1/login` — login wallet existing (POST)
- `/client/login/v1/autoLogin` — auto login pake token (POST, authenticated)
- `/client/taskhall/v1/info` — info XP, streak (GET, authenticated)
- `/client/taskhall/v1/checkIn` — submit tx hash check-in (POST, {txHash})
- `/client/taskhall/v1/completeTask` — complete social task (POST, {platform, task_id, ...})

### Invite Code Handling

Invite code disimpan di `sessionStorage` key `jc_invite_code`. Flow:
1. Buka URL `?invite_code=XXXXX`
2. Kode disimpan ke sessionStorage
3. Pas register, field `inviteCode` dikirim di body
4. Referrer dapat +50 XP setelah teman first sign-in on-chain

## Pitfall

- Bundle bisa **1.6 MB+** — baca dengan stream / line-by-line, jangan load penuh di editor
- Function names di minified JS biasanya **1-2 huruf** (Xe, rG, tG, Mz, dll) — kunci nyari string path-nya, bukan nama function
- String path di minified Vue/Vite kadang pakai **template literal** `${variable}` — cari juga regex yang tolerate `\${`
- HMAC signature header bisa blocking — kalau cuma test endpoint tanpa auth, cek query parameter `withSign: !1` (false) untuk endpoint publik
- Contract address, chainId, RPC URL bisa beda per env (prod vs test) — cari variable `VITE_ENVIRONMENT`, `VITE_CHECKIN_ADDRESS`, `L2` object mapping