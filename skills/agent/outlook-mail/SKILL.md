---
name: outlook-mail
description: 'Use when reading or sending Outlook mail via CLI.'
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Outlook Mail

## When to Use

- Ingin membaca, mencari, atau merangkum mailbox Outlook lewat CLI `outlook-mail` (bukan IMAP manual).
- Perlu mengirim, membalas, menandai baca/belum baca, atau memindahkan pesan ke Deleted Items.
- Bukan untuk: kalender/kontak Outlook (pakai `outlook-calendar` / `outlook-contacts`), inbox non-Outlook (pakai `himalaya`), atau drafting email tanpa akses akun.

- Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.

## Purpose
Manage Outlook Mail messages with the `outlook-mail` companion CLI.

## Tooling
Use `exec` to run:

```sh
outlook-mail <subcommand> [options]
```

Core subcommands:
- `disconnect`
- `list [--page-size 10] [--unread] [--page-token 20] [--folder sentitems]`
- `get "<MESSAGE_ID>"`
- `search "<query>" [--folder sentitems] [--page-size 10]`
- `send --to alice@example.com [--to bob@example.com] [--cc charlie@example.com] --subject "Hello" --body "Hi ..." [--attachment /path/to/file.pdf]`
- `reply "<MESSAGE_ID>" --body "Thanks for the update!" [--reply-all]`
- `delete "<MESSAGE_ID>"` (moves the message to Deleted Items; recoverable, not a permanent delete)
- `mark-read "<MESSAGE_ID>"`
- `mark-unread "<MESSAGE_ID>"`

Use `--page-size` for result count. `--top`, `--limit`, and `--max-results`
are compatibility aliases only; do not use them in new commands. Use
`get "<MESSAGE_ID>"` for a single message; `read`, `get --id`, and
`search --query` are compatibility forms only.

JSON output contract:
- `disconnect`: parse `ok`, `action`, `status`, and `disconnect_url`
- `list` / `search`: parse `ok`, `count`, `next_page_token` (when present, pass back as `--page-token`), `total_messages`, `retrieved_at`, and `messages[]` with `id`, `subject`, `from`, `to`, `date`, `message_received_at`, `preview`, `is_read`, and `has_attachments`
- `get`: parse `ok`, `retrieved_at`, and `message` with `id`, `subject`, `from`, `to`, `cc`, `date`, `message_received_at`, `body`, `body_type`, `is_read`, and `has_attachments`
- `send`: parse `ok` and `action`
- `reply`: parse `ok`, `action`, and `message_id`
- `delete`: parse `ok`, `action` (`trashed`), and `message_id`; the moved message gets a **new** id, so `message_id` is not the id you passed in — use the returned one for any follow-up command
- `mark-read` / `mark-unread`: parse `ok`, `action`, and `message_id`

## Alur Kerja

1. `outlook-mail --status` → pastikan terhubung; bila belum, bagikan link `[Connect Outlook Mail](<connect_url>)`.
2. Pilih `search "query"` untuk target spesifik, `list` untuk browsing.
3. Ambil body hanya bila perlu dengan `get "<MESSAGE_ID>"`.
4. Sebelum `send`/`reply`, konfirmasi penerima, subjek, dan isi di thread saat ini.
5. Jalankan aksi, parse JSON, dan laporkan hasil tanpa membocorkan ID internal.

## Perintah Nyata

```sh
# status koneksi dulu
outlook-mail --status

# baris perintah praktis
outlook-mail list --page-size 10 --unread | jq '{count, total: .total_messages, items: [.messages[] | {subject, from, received: .message_received_at.user_local, is_read}]}'

outlook-mail search "invoice" --folder sentitems --page-size 5 \
  | jq -r '.messages[] | [.subject, .from, .date] | @tsv'

outlook-mail get "<MESSAGE_ID>" | jq -r '.message.body'

outlook-mail send --to alice@example.com --subject "Laporan" --body "Terlampir." \
  --attachment /tmp/laporan.pdf

outlook-mail reply "<MESSAGE_ID>" --body "Terima kasih, sudah saya cek."
outlook-mail delete "<MESSAGE_ID>"
```

## Auth
Use `outlook-mail --status` for connector state and link management. The binary handles its callback target internally.

- If the user wants to connect or reconnect, replace `<connect_url>` with the returned URL and share exactly this Markdown link: `[Connect Outlook Mail](<connect_url>)`; do not paste the raw URL separately.
- If the user wants to disconnect, run `outlook-mail disconnect`. When `disconnect_url` is present, replace `<disconnect_url>` with the returned URL and share exactly this Markdown link: `[Disconnect Outlook Mail](<disconnect_url>)`; do not paste the raw URL separately. Otherwise say it is already disconnected.
- Keep status and linking inside `outlook-mail --status`; do not use a shared connector helper CLI.
- Never print tokens, cookies, or connector secrets.

## Operating Rules
1. Use `search` for targeted lookup, `list` for browsing, and `get` only when you need the full body of a specific message.
2. Message IDs are opaque Graph values. Reuse the exact `id` returned by `list` or `search`.
3. Before `send`, confirm recipients, subject, and body in the current thread.
4. Before `reply`, confirm the reply body and whether the user wants `--reply-all`. Use `--reply-all` only when the user explicitly wants everyone included.
5. `delete`, `mark-read`, and `mark-unread` may proceed from a clear user request without an additional confirmation. `delete` moves the message to the Deleted Items folder, where the user can still recover it; tell the user that, and do not describe it as permanent or unrecoverable.
6. For mailbox-summary requests, exclude likely spam, phishing, or irrelevant bulk promotions by default unless the user explicitly asks for junk or spam, and briefly note filtering if you used it.
7. If the CLI reports an auth failure or disconnected state, stop and route the user through the `--status` connect flow before retrying.
8. Never surface raw Graph identifiers (message ids, conversation ids) or other internal response fields (change keys, `@odata` fields, page/skip tokens, raw JSON) in text shown to the user — including in summaries, lists, or per-item annotations. Reuse the ids only internally to chain follow-up commands (rule 2). The sole exceptions are when the user explicitly asks for a raw id or you must show one to troubleshoot a failure.
9. The compatibility `date` field is Outlook's message-received time. Prefer `message_received_at.user_local` when presenting it. It is not the time of an event described inside the email; never infer a delivery, payment, trip, meeting, or other event time from it.

## Jebakan

- ID pesan berubah setelah `delete` (pesan pindah folder → id baru dari `message_id`); id lama tidak bisa dipakai lagi.
- `delete` = pindah ke Deleted Items, bukan hapus permanen; jangan sebut "unrecoverable".
- Pagination: pakai `--page-token` dari `next_page_token`; `--top/--limit/--max-results` hanya alias lama.
- `--reply-all` hanya bila diminta eksplisit; default balas pengirim saja.
- Jangan pernah menempel URL connect/disconnect mentah; bagikan sebagai Markdown link.
- `date` = waktu diterima, bukan waktu kejadian di dalam email.
- Jangan tampilkan ID Graph, `@odata`, change key, atau token di output pengguna.
- Ringkasan mailbox default mengecualikan spam/promosi massal; sebutkan filternya.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Setelah `send`/`reply`, cek `ok: true` dan `action`; setelah `delete`, cek `action == "trashed"`.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://learn.microsoft.com/graph/api/resources/mail-api-overview
- https://learn.microsoft.com/graph/api/user-list-messages
- https://learn.microsoft.com/graph/api/message-list-attachments
- https://learn.microsoft.com/graph/api/user-sendmail
