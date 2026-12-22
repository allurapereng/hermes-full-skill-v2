# TitanX V5 Referral Bot — Pola dari 2 Batch (81 Reff Berhasil)

## Dual Signing
- **Canonical** (`X-Session-Sig`): pake `padField(key, val)` = `${key}:`.padEnd(14,' ') + String(val). Format `Daml-Perp-Referral-Bind v=1` / `Daml-Perp-Username-Set v=1` / `Daml-Perp-Social-Set v=1`
- **Envelope** (`X-Request-Sig`): pake `key: value` (1 spasi). Format `Daml-Perp-Request v=2`. JANGAN pake padField sini.

## @noble/ed25519 Version Trap
- v1: `ed.utils.randomSecretKey()`
- v2: **`ed.utils.randomPrivateKey()`** ⚠️ BREAKING CHANGE
- Cek versi: `node -e "import * as ed from '@noble/ed25519'; console.log(Object.keys(ed.utils))"`

## Proxy HTTP Fallback
Dari 400 proxy HTTP flashproxy.io, hanya ~12-15% support HTTPS CONNECT.
Error `EPROTO` / `wrong version number` = proxy HTTP mentah, skip coba proxy lain.

```javascript
async function tryWithFallback(url, body, headers, proxies) {
  for (let attempt = 0; attempt < 5; attempt++) {
    const p = proxies[Math.floor(Math.random() * proxies.length)];
    try {
      const agent = new HttpsProxyAgent(p);
      return await axios.post(url, body, { httpsAgent: agent, timeout: 15000, ...headers });
    } catch (e) {
      if (e.code === 'EPROTO' || e.code === 'ECONNRESET') continue;
      throw e;
    }
  }
  throw new Error('Semua proxy gagal');
}
```

## Stagger Delay + Organik
Delay acak 3-6 detik antar akun. Distribusi referral diacak (jangan per-blok).

## Social Endpoint — BELUM BERES
- Web UI TitanX: PAKE `@` di telegram & twitter (dari screenshot user langsung)
- API: pake `@` → error `telegram_invalid`, tanpa `@` → session rejected
- Belum ketemu format canonical yang bener untuk `Daml-Perp-Social-Set v=1`

## Output JSON
File `accounts-v5.json` per batch. Detail lengkap: address, privateKey, ed25519Key, sessionId, accountId, referral/username/social status, proxyUsed.