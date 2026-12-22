---
name: telegram-bot-messaging
description: "Use when sending Telegram alerts, files or approvals."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Telegram Bot Messaging

Kirim update, alert, file, baca balasan, dan jalankan ask-and-wait approval lewat
Telegram Bot API. Pure bash + curl + jq — tidak ada dependensi selain bot token.
Skrip: `scripts/telegram.sh`; config default `~/.config/telegram/config` (mode 600).

## When to Use

- Mengirim pesan/file/alert dari workflow, hook, cron job, atau pipeline CI.
- Tugas panjang perlu memberi tahu atau meminta persetujuan di ponsel (pertanyaan inline-button yang menunggu jawaban).
- Wiring "notify me when done" atau "ask me before proceeding" ke sesi otomatis.
- Bukan untuk: bot interaktif multi-user penuh (pakai `telebot-architect`); bukan untuk mengirim pesan massal/spam; bukan untuk membaca chat pribadi orang lain.

## Alur kerja

1. **Setup (sekali).** `bash scripts/telegram.sh setup` — panduan BotFather, validasi token via `getMe`,
   minta kirim pesan ke bot untuk menemukan chat ID; tulis config mode 600 dan kirim konfirmasi.
2. **Bot tambahan.** `bash scripts/telegram.sh setup --bot alerts` (token `BOT_ALERTS_TOKEN`).
3. **Target tambahan.** Tambahkan bot ke grup/channel, kirim pesan, `read --all` untuk melihat chat ID,
   lalu tulis `TARGET_<NAME>=<chat_id>` di config dan pakai `--to <name>`.
4. **Kirim.** `send` (teks), `file` (dokumen; gambar otomatis jadi foto), `ask` (inline button, tunggu),
   `read` (pesan masuk baru sejak cursor).
5. **Integrasi.** Cron/CI: panggil `send` di akhir job; approval gate: cek stdout `ask` == opsi yang diminta.
6. **Verifikasi.** Exit code + (bila mungkin) `read` untuk memastikan pesan sampai.

## Perintah nyata

```bash
bash scripts/telegram.sh setup
bash scripts/telegram.sh setup --bot alerts

bash scripts/telegram.sh send "Deploy finished ✅"
bash scripts/telegram.sh send "low priority" --silent
bash scripts/telegram.sh send "*bold* alert" --format md      # fallback ke plain bila ditolak
bash scripts/telegram.sh send "<b>bold</b> alert" --format html
bash scripts/telegram.sh send "hi" --to alerts --bot work
bash scripts/telegram.sh file report.pdf "Q3 report"
bash scripts/telegram.sh file screenshot.png "Build output"
bash scripts/telegram.sh read --limit 5
bash scripts/telegram.sh read --all

ANSWER=$(bash scripts/telegram.sh ask "Deploy to prod?" --options "Yes,No" --timeout 300)
# exit 0 = dijawab (stdout = jawaban), 2 = timeout, 1 = error

if [ "$(bash scripts/telegram.sh ask 'Deploy to prod?' --options 'Yes,No')" = "Yes" ]; then
  ./deploy.sh
fi
```

Config (env menang; sisanya dari file):

```bash
TELEGRAM_BOT_TOKEN=123:ABC...         # default bot
TELEGRAM_CHAT_ID=987654321            # default target
BOT_ALERTS_TOKEN=456:DEF...           # --bot alerts
TARGET_FAMILY=-100987...              # --to family (chat/group/channel id)
TELEGRAM_APPROVER_IDS=123456789       # approver default (comma-separated)
APPROVERS_FAMILY=123456789,987654321  # approver untuk --to family
TELEGRAM_CONFIG_DIR=~/.config/telegram
```

Claude Code hooks (`settings.json`):

```json
{
  "hooks": {
    "Notification": [{"hooks": [{"type": "command",
      "command": "bash ~/.claude/skills/telegram/scripts/telegram.sh send \"🔔 Claude needs input in $(basename \\\"$PWD\\\")\""}]}],
    "Stop": [{"hooks": [{"type": "command",
      "command": "bash ~/.claude/skills/telegram/scripts/telegram.sh send \"✅ Claude finished in $(basename \\\"$PWD\\\")\" --silent"}]}]
  }
}
```

## Jebakan

- **4096 karakter**: teks panjang di-split otomatis; pengiriman bisa parsial — laporkan bila terpotong, jangan anggap terkirim utuh.
- **Format ditolak** → fallback plain; jangan andalkan bold/HTML untuk membawa informasi penting.
- **`ask` dan `read` berbagi cursor per bot** → `ask` mengonsumsi pesan yang akan terlihat di `read` berikutnya.
- **Satu proses per bot**: webhook mode bentrok dengan `getUpdates`; jangan jalankan polling ganda.
- **Group**: bot default hanya melihat mention/reply; untuk semua pesan jadikan admin atau `/setprivacy` di BotFather.
- **Approval di grup** butuh `TELEGRAM_APPROVER_IDS`/`APPROVERS_<NAME>`; tanpa allowlist, `ask` menolak. User ID pengirim harus cocok.
- **Jawaban harus reply langsung** ke pertanyaan; pesan lain dari sender yang diizinkan bukan approval.
- **Token = kendali penuh bot**: simpan di config 600/secret store, jangan di argv (skrip mengirim URL via stdin) atau log.
- **GIF/WebP sebagai foto** bisa gagal/berubah; pakai mode dokumen bila fidelity penting.
- **Caption foto punya limit terpisah** dari teks; jangan gabungkan asumsi 4096.
- **Timeout/error bukan izin**; jangan auto-retry saat status kirim tidak pasti.
- **Config dir/cursor** harus privat & milik user; jangan di path yang bisa ditulis pihak lain.
- **Setup** menemukan chat pending terbaru: verifikasi ID numerik lewat kanal tepercaya sebelum kirim konfirmasi.

## Rujukan

- references/asli.md
- scripts/telegram.sh
- README.md

## Verifikasi

- Jalankan `scripts/telegram.sh` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- `send` exit 0 lalu `read`/cek chat; `ask` uji dua jalur (jawaban → exit 0, timeout → exit 2).

## Sumber

- https://core.telegram.org/bots/api
- https://core.telegram.org/bots/api#sendmessage
- https://core.telegram.org/bots/features
- https://t.me/BotFather
