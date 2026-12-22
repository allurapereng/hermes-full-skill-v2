---
name: outlook-contacts
description: "Use when reading, creating or updating Outlook contacts."
vendor: MuseAI-Skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- outlook
- contacts
- microsoft-graph
- cli
triggers:
- list atau search kontak Outlook
- create/update/delete kontak
- cek status connector Outlook Contacts
dependencies:
- outlook-contacts CLI
- Microsoft Graph contacts connector
metadata:
  hermes:
    category: agent
---

# Outlook Contacts

## When to Use

Gunakan skill ini saat pengguna menyentuh data kontak Outlook.

- Pengguna minta daftar, cari, atau lihat detail satu kontak (`list`, `search`, `get`).
- Pengguna minta membuat kontak baru, mengubah nama/email/telepon, atau menghapus kontak.
- Pengguna bertanya apakah connector Outlook Contacts sudah tersambung atau perlu reconnect.

- Bukan untuk: membaca/mengirim email (`outlook-mail`), jadwal rapat (`outlook-calendar`), atau inbox Threads/Instagram (`threads-messages`); juga bukan untuk mengubah kontak di sistem lain (Google Contacts, CRM).

## Alur kerja

1. Jalankan `outlook-contacts --status`. Bila belum tersambung, tampilkan satu tautan `[Connect Outlook Contacts](<connect_url>)` dari keluaran perintah.
2. Sebelum `create`, cari dulu dengan `search "<nama atau email>"` untuk menghindari duplikat.
3. Ambil `resource_name` persis dari hasil `list`/`search`/`get`; ID Graph bersifat opaque dan case-sensitive.
4. Untuk daftar panjang, ulangi `list` dengan `--page-token` dari `next_page_token` sampai habis.
5. Mutasi (`create`/`update`/`delete`) boleh langsung dari permintaan jelas; baca `ok`, `action`, `resource_name`.
6. Verifikasi hasil mutasi dengan `get "<resource_name>"`, lalu laporkan ringkas tanpa ID mentah.
7. Untuk memutuskan koneksi: `outlook-contacts disconnect`, lalu bagikan `[Disconnect Outlook Contacts](<disconnect_url>)` bila ada.

## Perintah kunci

```bash
outlook-contacts --status
outlook-contacts list --page-size 25
outlook-contacts search "alice smith" --page-size 10
outlook-contacts get "AAMkAD...<resource_name>"
outlook-contacts create --given-name "Alice" --family-name "Smith" \
  --email alice@example.com --phone "+15555554567"
outlook-contacts update "AAMkAD...<resource_name>" --email newalice@example.com
outlook-contacts delete "AAMkAD...<resource_name>"
outlook-contacts disconnect
```

## Purpose

Manage Outlook contacts with a local helper CLI so the prompt stays concise.

## Tooling

Use:

```sh
outlook-contacts <subcommand> [options]
```

Core subcommands:
- `disconnect`
- `list [--page-size 10] [--page-token <token>]`
- `get "AAMkAD..."`
- `search "alice smith" --page-size 10`
- `create --given-name "Alice" --family-name "Smith" --email alice@example.com --phone "+15551234567"`
- `update "AAMkAD..." --given-name "Alice" --email newalice@example.com`
- `delete "AAMkAD..."`

Common option:
- `--timeout-secs N` (default `30`)

Use `--page-size` for result count. `--top`, `--limit`, and `--max-results`
are compatibility aliases only; do not use them in new commands.

JSON output contract:
- `disconnect`: parse `ok`, `action`, `status`, and `disconnect_url`
- `list` / `search`: parse `ok`, `count`, `next_page_token` (when present, pass back as `--page-token`), `total_people`, and `contacts[].resource_name`, `contacts[].display_name`, `contacts[].emails`, `contacts[].phones`
- `get`: parse `ok` and `contact.resource_name`, `contact.display_name`, `contact.emails`, `contact.phones`, `contact.organization`, `contact.title`
- `create` / `update` / `delete`: parse `ok`, `action`, `resource_name`

## Auth

This skill depends on an Outlook connector managed by `outlook-contacts`.

Use:

```sh
outlook-contacts --status
```

Rules:
- For connect or reconnect, replace `<connect_url>` with the returned URL and share exactly this Markdown link: `[Connect Outlook Contacts](<connect_url>)`; do not paste the raw URL separately.
- For disconnect, run `outlook-contacts disconnect`. When `disconnect_url` is present, replace `<disconnect_url>` with the returned URL and share exactly this Markdown link: `[Disconnect Outlook Contacts](<disconnect_url>)`; do not paste the raw URL separately. If absent, say the connector is already disconnected.
- never use a shared connector helper CLI for Outlook Contacts
- do not hand-author token files or guess connector state; rely on `outlook-contacts --status`

## Operating Rules

1. Use `search` for finding contacts by name, email, or phone number.
2. Use `list` for browsing contacts with pagination via `--page-token` (skip value).
3. Contact IDs are opaque Graph strings (for example `AAMkAD...`); use the exact value from `list` or `search`.
4. `create`, `update`, and `delete` may proceed from a clear, unambiguous user request without an additional confirmation.
5. When updating a contact, only the specified fields change; unspecified fields keep their existing values.
6. If the CLI reports an auth error, re-check `outlook-contacts --status` and guide the user through reconnecting.
7. Never print connector secrets or dump raw contact payloads unless the user explicitly asks for them.
8. Never surface raw Graph identifiers (contact ids like `AAMkAD...`) or other internal response fields (change keys, page/skip tokens, raw JSON) in text shown to the user — including in summaries, lists, or per-item annotations. Reuse the ids only internally to chain follow-up commands (rule 3). The sole exceptions are when the user explicitly asks for a raw id or you must show one to troubleshoot a failure.

## Jebakan

- `--top`, `--limit`, `--max-results` hanya alias kompatibilitas; kontrak resmi memakai `--page-size`.
- `search` yang terlalu spesifik bisa mengembalikan 0; coba variasi nama, email, atau nomor telepon.
- ID Graph (`AAMkAD...`) panjang dan case-sensitive; jangan dipotong, di-encode ulang, atau dikarang.
- `update` hanya mengubah field yang disebut; field lain tetap. Jangan kirim field kosong untuk "mengosongkan" tanpa sengaja.
- `disconnect` tanpa `disconnect_url` berarti connector sudah terputus, bukan kegagalan.
- Jangan memakai helper CLI connector bersama (shared connector helper) untuk Outlook Contacts.

## Guardrail

- Jangan pernah mencetak token, secret, atau dump payload kontak mentah kecuali diminta eksplisit untuk troubleshooting.
- Jangan menampilkan ID internal (`resource_name`, change key, page token) di jawaban pengguna; pakai hanya di dalam rantai perintah.
- Jangan menulis file token sendiri atau menebak status connector; selalu baca dari `outlook-contacts --status`.
- Hapus kontak hanya bila pengguna menyebut kontak yang jelas; bila ragu, tampilkan nama/email hasil `search` dan minta konfirmasi.

## Kriteria selesai

- `--status` sudah dicek dan status connector diketahui.
- Setiap mutasi menghasilkan `ok: true` dan dibaca ulang dengan `get`/`search`.
- Untuk `list`/`search`, `count` dan ada/tidaknya `next_page_token` sudah dilaporkan.
- Jawaban pengguna tidak memuat ID mentah atau payload mentah.

## Sumber

- https://learn.microsoft.com/en-us/graph/api/user-list-contacts
- https://learn.microsoft.com/en-us/graph/api/user-post-contacts
- https://learn.microsoft.com/en-us/graph/api/contact-update
- https://learn.microsoft.com/en-us/graph/api/contact-delete
