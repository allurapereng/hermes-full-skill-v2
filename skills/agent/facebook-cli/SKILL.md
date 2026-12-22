---
name: facebook-cli
description: 'Use when reading Facebook posts, groups, or Marketplace.'
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Facebook CLI

## When to Use

- Pengguna memberikan URL Facebook (post, foto, video, reel, share link) dan minta isinya dibaca.
- Pengguna minta ringkasan komentar, reaksi, timeline, profil, grup, event, atau Marketplace dari akun Facebook yang terhubung.
- Pengguna menyebut `facebook-cli`, "cek postingan FB", "baca komentar", "cari barang di Marketplace", atau "lihat story/feed".
- Pengguna minta listing Marketplace dibuat/diedit/dipublish/dihapus lewat CLI.
- Bukan untuk: posting ke Instagram/Threads (pakai `instagram`/`threads`), scraping web publik tanpa login, atau tugas yang tidak menyentuh Facebook.

## Pasted links first

If the user pasted a Facebook Marketplace item link or a share link, never
open it with the browser: the browser cannot pass the Facebook login wall.
For an item link, run `facebook-cli marketplace listing details --url
'<pasted link>'`. For a share link, decode it first with `facebook-cli
link-sharing decode-url --url '<pasted link>'`, then follow
`references/marketplace.md` Step 0 for the decoded URL.

## Account Linking

Before running any facebook-cli command, verify the user's Facebook account is connected by running `facebook-cli me`, except for `facebook-cli marketplace search`, `facebook-cli marketplace listing details`, and `facebook-cli marketplace seller-info`. If the command returns account info (name and profile ID), the account is connected — proceed normally. Cache this result for the rest of the conversation; do not re-run the check before every command. If any subsequent command fails with an auth or account error, re-run `facebook-cli me` to recheck account linking status.

If the command fails or returns an error indicating no account is linked, the account is not connected. Get the connect URL by running `facebook-cli connect-url` (it outputs JSON with a `connect_url` field), then tell the user, substituting that URL:

> Your Facebook account is not connected. To connect it, visit [Meta Accounts Center](`connect_url`) and link your Facebook account.

If the user asks to disconnect their Facebook account, run `facebook-cli disconnect-url` (it outputs JSON with a `disconnect_url` field) and direct them to that URL:

> To disconnect your Facebook account, visit [Meta Accounts Center](`disconnect_url`) and remove the linked account.

Always read these URLs from the command output rather than hardcoding them.

## Post IDs and URLs

When using `post read`, `post comments read`, or `post reactions read`, these formats are accepted for `--post-id`:
- `123456789012345` — raw numeric post ID
- `pfbid02...` — PFBID format

Canonical post, photo, video, and reel URLs go directly to `post read --url`.
For share links, call `link-sharing decode-url --url <url>` first, then pass
the nonblank canonical `original_url` intact to the reader. Supply exactly one
of `--url` or `--post-id`. Stop on a null, missing, or blank decoded URL or a
failed read; do not guess IDs or retry a media ID as a post ID. See
[posts.md](references/posts.md) for supported URL patterns and other entities.

## Referensi per area

Satu berkas per area fitur:
[references/friends.md](references/friends.md),
[references/posts.md](references/posts.md),
[references/comments.md](references/comments.md),
[references/reactions.md](references/reactions.md),
[references/marketplace.md](references/marketplace.md),
[references/timeline.md](references/timeline.md),
[references/profile.md](references/profile.md),
[references/story.md](references/story.md),
[references/feed.md](references/feed.md),
[references/groups.md](references/groups.md),
[references/events.md](references/events.md),
[references/saved.md](references/saved.md).

## Alur kerja

1. Cek tautan tempelan: item Marketplace → `listing details --url`; share link → `link-sharing decode-url` dulu. Jangan buka lewat browser.
2. Verifikasi akun: `facebook-cli me` (kecuali tiga subcommand Marketplace publik); cache hasilnya untuk percakapan ini.
3. Baca `references/<area>.md` untuk area yang diminta; jangan menebak flag.
4. Jalankan satu perintah baca; bila berpaginasi, ikuti `paging.cursors.after` sampai habis.
5. Untuk aksi tulis (publish/edit/delete Marketplace, saved), siapkan argumen lengkap dan minta persetujuan pengguna sebelum menjalankan.
6. Ringkas hasil; sertakan `post_url`/ID agar bisa diverifikasi.

## Perintah nyata

```bash
# Status akun (wajib dicek sekali per percakapan)
facebook-cli me

# Baca post dari URL kanonik atau ID
facebook-cli post read --url 'https://www.facebook.com/<user>/posts/<id>'
facebook-cli post read --post-id 123456789012345

# Komentar (berpaginasi) dan reaksi (hanya ringkasan)
facebook-cli post comments read --post-id 123456789012345 --limit 50
facebook-cli post reactions read --post-id 123456789012345

# Share link → URL asli → baca
facebook-cli link-sharing decode-url --url 'https://www.facebook.com/share/p/XXXX/'

# Marketplace
facebook-cli marketplace search --query "sepeda lipat" --out /tmp/fb-market.json
facebook-cli marketplace listing details --url '<item link>'
facebook-cli marketplace seller-info --listing-id <id>
facebook-cli marketplace listing create --title "Sepeda lipat" --price 1500000 \
  --photo /tmp/sepeda.jpg --condition used --category bicycle --latitude -6.2 --longitude 106.8

# Timeline, grup, event, profil, story, feed, saved
facebook-cli timeline fetch
facebook-cli groups posts --group-id <id> --query "jual"
facebook-cli events search --keywords "meetup" --limit 10
facebook-cli profile info
facebook-cli story feed --limit 20
facebook-cli feed newsfeed --limit 20
facebook-cli saved list --type post --limit 20

# URL koneksi (jangan di-hardcode)
facebook-cli connect-url
facebook-cli disconnect-url
```

## Jebakan

- Browser tidak bisa melewati login wall Facebook — selalu pakai CLI untuk link yang ditempel.
- `facebook-cli me` tidak diperlukan untuk `marketplace search`, `listing details`, `seller-info`; jangan buang panggilan.
- `marketplace search --out <file>`: teruskan file ke `shopping.resolve_results`, **jangan** dibaca mentah sebagai jawaban.
- `listing create` hanya LIVE bila foto + condition + category + location lengkap; location berupa `--latitude` dan `--longitude` (tidak ada flag `--location`), kalau tidak jadi DRAFT.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- `post reactions read` hanya mengembalikan ringkasan (`summary.total_count`, `summary.reaction_counts`), bukan daftar orang.
- Share link yang decode-nya null/kosong = berhenti; jangan menebak ID atau memakai media ID sebagai post ID.
- Batasi `--limit`; halaman berikutnya lewat `--after <cursor>`, bukan menebak offset.

## Verifikasi

- Jalankan perintah baca kunci 2×; ID/hasil harus sama.
- Uji satu URL sah dan satu ID palsu; keduanya harus memberi status berbeda (data vs error), bukan sukses palsu.
- Untuk aksi tulis, baca ulang listing dengan `listing details --listing-id` setelah create/edit.
- Klaim selesai hanya setelah keluaran CLI benar-benar diperiksa.

## Detail references
- `references/operating-rules.md` — Operating Rules
- `references/quick-reference.md` — Quick Reference
- `references/composability.md` — Composability

## Sumber

- https://developers.facebook.com/docs/graph-api/reference/post/ — referensi objek Post (isi, komentar, reaksi).
- https://developers.facebook.com/docs/graph-api/overview/ — autentikasi, versi API, dan batas panggilan Graph API.
- https://github.com/win4r/MuseAI-Skills — kumpulan skill Muse asal, termasuk `facebook-cli`.
