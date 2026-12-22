# Hermes Telegram Bot — First Setup Diagnosis

## Root Cause Tree

```mermaid
flowchart TD
    A[Bot gak bales] --> B{Cek config}
    B -->|gateway.enabled false| C[hermes config set gateway.enabled true]
    B -->|telegram.enabled false| D[hermes config set gateway.telegram.enabled true]
    B -->|bot_token kosong/salah| E[Dapat token dari @BotFather]
    B -->|config.yaml corrupt| F[hermes config set ... pake CLI, jangan nano]
    B -->|semua udah bener| G{Bot jalan?}
    G -->|Tidak| H[hermes gateway start]
    H --> I{Error?}
    I -->|401| J[Token salah - ulang /newbot]
    I -->|connection refused| K[Proxy/firewall blocking]
    I -->|ModuleNotFound| L[cd hermes-agent && uv sync --frozen]
    I -->|Address in use| M[Port 9090 dipake - cek ss -tlnp | grep 9090]
    G -->|Ya| N[PM2-kan: pm2 start hermes -- gateway start && pm2 save]
```

## Cek Cepat (5 Langkah)

```bash
# 1. Status gateway
hermes gateway status

# 2. Cek config gateway
hermes config get gateway.enabled
hermes config get gateway.telegram.enabled
hermes config get gateway.telegram.bot_token

# 3. Health check
hermes doctor

# 4. Test start
hermes gateway start

# 5. PM2 persist
pm2 start hermes -- gateway start
pm2 save
```

## BotFather — Cara Dapat Token

1. Buka Telegram
2. Cari @BotFather (centang biru)
3. Ketik /newbot
4. Kasih nama (contoh: "My Hermes Bot")
5. Kasih username (contoh: @my_hermes_bot_bot — harus diakhiri 'bot')
6. Dapet token: `7984118435:AAH...`
7. Set: `hermes config set gateway.telegram.bot_token "7984118435:AAH..."`

## Kuis: Coba Kirim Pesan

Kirim `/start` atau `halo` ke bot — harusnya dibales dalam 2-10 detik. Kalo gak:
- Cek log: `pm2 logs hermes --lines 20`
- Cek gateway: `hermes gateway status`
- Restart: `pm2 restart hermes`