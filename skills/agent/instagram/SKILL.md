---
name: instagram
description: 'Use when reading Instagram posts, reels and profiles.'
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Instagram CLI

## When to Use

- Menjawab pertanyaan tentang post, reel, profil, followers, atau insights akun Instagram yang terhubung.
- Menarik daftar post, komentar, likers, story, koleksi tersimpan, atau media yang ditandai.
- Bukan untuk: DM/inbox (pakai `instagram-messages`), pesan Messenger (`messenger-read`), atau akun yang belum dihubungkan tanpa meminta user connect.

## Alur kerja

1. `instagram-cli accounts` → ambil `user_fbid` sendiri; cache untuk sisa percakapan.
2. Bila kosong: `instagram-cli connect-url` → kirim tautan ke user; jangan menebak URL.
3. Pilih target dan jalankan `<target> --account-id <user_fbid> [opsi]`.
4. Paginate memakai `next_cursor` / `page_info.end_cursor` → `--after <cursor>`.
5. Untuk post yang dikutip/tanggalnya ditampilkan, hidrasi dengan `post --id <post_id>`.
6. Tulis (bio, story, simpan) hanya bila user meminta eksplisit; baca balik untuk verifikasi.
7. Sajikan konten yang bermakna; sembunyikan ID internal, cursor, dan timestamp mentah.

## Purpose
Read and manage authenticated Instagram data using the `instagram-cli` companion CLI.

Use the separate `instagram_messages` skill for inbox, thread/message reads, filtered inbox, top recipients, and DM search.

## Questions about a post or reel

For questions about a supplied Instagram post or reel, read [Instagram content questions](references/content-questions.md) with `muse.read` before investigating. Use available post evidence, inspect unresolved visual details, and finish the user's task with the relevant skill. Don't sound more certain than you are: say plainly what you checked, call a guess a guess, and admit what you couldn't verify.

## Account Linking

Before running any other command, verify the user's Instagram account is connected by running `instagram-cli accounts`. If the command returns account info (one or more accounts with `user_fbid`), the account is connected — proceed normally. Cache this result for the rest of the conversation; do not re-run the check before every command. If any subsequent command fails with an auth or account error, re-run `instagram-cli accounts` to recheck account linking status.

If the command fails or returns an empty result indicating no account is linked, the account is not connected. Get the connect URL by running `instagram-cli connect-url` (it outputs JSON with a `connect_url` field), then tell the user, substituting that URL:

> Your Instagram account is not connected. To connect it, visit [Meta Accounts Center](`connect_url`) and link your Instagram account.

If the user asks to disconnect their Instagram account, run `instagram-cli disconnect-url` (it outputs JSON with a `disconnect_url` field) and direct them to that URL:

> To disconnect your Instagram account, visit [Meta Accounts Center](`disconnect_url`) and remove the linked account.

Always read these URLs from the command output rather than hardcoding them.

## Perintah nyata

```bash
instagram-cli accounts
instagram-cli profile --account-id <user_own_fbid>
instagram-cli profile --account-id <user_own_fbid> --username <username>
instagram-cli posts --account-id <user_own_fbid> --limit 12 --post-types POST,REEL
instagram-cli posts --account-id <user_own_fbid> --after <cursor>
instagram-cli post --account-id <user_own_fbid> --id <post_id>
instagram-cli fetch-post-comments --account-id <user_own_fbid> --post-ids <id1>,<id2> --limit 25
instagram-cli saved-posts --account-id <user_own_fbid>
instagram-cli account-insights --account-id <user_own_fbid>
```

## Tooling
Use `exec` to run account-scoped commands:

```sh
instagram-cli <target> --account-id <user_own_fbid> [options]
```

Use `instagram-cli accounts` only to discover available account IDs.

For every write action—including interest updates, publishing, and profile
changes—act only when the user explicitly asks for that change.

Targets:
- `accounts`
- `profile`
- `current-interests`
- `posts`
- `followers`
- `following`
- `close-friends`
- `feed`
- `activity-notifications`
- `user-profile`
- `tagged-posts`
- `post`
- `fetch-post-comments`
- `fetch-post-likers`
- `saved-posts`
- `saved-collections`
- `create-saved-collection`
- `rename-saved-collection`
- `save-post`
- `unsave-post`
- `own-stories`
- `own-stories-archive`
- `stories-tray`
- `story-media`
- `location-search`
- `media-understanding`
- `account-insights`
- `recently-liked-posts`
- `recently-commented-posts`
- `update-interests`
- `post-feed`
- `post-story`
- `set-profile-picture`
- `update-bio`

### Post output

`posts`, `feed`, and `post` return the same compact post collection used by
social search. Read `posts[]` directly; do not guess a provider GraphQL path or
pipe these commands through `jq`:

```json
{
  "format": "social_posts_v1",
  "count": 1,
  "posts": [{
    "rank": 1,
    "post_id": "...",
    "url": "https://www.instagram.com/...",
    "platform": "instagram",
    "created_at": "2026-08-04T19:03:58+00:00",
    "post_created_at": {"utc":"...","user_local":"...","user_timezone":"..."},
    "username": "account",
    "post_caption": "..."
  }],
  "next_cursor": "...",
  "has_next_page": true
}
```

`created_at` remains for compatibility; prefer `post_created_at.user_local`
when presenting a post time. Fields unavailable in the provider response are omitted. A feed item can omit
`url` or `created_at`; for a selected item that will be quoted, dated, or linked,
run `post --id <post_id>` and use the hydrated record. A valid partial response
includes the provider's reason in optional `provider_error`; do not describe it
as a complete page. If required post data is absent, the CLI fails and includes
that reason when the provider supplied one. Without a provider reason, it
reports the schema mismatch rather than returning an empty post list.

### Global options
- `--account-id <user_own_fbid>` **(required for all commands except `accounts`)** — select which Instagram account to operate on. The value must be the authenticated user's own `user_fbid` field from the `accounts` command response — do not use any other user's ID. Always call `accounts` first to obtain this value. If `accounts` returns multiple entries, ask the user which account to use before proceeding.
- `--retries <N>` — retry transient failures (default: 0).
- `--after <cursor>` — pagination cursor from the previous response. Omit to fetch the first page. Available on all paginated commands.

## Output
The CLI prints JSON to stdout. Post reads use the normalized collection above;
other commands retain their provider-specific decoded JSON. When presenting
results to the user, focus on meaningful content (names, text, images/video,
links, captions etc.). Never expose raw IDs, cursors, unix timestamps, internal
metadata, or implementation details; keep them only in tool calls.

## Jebakan

- `--account-id` wajib `user_fbid` milik sendiri dari `accounts`; ID akun lain ditolak atau salah sasaran.
- `accounts` kosong berarti belum terhubung — pakai `connect-url`, jangan hardcode URL.
- Item feed bisa tanpa `url`/`created_at`; hidrasi dengan `post --id` sebelum mengutip atau menautkan.
- `posts[]` parsial bisa disertai `provider_error`; jangan menyebut halaman lengkap.
- Jangan pipe keluaran `posts`/`feed` ke `jq` untuk menebak struktur; baca koleksi `posts[]`.
- Cursor diambil dari respons sebelumnya; mengulang cursor yang sama = halaman berulang.
- Aksi tulis (update-bio, post-story, save, unsave) hanya atas permintaan eksplisit.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/commands.md` — Commands
- `references/operating-rules.md` — Operating rules

## Sumber

- https://developers.facebook.com/docs/instagram-platform — API Instagram platform dan izin akses.
- https://help.instagram.com/ — perilaku akun, story, dan koleksi tersimpan.
- https://www.instagram.com/ — halaman publik untuk mencocokkan post/reel yang dirujuk.
