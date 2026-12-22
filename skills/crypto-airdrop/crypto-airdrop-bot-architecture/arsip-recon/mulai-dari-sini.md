# Mulai dari sini

## Mulai dari sini

- `references/titanx-perp-signing-and-auth.md` — TitanX perp: Auth0 headless + session + WS; POST /v1/orders tembus 200 (canonical NEWLINE). (5 ref, 1 template, 1 script)

- `references/bot-auth-and-port-diagnostics.md` — "bot mati" = token expired padahal proses hidup; refresh server baca cookie httpOnly BUKAN Bearer; SOP cek port NAT read-only.

- `references/onchain-points-farming-bots.md` — platform ON-CHAIN (SwarmBase opBNB): UI bisa bohong, `staticCall` gate #1.
- `references/chrome-mv3-activity-pinger-and-supabase-waf.md` — BaaS nyaring IP datacenter (Conso: key valid di browser, ditolak dari VPS) → pindah ke ekstensi MV3 klien. Rumus prompt-quality, lanjut thread via chrome.history, pitfall MV3, relay OTP. Live: /root/conso-pinger/.

- `references/9chain-community-platform-analysis.md` — 9Chain pilot: geo-block EEA/UK/CH/US, VPN=ban, fingerprint device SHA256(IP+device). Gak bisa VPS-farm.
- `references/post-token-session-handoff-and-mission-verification.md` — operator menempel blob cookie: pilih 1 cookie sesi (buang `_ga`/posthog), decode JWT `exp` dulu, `Cookie:` bukan `Bearer` kalau bundle pakai `credentials:"include"`. **Misi ber-field `verified`/`rejected` = server periksa aksi X → jangan tembak `complete` sebelum aksi asli** (200 tapi poin pending permanen).
- `references/webauthn-software-authenticator-canton-wallet.md` — **Platform passkey-only TANPA
  Chrome/CDP** (live Sep 1 2026, Lattice). Authenticator WebAuthn software murni `node:crypto`
  → private key milik sendiri. 3 jebakan: panjang plaintext beda per field walau nama mirip
  (raw scalar 32B vs PKCS8); header versi klien wajib di semua endpoint atau 401 merata;
  party Canton di-bind manual lalu **wajib login ulang**. Plus trik POST `{}` → JSON Schema
  dari error 400.
- `references/pow-faucet-mining-and-per-ip-limits.md` — **faucet PoW: mining dulu, baru klaim.** Limit klaim dihitung **per-IP**, bukan per-wallet (`RECURRING_LIMIT` muncul juga di wallet yang belum pernah klaim) → 1 egress IP per wallet, saring proxy ke port 80/443/8080 + verifikasi IP egress via `api.ipify.org`. Session id harus ditangkap lewat `page.on("response")` — override `window.fetch` gak kena (SPA simpan referensi fetch duluan → sesi kebuka tapi bot gak tau → `AMOUNT_TOO_LOW`). Tutup sesi DULU baru `claimReward`. Ambang SUCCESS = target penuh, bukan `>0`.

---

