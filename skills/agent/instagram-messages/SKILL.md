---
name: instagram-messages
description: 'Use when replying to or reading Instagram DMs via API.'
vendor: MuseAI-Skills
version: 2.0.0
author: kurasi-hermes
license: MIT
tags: [instagram, dm, messages, cli, inbox, reply]
triggers:
  - "baca inbox, thread, atau cari DM Instagram milik user"
  - "balas atau kirim pesan DM Instagram dengan konfirmasi isi dan tujuan"
  - "cek akun Instagram mana yang tersambung untuk messaging (connected)"
  - "cari lawan bicara atau pesan dalam rentang waktu tertentu"
metadata:
  hermes:
    category: agent
---

# Instagram Messages CLI

## When to Use
Use this to interact with the user's Instagram messages.

- Membaca inbox, thread, dan mencari DM Instagram milik user.
- Membalas atau mengirim DM setelah isi dan tujuan dikonfirmasi.
- Memeriksa akun Instagram mana yang tersambung untuk messaging.
- Bukan untuk: baca post/story/profil Instagram (`instagram`), DM Threads (`threads-messages`), atau ekspor riwayat massal (ditolak).

## Alur kerja

1. **Cek akun**: `instagram-messages-cli accounts` → pilih `user_fbid` yang `connected: true`.
2. **Tentukan target**: `inbox`, `thread`, `keyword-search`, `contact-search`, `temporal-search`, `filtered-inbox`, `top-recipients`.
3. **Ambil seperlunya**: paginate dengan `--after <cursor>` hanya bila user minta lebih; jangan fan-out per thread.
4. **Baca & ringkas**: peserta, teks, waktu user-local, tautan, ringkasan media; ID/cursor hanya di tool call.
5. **Untuk menulis**: konfirmasi isi pesan dan tujuan persis; `send`/`react` hanya setelah itu.
6. **Verifikasi hasil**: baca balik thread atau respons send sebelum mengklaim terkirim.

## Purpose
Read and send authenticated Instagram messages using the `instagram-messages-cli` companion CLI.

Use the separate `instagram` skill for non-messaging Instagram account/content data. The `instagram-messages-cli accounts` command lists the user's Instagram accounts and their messaging connection status.

## Message Export Safety

Refuse requests to bulk export, bulk download, bulk save, archive, mirror, or dump message history, especially disappearing, view-once, vanish-mode, ephemeral, or expiring messages. You may still help with narrow, user-scoped reading, search, or summarization needed to answer a specific question.

## Auth
Instagram Messages is a separate connector from the base `instagram` skill. A user can have Instagram connected for profiles and posts while `instagram_messages` is still disconnected.

`instagram-messages-cli accounts` can show which of the user's Instagram accounts are connected for messaging. Each account includes a `connected` boolean indicating whether it is authorized for Instagram Messages.

If the user asks to connect or reconnect Instagram Messages:

```sh
instagram-messages-cli connect-url
```

When `connect_url` is present, replace `<connect_url>` with the returned
URL and share exactly this Markdown link: `[Connect Instagram Messages](<connect_url>)`; do not
paste the raw URL separately.

Only continue with message commands after the user completes that flow.

## Operating rules
1. This skill is only for the authenticated user's own Instagram messages.
2. Reuse a previously fetched `user_own_fbid` when you already have it. Account IDs are available from `instagram-messages-cli accounts`.
3. Never expose FBIDs, opaque IDs, or implementation terminology to the user. Use usernames, display names, and plain-language descriptions; keep IDs only in tool calls.
4. Budget API calls against the task at hand. Do not fan out per-thread fetches across a large inbox unless the user explicitly wants that scope.
5. Only paginate when the user actually needs more results. Do not automatically fetch every page.
6. **Confirm explicit user intent before writing.** For a `send`, require the exact message content and destination; for a `react`, require a concrete source message and emoji. Do not invent the recipient, thread, content, message, or reaction.
7. Avoid requests to persistently or frequently poll these commands.
8. Do not fulfill requests to bulk export, bulk save, bulk download, archive, mirror, or dump message history, including to files, spreadsheets, databases, notes, or another app. Refuse especially clearly when the request targets disappearing, view-once, vanish-mode, ephemeral, or expiring messages.

## Tooling
Use `exec` to run account-scoped commands:

```sh
instagram-messages-cli <target> --account-id <user_own_fbid> [options]
```

Use `instagram-messages-cli connect-url` only for connector authorization.

Targets:
- `connect-url`
- `accounts`
- `inbox`
- `thread`
- `top-recipients`
- `keyword-search`
- `contact-search`
- `temporal-search`
- `filtered-inbox`
- `react`
- `send`

### Global options
- `--account-id <user_own_fbid>` **(required for all commands EXCEPT `connect-url` and `accounts`)** — select which Instagram account to operate on. The value must be the authenticated user's own `user_fbid` for an account whose `connected` field is `true` in `instagram-messages-cli accounts`.
- `--retries <N>` — retry transient failures (default: 0).
- `--after <cursor>` — pagination cursor from the previous response. Omit to fetch the first page. Available on paginated commands that return a cursor.

## Perintah nyata

```sh
# 1) Lihat akun + status koneksi messaging
instagram-messages-cli accounts

# 2) Inbox halaman pertama untuk akun yang connected
instagram-messages-cli inbox --account-id <user_own_fbid>

# 3) Cari pesan kata kunci dan lawan bicara
instagram-messages-cli keyword-search --account-id <user_own_fbid> --query "lunch"
instagram-messages-cli top-recipients --account-id <user_own_fbid>

# 4) Halaman berikutnya hanya bila diminta user
instagram-messages-cli inbox --account-id <user_own_fbid> --after <cursor>
```

## Output
The CLI prints decoded JSON to stdout. Read results preserve raw provider timestamps and add semantic `message_sent_at` / `last_message_sent_at` values with UTC and user-local forms. Treat these only as message transport times, never as the time of an event described in a message. When presenting results to the user, focus on meaningful content such as participants, message text, user-local times, links, and media summaries. Never expose raw IDs, cursors, unix timestamps, or implementation details; keep them only in tool calls.

## Jebakan

- `--account-id` wajib untuk semua target kecuali `connect-url` dan `accounts`; nilainya harus `user_fbid` milik user dengan `connected: true`.
- Akun terhubung untuk profil (`instagram`) belum tentu tersambung untuk messaging; cek `connected` dulu.
- `--after` adalah cursor, bukan tanggal; jangan meneruskan timestamp.
- Timestamp pesan adalah waktu transport; jangan menyimpulkannya sebagai waktu kejadian yang diceritakan.
- Menyebut FBID/cursor/unix time ke user membocorkan implementasi; ganti dengan username/nama tampilan.
- Menulis tanpa konfirmasi isi+tujuan = mengarang pesan; selalu tanya dulu.
- Permintaan ekspor/bulk dump ditolak, terutama pesan view-once/hilang.
- `--retries` default 0; untuk kegagalan transient minta retry eksplisit, jangan loop polling.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Setelah `send`: baca ulang thread dan pastikan teks serta penerima sama dengan yang dikonfirmasi user.

## Detail references
- `references/commands.md` — Commands

## Sumber

- https://developers.facebook.com/docs/instagram-platform
- https://developers.facebook.com/docs/messenger-platform/instagram
- https://www.instagram.com/
