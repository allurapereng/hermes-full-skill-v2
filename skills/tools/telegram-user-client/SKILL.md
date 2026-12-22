---
name: telegram-user-client
description: 'Use when querying Telegram bots as a user account.'
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [tools, telegram, telethon, mtproto, bot]
triggers:
  - telethon
  - tg-user
  - message another bot
  - SessionPasswordNeededError
dependencies:
  - python3
  - telethon
  - python-dotenv
metadata:
  hermes:
    category: tools
---

# Telegram user client — bertanya ke bot lain sebagai akun user

Bot Telegram umumnya tidak bisa mengirim pesan ke bot lain (kecuali Bot-to-Bot Mode
yang diaktifkan di @BotFather dan hanya berlaku di chat/grup tertentu). Untuk query bot
seperti `@RickBurpBot` / `@tokenscan` (scan CA, cek rug) dari agen, pakai akun **user**
lewat MTProto (Telethon). Template kerja: `/root/tg-user` di VPS.

## When to use

- Agen perlu query bot Telegram (scan CA, cek rug, market data) yang hanya melayani akun user.
- Gateway Hermes adalah bot, tetapi bot target tidak merespons bot lain.
- Login Telethon mentok `SessionPasswordNeededError` / `PhoneCodeExpiredError` dan butuh alur OTP/2FA benar.
- Perlu menguji panel inline keyboard bot sendiri seperti yang dilihat klien Telegram.

Bukan untuk: mengirim spam/broadcast massal, membuat akun otomatis, membaca chat orang lain
tanpa izin, atau bot-to-bot resmi yang cukup memakai Bot API (`@BotFather` Bot-to-Bot Mode).

## Struktur

```
/root/tg-user/
  .env                 TG_API_ID, TG_API_HASH, TG_PHONE   (chmod 600)
  .venv/               pip: telethon python-dotenv qrcode
  data/tg.session      sesi login (chmod 600); hapus = logout
  tools/tg_login.py         OTP berkode + `status`
  tools/tg_login_ssh.py     login interaktif (OTP -> kode -> 2FA), input hidden
  tools/tg_login_2fa.py     QR di terminal + prompt cloud password
  tools/tg_qr.py            QR login background -> data/qr.png (rotasi 60s)
  tools/tanya.py            <bot> <teks> [detik]  satu bot
  tools/cek.py              <CA> [detik]  Rick + TokenScan sekaligus
  tools/gabung.py           join channel/grup publik
  tools/panel_uji.py        <bot> <teks> [teks tombol]  uji panel bot sendiri
```

## Langkah kerja

1. Cek sesi: `cd /root/tg-user && ./.venv/bin/python tools/tg_login.py status`
   (harus `is_user_authorized()`).
2. Belum login: jalankan `tg_login_ssh.py` di terminal sendiri (paling andal).
   Alur OTP berkode: `send` lalu `verify <kode>` segera — kode lama hangus saat `send` dipanggil ulang.
3. Bot target harus di-`/start` dulu: `tanya.py <bot> "/start" 15`.
4. Tanya: `tanya.py <bot> <teks> <detik>` atau `cek.py <CA> <detik>`.
5. Ambil balasan dengan `get_messages(entity, min_id=pesan.id)` — jangan andalkan event
   `NewMessage`; banyak bot membalas lewat edit atau pesan kedua.
6. Untuk uji panel, pakai `panel_uji.py` dan periksa `raw_text` + `buttons` (lihat bawah).

```python
# inti pengambilan balasan yang tahan edit
sent = await client.send_message(bot, text)
msgs = await client.get_messages(bot, min_id=sent.id, limit=5)
for m in msgs:
    print(m.raw_text)
    for row in (m.buttons or []):
        print([b.text for b in row])
```

## Uji panel bot sendiri (inline keyboard)

```bash
cd /root/tg-user && ./.venv/bin/python tools/panel_uji.py @<bot> /start
cd /root/tg-user && ./.venv/bin/python tools/panel_uji.py @<bot> /status "nama tombol"
```

- Cetak `balas.raw_text` lalu `balas.buttons` per baris — itu keyboard yang diterima klien.
- Pesan yang sudah diedit: `m = (await c.get_messages(ent, limit=1))[0]`, lalu `m.buttons[i][j].text`.
- **Tombol menempel pada pesannya**: setelah kode panel diubah, pesan lama tetap memakai tombol
  lama. Bila operator bilang tombol tidak muncul, minta kirim `/start`/`/status` baru — jangan
  mengubah kode lagi sebelum ini dipastikan.

## Edge case

- **2FA/cloud password**: QR & OTP login gagal di `SessionPasswordNeededError`. Password cloud
  Telegram tidak boleh lewat chat/argumen/echo — selalu `getpass`. Bila tool lain (gateway Hermes)
  juga butuh login, matikan 2FA sementara, login semuanya, lalu nyalakan lagi.
- **QR umur ~60 detik**: harus dirender ulang sebagai PNG tiap rotasi.
- **`get_entity` gagal** = belum pernah interaksi → `/start` dulu.
- **Rick minta join `@RickBurpBotNews`** (kadang channel partner) sebelum scan → `gabung.py`.
- **Rate limit harian Rick/TokenScan**: jangan loop cepat; beri jeda.
- **Bot membalas sebagai edit**: `min_id` saja bisa melewatkan edit pesan lama; baca pesan
  terakhir (`limit=1`) juga.
- **Sesi = akses penuh akun**: `chmod 600` untuk `.env` dan `data/*.session`; jangan bagikan file sesi.

## Guardrail

- Jangan pernah meminta/menulis kode OTP, password cloud, atau API hash ke chat/log.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan menyimpan sesi di repo/git; hapus file sesi untuk logout (`rm data/tg.session`).
- Jangan mengklaim bot merespons sebelum ada `raw_text` nyata dari `get_messages`.

## Kriteria selesai

- [ ] `tg_login.py status` mengembalikan `is_user_authorized()` true.
- [ ] Bot target merespons `/start` dan pertanyaan uji (ada `raw_text` nyata).
- [ ] Untuk panel: `buttons` tercetak dan tombol yang diklik menghasilkan perubahan yang terlihat.
- [ ] `.env` dan sesi berekstensi `600`.

## Sumber

- https://core.telegram.org/api/bots/bot-to-bot.md
- https://docs.telethon.dev/en/stable/basic/signing-in.html
- https://tl.telethon.dev/methods/messages/send_message.html
- https://tl.telethon.dev/methods/messages/edit_inline_bot_message.html
