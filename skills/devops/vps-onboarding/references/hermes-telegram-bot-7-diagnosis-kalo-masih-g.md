# Hermes Telegram Bot — 7 Diagnosis Kalo Masih Gak Mau

## Hermes Telegram Bot — 7 Diagnosis Kalo Masih Gak Mau

### ❌ 1. Model/Provider Belum Di-set (PALING SERING!)

Ini biang kerok utama. Gateway nyala, token bener, bot diem:
```
⚠️ No inference provider is configured — Hermes cannot chat yet.
```

**Solusi:**
```bash
hermes model                       # pilih interaktif
# atau
hermes config set model.provider openai --force
hermes config set model.default gpt-4o-mini --force
```
Isi API key di `/root/.hermes/.env`:
```env
OPENAI_API_KEY=***
```

### ❌ 2. Config Key Berubah di Hermes v0.21

**Config gateway versi lama (SALAH — gak dikenal):**
```bash
hermes config set gateway.telegram.enabled true     # ✗ error!
hermes config set gateway.telegram.bot_token "..."   # ✗ error!
```

**Config gateway versi baru (BENAR):**
```bash
hermes config set telegram.enabled true --force
hermes config set telegram.bot_token "8851304253:***" --force
hermes config set gateway.enabled true --force
```

### ❌ 3. Token Bot dari @BotFather

1. Buka Telegram → `@BotFather`
2. `/newbot` → kasih nama → dapet token
3. Cek token valid:
```bash
curl -s "https://api.telegram.org/bot8851304253:***/getMe"
```
Balasan `{"ok":true,...}` → OK. Balasan `401` → token salah.

**⚠️ Jangan include kurung `< >` atau `/getMe` di token!**

### ❌ 4. python-telegram-bot Belum Terinstall

```bash
# Install pake uv (bukan pip!)
/root/.hermes/bin/uv pip install python-telegram-bot
```

### ❌ 5. Allowed Users Terbatas

Kalo `allowed_chats` diisi dengan numeric ID, cuma user itu yang bisa chat.
Biarkan semua orang bisa akses:
```bash
hermes config set telegram.allowed_chats "" --force
hermes config set gateway.allow_all_users true --force
```

### ❌ 6. Gateway Service Error

```bash
hermes gateway status
hermes gateway logs --tail 20
tail -50 /root/.hermes/logs/gateway*.log 2>/dev/null
```

Kalo ada error `Failed to connect to bus: No such file or directory` — sistem gak punya dbus.
Solusi: jalanin gateway langsung:
```bash
hermes gateway start
```

Atau pake PM2:
```bash
pm2 start /usr/local/bin/hermes -- gateway start
pm2 save
```

### ❌ 7. PATH / Permission (Install Pake sudo)

Kalo install pake `sudo bash install-hermes.sh`, SEMUA file milik root.
User `ubuntu` gak bisa akses `/root/.hermes/`.

**Solusi: login sebagai root dulu:**
```bash
sudo -i
```
Abis itu baru jalanin semua command Hermes.

