# Hermes Telegram Bot — Config Truth (v2.1)

## 🔴 KRITIKAL: Config Key yang Bener

Jangan gunakan `gateway.telegram.*` — key config Hermes untuk Telegram langsung di root:

### ✅ BENAR
```bash
hermes config set telegram.enabled true --force
hermes config set telegram.bot_token "TOKEN" --force
hermes config set gateway.enabled true --force
```

### ❌ SALAH (gak dikenal Hermes)
```bash
hermes config set gateway.telegram.enabled true
hermes config set gateway.telegram.bot_token "TOKEN"
```

Cek:
```bash
hermes config get telegram   # liat semua config telegram
```

## 🔴 KRITIKAL: Model/Provider

Gateway start, Telegram nyambung, chat masuk — tapi **gak bakal bales** kalo model/provider gak ada:

```bash
# Cek
hermes config get model.default
hermes config get model.provider

# Set minimal
hermes config set model.provider openai --force
hermes config set model.default gpt-4o-mini --force
```

Jangan lupa API key di `/root/.hermes/.env`:
```
OPENAI_API_KEY=sk-...
```

## 🔴 KRITIKAL: python-telegram-bot di Venv (v0.21+ FHS)

**Hermes v0.21 gak pake pip — pake uv.** Venv gak punya binary `pip` sama sekali.

```bash
# ✅ BENAR (v0.21+)
/root/.hermes/bin/uv pip install python-telegram-bot

# ❌ SALAH (gak ada file)
/usr/local/lib/hermes-agent/venv/bin/pip install python-telegram-bot
$(dirname $(readlink -f $(which hermes)))/pip install python-telegram-bot
```

Verifikasi:
```bash
hermes doctor | grep telegram   # harusnya gak ada ⚠️
```

## 🔴 KRITIKAL: PATH uv belum ke-set

Kalo `uv: command not found` meski file `uv` ada di `/root/.hermes/bin/uv`:

```bash
# Pake path lengkap
/root/.hermes/bin/uv pip install python-telegram-bot

# Atau export PATH dulu
export PATH="/root/.hermes/bin:$PATH"
uv pip install python-telegram-bot
```

## 🔴 KRITIKAL: Root Ownership (Install Pake sudo)

Kalo install pake `sudo bash install-hermes.sh`, SEMUA milik root (`/root/.hermes/`, `/usr/local/lib/hermes-agent/`). User `ubuntu` gak bisa akses.

**Solusi: login sebagai root dulu**
```bash
sudo -i
# Baru jalanin semua command hermes
```

## 🔴 KRITIKAL: allowed_chats + allow_all_users

```bash
hermes config set telegram.allowed_chats "" --force
hermes config set gateway.allow_all_users true --force
```

## 🔴 KRITIKAL: User Wajib START Bot

Pertama kali, user harus tekan START atau kirim `/start`.
Kalo belum, bot gak punya chat_id tujuan — chat masuk ke void.

## Copy-Paste Safety

Jangan copy-paste script multi-line langsung ke terminal. Output teks tercampur command → `syntax error near unexpected token`.

### Cara bener:
```bash
nano script.sh
# paste semua, simpen
chmod +x script.sh
sudo bash script.sh
```

Atau jalanin **satu baris sekali**, tunggu selesai, lanjut.

## FHS Layout v0.21+

| Item | Lokasi |
|------|--------|
| Kode | `/usr/local/lib/hermes-agent/` |
| Binary | `/usr/local/bin/hermes` |
| Venv | `/usr/local/lib/hermes-agent/venv/` |
| Config | `/root/.hermes/config.yaml` |
| API Keys | `/root/.hermes/.env` |
| UV binary | `/root/.hermes/bin/uv` |

## Cek Cepat (5 Langkah)

```bash
# 1. Cek token
curl -s "https://api.telegram.org/bot<TOKEN>/getMe"
# → {"ok":true,...}

# 2. Config telegram
hermes config get telegram
# → enabled: true, bot_token: ...

# 3. python-telegram-bot di venv
/root/.hermes/bin/uv pip list 2>/dev/null | grep telegram

# 4. Model ada
hermes config get model.default

# 5. Gateway start
hermes gateway start --debug
```