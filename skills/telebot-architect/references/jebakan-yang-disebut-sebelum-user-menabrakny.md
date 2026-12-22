## Jebakan yang disebut sebelum user menabraknya

- Bot tidak bisa membaca riwayat dan tidak bisa mendaftar anggota grup sembarang. Rancang memutarnya, jangan menjanjikan.
- Privacy mode menyala = bot tidak melihat apa pun di grup. Mati atau admin = sebagian.
- `getUpdates` membalas 409 selama webhook terpasang. Hapus webhook dulu.
- `callback_data` 64 byte. Simpan state di dict/DB dengan id pendek.
- 30 msg/detik global, ~20 msg/menit ke satu grup. Batch, antre, back off pada 429 `retry_after`.
- Satu webhook pada satu waktu. Selalu set `secret_token`, verifikasi header `X-Telegram-Bot-Api-Secret-Token`.
- `file_id` terikat bot. Tidak berpindah antar bot.
- `answerCallbackQuery` cepat, kalau tidak spinner lengket.
- Delete/edit pesan orang lain dibatasi waktu. Anggap 48 jam.
- `initData` wajib divalidasi di server (HMAC-SHA256, kunci `WebAppData`) dan `auth_date` dicek — tanpa itu auth Mini App bisa dipalsukan.

Angka lengkap: `references/platform-limits.md`.

