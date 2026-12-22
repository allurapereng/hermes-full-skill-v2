# Pasang, jaringan, rate limit, dan jalur tanpa CLI

## Pasang

```bash
npm install -g gmgn-cli@1.7.5     # dipatok; `latest` mengubah skema parameter
gmgn-cli config --check; echo EXIT=$?
gmgn-cli config                    # EXIT=1: cetak tautan berisi pubkey Ed25519 → kirim ke user
gmgn-cli config --apply <KEY>      # setelah user mengirim kunci
```
Kunci di `~/.config/gmgn/.env`; `GMGN_PRIVATE_KEY` hanya rute tulis. JSON ke stdout — pipe `jq`
dulu. Windows: biner di `%APPDATA%\npm`, `ipconfig` ganti `ip addr`.

**`--check` 0 tapi 401/403 dengan kredensial benar = IPv6.** API hanya IPv4:

```bash
curl -s -4 https://ipv4.icanhazip.com
curl -s -6 https://ipv6.icanhazip.com     # mengembalikan alamat = IPv6 hidup
```
Perbaikan: matikan IPv6, putuskan WARP, atau paksa IPv4/SOCKS.

## Rate limit

Leaky bucket `20/20`; laju ≈ `20 ÷ weight`. Bobot: stats 3, activity 3, created-tokens 2,
security 1. 429 → berhenti, baca `X-RateLimit-Reset`/`reset_at`, sebut jam lokal, lanjutkan sisa.
Retry saat cooldown memperpanjang ban 5 detik (maks 5 menit). Upgrade:
`https://gmgn.ai/ai?chain=bsc&tab=paid_plans` (sekali per tugas).

## Fallback

`curl` biasa ke `gmgn.ai` dijawab Cloudflare 403 — itu blokir klien, bukan API kosong. Fetch dari
**dalam** halaman gmgn.ai yang sudah dimuat (Camoufox), lalu parse JSON yang sama:

```python
from camoufox.sync_api import Camoufox
MINT = "<solana mint>"
with Camoufox(headless=True, geoip=False, i_know_what_im_doing=True, locale="en-US") as b:
    p = b.new_page()
    p.goto(f"https://gmgn.ai/sol/token/{MINT}", wait_until="domcontentloaded", timeout=90000)
    p.wait_for_timeout(6000)                       # biarkan challenge selesai
    r = p.evaluate("""async(u)=>{const r=await fetch(u,{credentials:'include'});
                    return r.status+'|'+(await r.text()).slice(0,400)}""", URL)
```

Endpoint yang **200** (diukur 2026-12-19): `/defi/quotation/v1/rank/sol/swaps/1h?limit=5` (identik
`market trending`), `/api/v1/token_stat/sol/<mint>` (holder_count, `top70_sniper_hold_rate`, `stat.*`),
`/defi/quotation/v1/tokens/top_buyers/sol/<mint>?limit=100`,
`/vas/api/v1/token_traders/sol/<mint>?limit=100`,
`/defi/quotation/v1/smartmoney/sol/walletNew/<wallet>?period=7d` (**`winrate` selalu null** — hitung
winrate dari fill sendiri, jangan menyebutnya winrate GMGN).
Yang **404**: `/defi/quotation/v1/tokens/<chain>/<mint>` (butuh `/api/v1/token_stat/…` sebagai
gantinya), `top_traders`, `/api/v1/wallet_stat/…`, `/defi/quotation/v1/wallets/…/stats`.

Tak menandatangani: cukup baca, **tidak** untuk swap/cooking. 1 panggilan/±1,5 s, cache 10 menit.

## Jebakan

`GMGN_API_KEY` hilang → CLI berhenti sebelum request (bukan masalah jaringan). Simbol ber-pipe/
backtick merusak tabel — bersihkan. CLI menolak 4 rantai yang API terima (`tron monad megaeth
xlayer`): batas di CLI, bukan API.
