---
name: messenger-read
description: 'Use when reading the user''s Messenger threads and calls.'
vendor: MuseAI-Skills
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [messenger, chat, meta, companion, call-log, search]
triggers:
  - "baca thread, pesan, atau riwayat panggilan Messenger milik user"
  - "cari pesan Messenger berdasarkan kata kunci, pengirim, atau rentang waktu"
  - "sambungkan atau putuskan Messenger Companion lewat connect-url"
  - "perbaiki baris pesan yang gagal didekripsi di thread Messenger"
metadata:
  hermes:
    category: agent
---

# Messenger

## When to Use
Work with the user's Messenger account: read call.

Use Messenger Companion to work with the user's personal Messenger account.

- Membaca thread dan pesan Messenger milik user.
- Mencari pesan berdasarkan kata kunci, pengirim, atau rentang waktu.
- Mengambil riwayat panggilan audio/video Messenger.
- Bukan untuk: kirim pesan lewat WhatsApp (`whatsapp-cloud-api`), baca DM Instagram (`instagram-messages`), atau Messenger Channel untuk bot (bukan akun pribadi user).

## Alur kerja

1. **Cek koneksi**: `hatch_messenger_cli check`; bila belum tersambung, jalankan `connect-url` dan kirim tautan markdown persis seperti aturan.
2. **Tentukan kebutuhan**: baca thread/pesan, cari kata kunci, atau riwayat panggilan.
3. **Sync dulu** bila kesegaran/kelengkapan penting (`sync --since-days N` hanya memperlebar histori tersedia, tidak menyaring hasil).
4. **Ambil data** dengan batas: `--limit`, `--after`/`--before`, `--cid` setelah conversation ambigu diselesaikan lewat `threads --search`.
5. **Baca hasil JSON**, lalu ringkas ke user: waktu user-local, peserta, isi, tautan/media — tanpa ID mentah.
6. **Tanda tangan waktu**: `message_sent_at` = waktu transport, bukan waktu kejadian yang diceritakan pesan.
7. **Bila ada `(decrypt failed)`/`(no thread key)`**: `repair` sekali, baca ulang; jangan loop.

## Connect or Disconnect Companion

Check first:

```sh
hatch_messenger_cli check
```

If Companion is not connected, run `hatch_messenger_cli connect-url`. When the
response contains `connect_url`, share exactly
`[Connect Messenger](<connect_url>)`, without also pasting the raw URL. Do not
collect secrets or guide the user through manual authentication in chat. After
the user links in Settings, continue with the requested operation.

To disconnect Companion, run `hatch_messenger_cli disconnect-url`. When the
response contains `disconnect_url`, share exactly
`[Disconnect Messenger](<disconnect_url>)`, without also pasting the raw URL.
Disconnecting Companion removes its access to the personal account but does not
affect Messenger Channel. Reconnect later with `connect-url` and the same link
rule.

## Read Messenger Call History

Use `hatch_messenger_cli call-logs` for the latest Messenger audio and video call
history. `--limit` accepts 0 through 50 and defaults server-side to 20. Use
`--since-timestamp <MS>` for an inclusive lower bound and `--to-timestamp <MS>`
for an exclusive upper bound; when both are present, the lower bound must be
less than the upper bound.

Report the annotated time, event, audio/video type, duration, direction, and
missed status without exposing caller, callee, conversation, or message IDs or
raw JSON. An empty result means no Messenger calls were returned for that
bounded query; it does not establish that the user has no native phone call
history or no calls outside the retained Messenger history window.

## Search Messages

```sh
hatch_messenger_cli search "dinner"
hatch_messenger_cli search --sender "Alice"
hatch_messenger_cli search "dinner" --cid '<CONVERSATION_ID>'
```

- Search is literal substring matching over retained data, not semantic search.
  Quote multi-word queries and try alternate terms when useful.
- Resolve an ambiguous conversation with `threads --search` before scoping the
  query. For exhaustive searches, paginate with `--before <oldest_timestamp>`.
- Sync first when freshness or completeness matters.
- Bound date questions with `search --after <ms>` and optionally
  `--before <ms>`. `sync --since-days N` widens available history but does not
  filter search results.
- `message_sent_at` and `last_message_sent_at` are transport times. Never infer
  when an event mentioned inside a message occurred from those timestamps.

## Perintah nyata

```sh
hatch_messenger_cli check
hatch_messenger_cli threads --limit 10
hatch_messenger_cli threads --search "Alice"
hatch_messenger_cli call-logs --limit 20
hatch_messenger_cli sync --since-days 30
```

## Message Text Input

For every send, Marketplace initiation, or edit, pass the body through
`--text-stdin` as the final option and a single-quoted heredoc:

```sh
--text-stdin << 'HATCH_MSG'
exact message text
HATCH_MSG
```

There is no `--text` flag. The quoted delimiter prevents shell expansion and
preserves `$`, quotes, and newlines. Choose a delimiter absent from the body;
never use an unquoted heredoc.

## Repair Unreadable Messages

When rows show `(decrypt failed)` or `(no thread key)`, run:

```sh
hatch_messenger_cli repair
```

Repair is local and non-destructive: it refreshes epoch keys once, retries
already retained ciphertext, leaves rows it still cannot decrypt untouched,
and fetches no messages. Re-read the thread afterward. A later rerun is safe.

These placeholders describe individual rows, not the thread or Companion's
E2EE support. Never claim that encrypted conversations are inaccessible. If it
matters, say only that those particular messages could not be read.

Do not use repair for freshness, missing history, gaps, send failures, or
write-registration cleanup. If it reports unavailable epoch refresh or stale
device state, ask the user to disconnect and reconnect Companion. Do not loop
on a failed repair.

## Jebakan

- `--limit` di call-logs dibatasi 0–50 (default server 20); minta lebih banyak dengan jendela waktu, bukan limit besar.
- `--since-timestamp` inklusif, `--to-timestamp` eksklusif; batas bawah harus < batas atas.
- Search itu substring literal, bukan semantik; `"dinner meeting"` tidak akan cocok dengan "meet for dinner".
- `sync --since-days` tidak memfilter `search`; batasi hasil dengan `--after`/`--before`.
- Hasil kosong ≠ user tidak punya riwayat panggilan native; sebutkan batas jendela retensi.
- `repair` tidak mengambil pesan baru dan tidak memperbaiki pesan yang gagal kirim; jangan dipakai untuk kesegaran.
- Jangan pernah menempel URL mentah `connect_url`/`disconnect_url`; harus berbentuk tautan markdown.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ringkasan akhir tidak memuat caller/callee/conversation/message ID maupun JSON mentah; waktu sudah dalam user-local.

## Detail references
- `references/send-a-message.md` — Send a Message
- `references/read-threads-and-messages.md` — Read Threads and Messages
- `references/edit-or-unsend-an-existing-message.md` — Edit or Unsend an Existing Message
- `references/react-to-a-message.md` — React to a Message
- `references/routing-and-safety.md` — Routing and Safety
- `references/sync-threads-and-messages.md` — Sync Threads and Messages
- `references/tooling.md` — Tooling

## Sumber

- https://www.messenger.com/
- https://www.facebook.com/help/messenger-app
- https://developers.facebook.com/docs/messenger-platform
