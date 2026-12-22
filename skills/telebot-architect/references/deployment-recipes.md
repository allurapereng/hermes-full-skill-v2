# Resep deployment

## Dockerfile (Python, aiogram 3)

```dockerfile
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
RUN useradd -m bot && chown -R bot /app
USER bot
CMD ["python", "-m", "app"]
```

## Compose

```yaml
services:
  bot:
    build: .
    env_file: .env
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "python", "-c", "import app.health as h; h.ping()"]
      interval: 60s
      timeout: 10s
      retries: 3
```

## systemd

```ini
[Unit]
Description=tgbot
After=network-online.target
Wants=network-online.target

[Service]
User=bot
WorkingDirectory=/opt/tgbot
EnvironmentFile=/opt/tgbot/.env
ExecStart=/opt/tgbot/.venv/bin/python -m app
Restart=always
RestartSec=5
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true

[Install]
WantedBy=multi-user.target
```

## Caddy (webhook TLS, sertifikat otomatis)

```caddyfile
bot.example.com {
    reverse_proxy 127.0.0.1:8080
}
```

## Cron

```cron
0 4 * * *  pg_dump "$DATABASE_URL" | gzip > /backup/db-$(date +\%F).sql.gz
15 4 * * * find /backup -name 'db-*.sql.gz' -mtime +14 -delete
30 4 * * 1   /opt/tgbot/.venv/bin/pip install -q -U -r /opt/tgbot/requirements.txt && systemctl restart tgbot
```

## Checklist hardening sebelum user nyata

1. Token dirotasi, `.env` chmod 600, `.gitignore` mencakupnya.
2. Webhook memakai `secret_token`, header diverifikasi.
3. Penanganan 429 dengan backoff `retry_after`.
4. Global error handler yang mencatat dan membalas dengan sopan.
5. Migrasi DB berversi, backup diuji dengan restore sekali.
6. Rotasi log dan alert saat 401 berulang (token salah).
7. `allowed_updates` dipersempit ke yang benar-benar ditangani.

## Catatan mesin ini (terukur 2026-12-14)

- `jq`, `curl`, `bash` ADA → ketiga skrip di `scripts/` langsung jalan.
- PM2 TIDAK ada di PATH biasa: binernya di `/root/.hermes/tools/node-26.7.0-linux-x64/bin/pm2`. Kalau bot dikelola PM2, panggil dengan path itu.
- Port yang sudah terpakai panel operator: 8080, 8099, 8101-8117, 8120-an; pilih port bot di luar daftar itu.
- Notifikasi Telegram dari skrip VPS: POST urlencoded ke `https://api.telegram.org/bot<TOKEN>/sendMessage`; UA browser-like untuk endpoint publik Cloudflare.
- `.env` Hermes menulis sebagian kunci TANPA `=` (format `NAMA<nilai>`), jadi parser sederhana yang hanya mencari `NAMA=` akan gagal senyap.
