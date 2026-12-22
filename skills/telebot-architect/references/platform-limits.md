# Batas nyata dan penegakannya

Kabar burung vs server. Rancang untuk kolom kanan.

| Constraint | Nilai nyata | Konsekuensi rancangan |
|---|---|---|
| Laju kirim global | 30 msg/detik per bot | Antre + token bucket, bukan tembak-lepas |
| Per chat | ~20 msg/menit ke satu grup | Batch digest, throttle pengumuman |
| Panjang pesan | 4096 karakter | Pecah di batas paragraf, code block utuh |
| Caption | 1024 karakter | Caption panjang = pesan lanjutan |
| Unggah, cloud API | 50 MB | Lebih besar perlu local Bot API server |
| Unggah, local Bot API | 2 GB | Self-host `--local`, baru 2 GB |
| Unduh via `getFile` | 20 MB | Plafon cloud API; local server menaikkan |
| Command per scope | 100 | Scope per tipe chat dan bahasa |
| Nama command / deskripsi | 32 / 256 karakter | Deskripsi ringkas |
| `callback_data` | 64 byte | Id pendek menjadi peta state |
| `answerCallbackQuery` | ~10 dtk sebelum spinner lengket | Jawab segera, kerja belakangan |
| Inline result per jawaban | 50 + `next_offset` | Paginasi |
| Media group | 2-10 item | Album saja, tidak boleh campur tipe |
| Deep-link `start` | 64 karakter, `A-Za-z0-9_-` | Kode pendek bertanda tangan |
| Webhook | 1 per bot | Hapus sebelum polling |
| `max_connections` | 1-100 | 40 default yang wajar |
| Jawab `pre_checkout_query` | 10 dtk | Jawab sebelum round-trip DB |
| Balasan rate limit | 429 + `retry_after` | Tidur persis selama itu, lalu ulang sekali |

## Perilaku penegakan

- `getUpdates` saat webhook terpasang: `409 Conflict`. Hapus webhook, baru polling.
- Throttle senyap terjadi sebelum 429 pernah muncul. Log cap waktu dan perhatikan celah.
- `retry_after` pada kirim massal = hentikan seluruh antrean, bukan hanya pesan itu.
- `file_id` dari satu bot tidak sah untuk bot lain. Unggah ulang atau bagikan URL sumbernya.
- `chat_id` supergroup `-100...`. Grup yang migrasi berganti id — tangani `migrate_to_chat_id`.
- Menghapus pesan orang lain dan mengedit dibatasi waktu; anggap 48 jam dan simpan yang perlu dikirim ulang.
- `initData` lebih tua dari 24 jam sebaiknya ditolak. Validasi sebelum mempercayai field `user`.
- Webhook tanpa `secret_token` = siapa pun yang menebak path bisa menyuntik update.
- Pergeseran versi Bot API: field baru bisa absen di server lama. Deteksi fitur, jangan berasumsi.

## Yang secara struktural tidak bisa dilakukan bot

- Membaca riwayat pesan.
- Mendaftar anggota grup atau kanal sembarang.
- Melihat trafik grup dengan privacy mode menyala tanpa hak admin.
- Menerima update dari kanal tempat ia tidak berada.
- Melewati 100 command per scope, atau 64 byte callback data.
- Mengirim ke user yang tidak pernah memulai bot, atau yang memblokir (403).
