---
name: outlook-calendar
description: "Use when reading or editing Outlook Calendar events."
vendor: MuseAI-Skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
  - outlook
  - calendar
  - graph
  - events
triggers:
  - lihat, buat, ubah, atau hapus event Outlook Calendar
  - cek ketersediaan/agenda rentang tanggal
  - perlu page-token atau timezone IANA untuk event
dependencies:
  - outlook-calendar CLI
  - Outlook connector
metadata:
  hermes:
    category: agent
---

# Outlook Calendar

## When to Use
View, create, update, and delete events in the user's Outlook calendar.

- "apa agenda saya minggu ini?" — `list --time-min/--time-max`.
- "buat meeting dengan budi@… besok 10:00 WIB" — `create` + timezone IANA.
- "geser event X ke jam 14:00" atau "hapus event X".
- "cari event berjudul …" — `list --query`.

Bukan untuk: email/contacts/inbox (pakai `outlook-mail`/`outlook-contacts`), atau Google Calendar (pakai skill calendar terkait); bukan untuk mengubah attendee event yang sudah ada.

## Alur kerja

1. Cek status: `outlook-calendar --status`. Bila belum terhubung, bagikan `connect_url` sebagai link Markdown dan tunggu user, lalu ulangi status.
2. Untuk pertanyaan rentang tanggal atau butuh event id: `list --page-size N --time-min <RFC3339> --time-max <RFC3339>`; pakai `--query` untuk mencari judul.
3. Ambil detail dengan `get "<event_id>"`; gunakan id persis dari output.
4. Buat event: `create` dengan `--summary`, `--start`, `--end`, `--timezone` IANA, `--attendee` bila perlu; konfirmasi dulu bila mengirim undangan.
5. Ubah: `update "<event_id>"`; sertakan `--timezone` tiap kali start/end berubah. Jangan pakai `--attendee` pada update.
6. Hapus: `delete "<event_id>"` setelah permintaan jelas; parse `ok`, `action`, `event_id`.
7. Baca balik hasil (`get`/`list`) untuk memastikan perubahan tersimpan.

```bash
outlook-calendar --status
outlook-calendar list --page-size 10 --time-min 2026-12-21T00:00:00Z --time-max 2026-12-28T00:00:00Z
outlook-calendar create --summary "Sync" --start "2026-12-22T10:00:00+07:00" --end "2026-12-22T11:00:00+07:00" --timezone "Asia/Jakarta"
outlook-calendar update "<event_id>" --start "2026-12-22T14:00:00+07:00" --end "2026-12-22T15:00:00+07:00" --timezone "Asia/Jakarta"
outlook-calendar delete "<event_id>"
```

## Purpose
Manage Outlook Calendar events with the `outlook-calendar` companion CLI.

## Tooling
Use `exec` to run the installed CLI directly from `PATH`.

```sh
outlook-calendar --status
outlook-calendar disconnect
outlook-calendar list --page-size 10 [--time-min <RFC3339>] [--time-max <RFC3339>] [--query <text>] [--page-token <token>]
outlook-calendar get "<event_id>"
outlook-calendar create --summary "<title>" --start "<RFC3339-or-date>" --end "<RFC3339-or-date>" --timezone "<iana_tz>" [--attendee <email>] [--location <text>] [--description <text>] [--all-day]
outlook-calendar update "<event_id>" [--summary <title>] [--start <RFC3339>] [--end <RFC3339>] [--timezone <iana_tz>] [--location <text>] [--description <text>]
outlook-calendar delete "<event_id>"
```

For `list`, use `--page-size` for result count. `--top`, `--limit`, and
`--max-results` are compatibility aliases only; do not use them in new
commands. `list` uses `--time-min` / `--time-max` for time bounds. `--start`
and `--end` are canonical only for `create` / `update`; `list` accepts them
only as compatibility aliases.

JSON output contract:
- `disconnect`: parse `ok`, `action`, `status`, and `disconnect_url`.
- `list`: parse `ok`, `count`, `next_page_token` (when present, pass back as `--page-token`), `retrieved_at`, and `events[]` with fields such as `id`, `summary`, `description`, `start`, `end`, `event_starts_at`, `event_ends_at`, `location`, `is_all_day`, and `attendees`.
- `get`: parse `ok`, `retrieved_at`, and `event`.
- `create` / `update`: parse `ok`, `action`, `event_id`, and `web_link`.
- `delete`: parse `ok`, `action`, and `event_id`.

## Auth
This skill uses the CLI-managed Outlook connector. Do not hand-write auth files.

First-use or reconnect flow:
1. Run `outlook-calendar --status`.
2. If the response includes `connect_url`, replace `<connect_url>` with the returned URL and share exactly this Markdown link: `[Connect Outlook Calendar](<connect_url>)`; do not paste the raw URL separately. Wait for the user to finish linking.
3. Re-run the same status command before continuing.
4. If the response includes `disconnect_url`, the account is already connected.

For disconnect requests, run `outlook-calendar disconnect`. When `disconnect_url` is present, replace `<disconnect_url>` with the returned URL and share exactly this Markdown link: `[Disconnect Outlook Calendar](<disconnect_url>)`; do not paste the raw URL separately. If it is absent, say the account is already disconnected.

## Operating Rules
1. Use `list` first when you need an event ID or when the user asks about a date range.
2. All timed values must be RFC3339 / ISO 8601. Use date-only values only with `--all-day`.
3. Always supply a valid IANA timezone on `create`, and on `update` whenever start or end times change.
4. Confirm with the user before creating an event that sends invitations.
5. Private event updates may proceed from a clear user request. The helper reads
   the current event before updating it; organizer-owned meetings with attendees
   require confirmation because Outlook sends meeting-update email.
6. The current helper does not support attendee changes on `update`. If the user asks to add or remove invitees on an existing event, explain that limitation instead of emitting an unsupported `--attendee` flag.
7. `delete` may proceed from a clear, unambiguous user request without an additional confirmation.
8. Event IDs are opaque Graph values. Reuse the exact `id` returned by `list` or `get`.
9. Never use the shared connector helper CLI for Outlook Calendar; status and linking must go through `outlook-calendar --status`.
10. Never surface raw Graph identifiers (event ids, calendar ids) or other internal response fields (change keys, page/skip tokens, raw JSON) in text shown to the user — including in summaries, lists, or per-item annotations. Reuse the ids only internally to chain follow-up commands (rule 8). The sole exceptions are when the user explicitly asks for a raw id or you must show one to troubleshoot a failure.
11. For timed events, prefer `event_starts_at.user_local` and `event_ends_at.user_local`; the raw Graph fields remain for compatibility. All-day values are calendar dates, not instants, and must not be timezone-shifted.

## Jebakan

- **Alias kompatibilitas bukan API baru**: `--top`, `--limit`, `--max-results` hanya alias; `list` memakai `--time-min/--time-max`; `--start/--end` hanya kanonik untuk `create/update`.
- **`--timezone` wajib** pada `create`, dan pada `update` bila start/end berubah; tanpa IANA timezone hasil bergeser.
- **All-day bukan instant**: nilai date-only hanya dengan `--all-day`; jangan timezone-shift.
- **Attendee tidak bisa diubah lewat `update`**; jelaskan batas ini, jangan kirim flag yang tidak didukung.
- **Event id opaque**: jangan mengubah/menebak; pakai id persis dari `list`/`get`.
- **Page token** harus dipakai ulang sebagai `--page-token` sampai habis.
- **Jangan tampilkan id mentah/page token** ke user (kecuali troubleshooting yang diminta).
- **Konfirmasi sebelum undangan** karena Outlook mengirim email meeting-update.
- **Jangan pakai connector helper bersama** untuk kalender; status/link lewat `outlook-calendar --status`.
- **`disconnect_url` yang ada berarti akun sudah terhubung** — jangan tampilkan sebagai ajakan putus.

## Guardrail

- Jangan menulis berkas auth manual; auth hanya lewat CLI.
- Jangan memakai `--attendee` pada `update`.
- Jangan menghapus event tanpa permintaan yang jelas dan event id yang cocok.
- Jangan menyebarkan raw Graph identifier di teks user.
- Jangan mengklaim event tersimpan sebelum `get`/`list` membaca balik.

## Kriteria selesai

- [ ] `--status` diperiksa; link connect/disconnect dibagikan sebagai Markdown.
- [ ] Event id berasal dari `list`/`get`.
- [ ] `--timezone` IANA disertakan pada create/update yang relevan.
- [ ] Hasil `create/update/delete` di-parse (`ok`, `action`, `event_id`) dan dibaca balik.
- [ ] Waktu yang ditampilkan memakai `event_starts_at.user_local`/`event_ends_at.user_local`.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- `https://learn.microsoft.com/en-us/graph/api/resources/calendar?view=graph-rest-1.0` — resource calendar Microsoft Graph.
- `https://learn.microsoft.com/en-us/graph/api/user-list-events?view=graph-rest-1.0` — daftar event dan parameter rentang waktu.
- `https://learn.microsoft.com/en-us/graph/api/user-post-events?view=graph-rest-1.0` — membuat event (start/end, timezone, attendee).
- `https://learn.microsoft.com/en-us/graph/api/event-update?view=graph-rest-1.0` — memperbarui event dan batasannya.
