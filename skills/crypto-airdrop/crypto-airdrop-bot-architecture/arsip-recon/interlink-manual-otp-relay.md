# InterLink manual OTP relay (bot Python, dua tahap)

Kapan: token akun InterLink expired dan bot nangkring di log `imapPassword not set` /
`All threads dead. Restarting in 30s` — OTP-nya nyampe HP/email operator, bukan ke IMAP bot.
Bot (`/root/interlink-bot/bot.py`) punya fungsi siap pakai yang bisa di-import:
`load_accounts()`, `save_accounts(list)`, `check_login_id(cfg)`, `check_passcode(cfg)`,
`send_otp(cfg, email)`, `verify_otp(cfg, otp)` → `(access, refresh)`.

## trigger-otp.py (tahap 1)
```python
import sys, time
import bot                      # bot.py cuma auto-run di `if __name__=="__main__"` — aman di-import
cfg = next(a for a in bot.load_accounts() if a["name"] == sys.argv[1])
bot.check_login_id(cfg)         # None = ke-429, treat unknown; False = ID gak ada
email = bot.check_passcode(cfg) or cfg["email"]   # passcode valid = email balik
for i in range(3):
    if bot.send_otp(cfg, email): print("OTP TERKIRIM", email, time.strftime("%H:%M:%S")); break
    time.sleep(5)
```
Catatan: 429 di check-login-id ITU BIASA (rate limit), send-otp tetep jalan — jangan panik.

## verify-otp.py (tahap 2, kode dari operator)
```python
access, refresh = bot.verify_otp(cfg, OTP)
if access:
    for acc in bot.load_accounts():
        if str(acc["loginId"]) == str(cfg["loginId"]):
            acc["access"], acc["refresh"] = access, refresh
            acc["_saved_at"] = int(time.time())
    bot.save_accounts(data)
```
Decode exp JWT (base64url payload `exp`) buat laporkan umur token: access ±1 jam
(auto-refresh oleh bot), refresh ±30 hari.

## Verifikasi hidup — TANPA restart PM2
`sleep 35; pm2 logs interlink --lines 12 --nostream` → thread nge-reload accounts.json
sendiri, bukti: `Claimable! Waiting 51s before claiming (human-like)...`.
Proses bot tetap online selama token mati (daemon catch thread death + retry 30s) —
jadi "bot mati" versi operator = token expired, bukan crash.

## Jebakan waktu nulis script
`sys.argv = [sys.argv[0]]` DI PUNCAK script merusak arg sendiri (argv[1] ilang).
Jangan reset argv cuma buat import bot — import aja langsung.
