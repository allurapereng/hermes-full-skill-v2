---
name: threads-messages
description: "Use when reading or replying to Threads DMs."
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Threads Messages CLI

## Pemicu (When to Use)

- User minta baca inbox / pesan belum dibaca / satu thread DM Threads.
- User minta balas atau kirim DM Threads (wajib konfirmasi eksplisit sebelum `send`).
- Konektor `threads_messages` belum tersambung -> perlu `connect-url`.
- Perlu `thread_fbid` atau id akun yang benar sebelum memanggil thread/inbox.

**Bukan untuk:** feed, post, profil, atau data konten Threads non-pesan -> `threads`; ekspor/dump/arsip massal riwayat pesan ditolak (aturan bagian Message Export Safety tetap berlaku).

## Alur kerja

1. Ambil id akun: `threads-cli accounts` (jangan menebak; `--account-id` wajib untuk semua perintah kecuali `connect-url`).
2. Kalau konektor belum tersambung: `threads-messages-cli connect-url`, kirim tautan berlabel, tunggu user selesai.
3. Baca halaman pertama `inbox --account-id ... --first 20 --message-count 3`; tambah `--after <cursor>` hanya bila perlu.
4. Ambil isi thread dengan `thread --thread-fbid <thread_fbid>` memakai nilai dari inbox apa adanya.
5. Sajikan peserta, teks, waktu lokal, tautan, ringkasan media; sembunyikan ID mentah/kursor/timestamp unix.
6. Untuk `send`: pastikan niat eksplisit, tujuan persis, teks persis, dan target balasan; minta persetujuan; baru jalankan sekali tanpa retry.

## Perintah nyata

```sh
threads-cli accounts
threads-messages-cli connect-url
threads-messages-cli inbox --account-id <account_id> --first 20 --message-count 3
threads-messages-cli inbox --account-id <account_id> --after <cursor>
threads-messages-cli thread --account-id <account_id> --thread-fbid <thread_fbid> --first 20
threads-messages-cli thread --account-id <account_id> --thread-fbid <thread_fbid> --after <cursor>
threads-messages-cli send --account-id <account_fbid> --thread-fbid <thread_fbid> --text "Halo"
threads-messages-cli send --account-id <account_fbid> --thread-fbid <thread_fbid> --text "Balasan" --reply-to-message-id '<opaque_message_id>'
```

## Jebakan

- `--account-id` bukan milik user -> ditolak; ambil ulang dari `threads-cli accounts`, jangan pakai id dari inbox orang lain.
- Retry pada `send` -> ditolak dan berisiko kirim ganda; `--retries` tidak didukung untuk `send`, kegagalan terminal.
- Menganggap `message_id` sebagai FBID -> salah; ID itu opaque, teruskan apa adanya.
- Mengirim tanpa persetujuan eksplisit (tujuan + isi + reply target) -> jangan; hentikan bila user menolak.
- Menarik semua halaman inbox tanpa diminta -> boros kuota; paginate hanya saat perlu.
- Mengganti penerima dengan username atau menebak `thread_fbid` -> terlarang; hanya FBID desimal kanonik.

## Purpose
Read and send authenticated Threads messages using the `threads-messages-cli`
companion CLI. Reads and explicitly approved `send` invocations are available
wherever the Threads Messages skill is supported.

Use the separate `threads` skill for non-messaging Threads account/content data. If you do not already know the user's Threads account `id`, get it from `threads-cli accounts` first and then return to this skill for the messages flow.

## Message Export Safety

Refuse requests to bulk export, bulk download, bulk save, archive, mirror, or dump message history, especially disappearing, view-once, vanish-mode, ephemeral, or expiring messages. You may still help with narrow, user-scoped reading or summarization needed to answer a specific question.

## Auth
Threads Messages is a separate connector from the base `threads` skill. A user can have Threads connected for feed/content while `threads_messages` is still disconnected.

If the user asks to connect or reconnect Threads Messages:

```sh
threads-messages-cli connect-url
```

Share the returned `connect_url` as this labeled markdown link:

`[Connect Threads Messages](<connect_url>)`

Only continue with inbox/thread commands after the user completes that flow.

## Tooling
Use `exec` to run:

```sh
threads-messages-cli <target> [options]
```

Targets:
- `connect-url`
- `inbox`
- `thread`
- `send` (hidden; explicit confirmation required)

### Global options
- `--account-id <threads_account_id>` **(required for all commands EXCEPT `connect-url`)** - select which Threads account to operate on. The value must be the authenticated user's own `id` from `threads-cli accounts`.
- `--retries <N>` - retry transient failures (default: 0). This is not
  supported for `send`, because message sends are non-idempotent.

The `inbox` and `thread` commands also accept `--after <cursor>` using the
pagination cursor from the previous response. Omit it to fetch the first page.

## Operating rules
1. This skill is only for the authenticated user's own Threads messages.
2. Reuse a previously fetched Threads account `id` when you already have it. If you do not, fetch it via `threads-cli accounts` before using this CLI.
3. Budget API calls against the task at hand. Do not fan out per-thread fetches across a large inbox unless the user explicitly wants that scope.
4. Only paginate when the user actually needs more results. Do not automatically fetch every page.
5. Avoid requests to persistently or frequently poll these commands.
6. Treat U18 enforcement and filtered results as authoritative. Do not reconstruct omitted fields or use alternate access paths to bypass them.
7. Do not fulfill requests to bulk export, bulk save, bulk download, archive, mirror, or dump message history, including to files, spreadsheets, databases, notes, or another app. Refuse especially clearly when the request targets disappearing, view-once, vanish-mode, ephemeral, or expiring messages.
8. For `send`, require explicit user intent, the exact destination, all exact
   content, and any exact reply target before invoking the separately approved
   write.
9. Treat recipient-type and multi-recipient group eligibility failures as
   authoritative. Do not derive a fallback or reroute a rejected send.

## Output
The CLI prints decoded JSON to stdout. Read results preserve raw provider timestamps and add semantic `message_sent_at` / `last_message_sent_at` values with UTC and user-local forms. Treat these only as message transport times, never as the time of an event described in a message. `send` public stdout contains exactly `message_id` and integer JSON `timestamp_ms`; the message ID is opaque and must not be parsed as an FBID. When presenting results to the user, focus on meaningful content such as participants, message text, user-local times, links, and media summaries, and avoid exposing raw IDs, cursors, unix timestamps, or implementation details unless the user explicitly needs them for a follow-up command.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/commands.md` — Commands

## Sumber

- https://developers.facebook.com/docs/threads — dokumentasi resmi Threads API
- https://developers.facebook.com/docs/threads/overview — ikhtisar platform dan izin
- https://developers.facebook.com/docs/threads/reference — rujukan endpoint
