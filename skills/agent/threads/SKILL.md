---
name: threads
description: "Use when reading or publishing on a Threads account."
vendor: MuseAI-Skills
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- threads
- meta
- cli
- social
triggers:
- baca profil/feed/insight Threads
- cari post atau komentar Threads
- publish-post / dear-algo-whisper
dependencies:
- threads-cli
- Threads account terhubung
metadata:
  hermes:
    category: agent
---

# Threads CLI

## When to Use

Gunakan skill ini untuk akun Threads pada `threads-cli`.

- Pengguna minta profil, feed (`for_you`/`following`), post yang disukai/disimpan, follower, atau following.
- Pengguna minta pencarian kata kunci, tren, komentar, atau insight akun/post.
- Pengguna secara eksplisit minta menerbitkan post/balasan atau mengatur `dear-algo-whisper`.

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.

## Alur kerja

1. Jalankan `threads-cli accounts` sekali di awal percakapan; simpan `id` numerik.
2. Bila ada lebih dari satu akun, tanya pengguna mana yang dipakai. Jangan menurunkan `--account-id` dari handle atau URL.
3. Pilih target: `profile`, `feed --variant for_you`, `search --query`, `insights-overview`, `fetch-post-comments`, dst.
4. Jalankan dengan `--account-id <id>`; untuk kegagalan transient tambahkan `--retries <N>` (kecuali `publish-post`/`dear-algo-whisper`).
5. Baca JSON apa adanya; untuk `feed`/`post` jangan menyusun ulang field yang dihilangkan; `provider_error` adalah error.
6. Tulis hanya setelah konfirmasi eksplisit; `publish-post` satu panggilan, tanpa retry.
7. Verifikasi dengan `post --post-id` atau `fetch-post-comments`; cek jumlah dan isi.

## Perintah kunci

```bash
threads-cli accounts
threads-cli profile --account-id 1234567890
threads-cli feed --account-id 1234567890 --variant for_you
threads-cli search --account-id 1234567890 --query "AI news"
threads-cli post-insights --account-id 1234567890 --post-id 3856993780407305605
threads-cli insights-overview --account-id 1234567890 \
  --start-date 2026-03-01 --end-date 2026-03-20
threads-cli fetch-post-comments --account-id 1234567890 --post-id 3856993780407305605
threads-cli publish-post --account-id 1234567890 --text "Hello Threads"
```

## Purpose

Read and manage authenticated Threads data using the `threads-cli` companion
CLI. Reads, `dear-algo-whisper`, and approved `publish-post` invocations are
available wherever the Threads skill is supported.

Use the separate `threads_messages` skill for Threads inboxes and message threads.

## Account Linking

Before running any other command, verify the user's Threads account is connected by running `threads-cli accounts`. If the command returns account info (one or more accounts with `id`), the account is connected — proceed normally. Cache this result for the rest of the conversation; do not re-run the check before every command. If any subsequent command fails with an auth or account error, re-run `threads-cli accounts` to recheck account linking status.

If the command fails or returns an empty result indicating no account is linked, the account is not connected. Get the connect URL by running `threads-cli connect-url` (it outputs JSON with a `connect_url` field), then tell the user, substituting that URL:

> Your Threads account is not connected. To connect it, visit [Meta Accounts Center](`connect_url`) and link your Threads account.

If the user asks to disconnect their Threads account, run `threads-cli disconnect-url` (it outputs JSON with a `disconnect_url` field) and direct them to that URL:

> To disconnect your Threads account, visit [Meta Accounts Center](`disconnect_url`) and remove the linked account.

Always read these URLs from the command output rather than hardcoding them.

## Tooling

Use `exec` to run:

```sh
threads-cli <target> [options]
```

Targets:
- `accounts`
- `profile`
- `activity-feed`
- `liked-media`
- `saved-posts`
- `insights-overview`
- `post-insights`
- `top-posts`
- `user-profile`
- `profile-threads`
- `profile-replies`
- `profile-media`
- `followers`
- `following`
- `post`
- `fetch-post-comments` (alias: `comments`)
- `fetch-post-likers` (alias: `likers`)
- `feedback-hub-overview`
- `feedback-hub-tab`
- `trends`
- `search`
- `feed`
- `publish-post` (hidden; explicit confirmation required)
- `dear-algo-whisper`

### Post output

`feed` and `post` use the same compact `social_posts_v1` presentation as
`instagram-cli`. Use the filtered result as authoritative; do not reconstruct
omitted fields. An explicit error-only post row is omitted and its message is
surfaced as `provider_error`.

### Global options
- `--account-id <threads_account_id>` **(required for all commands except `accounts`)** — select which Threads account to operate on. The value must be the authenticated user's own `id` field from the `accounts` response. Always call `accounts` first. If it returns multiple entries, ask the user which account to use.
- `--retries <N>` — retry transient failures (default: 0). This is not
  supported for `dear-algo-whisper` or `publish-post`, because a
  retry could duplicate a mutation.

## Output

The CLI prints decoded JSON to stdout. `publish-post` prints exactly
`{"post_id":"<string>"}`. Treat the value as a machine-only workflow handle
and never repeat it in user-facing prose or an approval preview.

## Detail references

- `references/commands.md` — Commands
- `references/operating-rules.md` — Operating rules

## Jebakan

- `--account-id` wajib untuk semua target kecuali `accounts`, dan harus `id` milik akun sendiri.
- `--retries` tidak didukung `dear-algo-whisper` atau `publish-post` karena bisa menduplikasi mutasi.
- `publish-post` mencetak `{"post_id":"..."}`; jangan pernah mengulang nilai itu di prosa atau pratinjau persetujuan.
- Jangan merekonstruksi field `social_posts_v1` yang dihilangkan; hasil terfilter adalah sumber kebenaran.
- Jangan meng-hardcode URL connect/disconnect; ambil dari `connect-url`/`disconnect-url`.
- Error auth/akun: jalankan ulang `threads-cli accounts` sebelum menyimpulkan apa pun.

## Guardrail

- Jangan menerbitkan post, balasan, atau carousel tanpa persetujuan eksplisit pengguna; penolakan mengakhiri aksi.
- Jangan memakai transport retry untuk mutasi; kegagalan anak/induk bersifat terminal dan ambigu.
- Jangan menampilkan `post_id` atau token internal ke pengguna.
- Jangan mengubah akun target di tengah alur; satu percakapan satu `--account-id` kecuali pengguna meminta ganti.
- Jangan menyalin media dari luar workspace ke jalur `/tmp` untuk publish.

## Kriteria selesai

- `accounts` mengembalikan akun yang dipakai dan `--account-id` cocok.
- Setiap target mengembalikan JSON valid; error `provider_error` disebut bila ada.
- Mutasi hanya terjadi setelah konfirmasi dan hasilnya diverifikasi lewat `post`/`fetch-post-comments`.
- Tidak ada ID post mentah di prosa jawaban.

## Sumber

- https://developers.facebook.com/docs/threads
- https://developers.facebook.com/docs/threads/posts
- https://developers.facebook.com/docs/threads/insights
- `references/commands.md` dan `references/operating-rules.md`
