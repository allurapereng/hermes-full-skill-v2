---
name: generate-podcast
description: "Use when composing and publishing podcast audio episodes."
vendor: MuseAI-Skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# Generate Podcast

## Pemicu

- Pengguna minta podcast, audio briefing, ringkasan bersuara, atau episode berulang.
- Perlu publikasi ke feed + link langganan, cover art, atau katalog episode (`manifest read`).
- Pengguna ingin memutar/meninjau episode lama yang sudah dibuat.

**Bukan untuk:** TTS satu kalimat/potongan pendek (`tts`); transkripsi rekaman (`audio-transcriber`); video/Short (`shorts-money-maker`); pembuatan musik.

## When to Use
Compose and deliver audio content: a podcast episode,.


## Purpose
Generate audio content — podcasts, audio briefings, narrated summaries, or any spoken audio. Use this skill for all generated audio, not just podcasts. The `podcast-helper` script handles synthesis, catalog management, cover art generation, and publishing.

## Feed Organization

**Always use a single feed** unless the user explicitly asks for a separate one. Before publishing, run `podcast-helper manifest read`. `feeds` lists every feed on this VM and `feed` is whichever was published to most recently; if either has a non-empty `feed_url`, reuse that feed's `feed_title` exactly.

When the user does keep more than one show, the title is what picks the feed: publishing with a `--feed-title` that matches an existing feed adds to it, and any other title creates a new one. So reuse a title character for character when adding to a show, and never reuse one for a different show.

On the first publish (no `feed_url` in the podcast catalog yet — a `feed` object that only carries a `spotify_show_url` still counts as no RSS feed), choose a personal feed title based on the user's Muse name — e.g. "Today with Alex", "News with Alex".

## Cover Art

Cover art is handled automatically by `podcast-helper` during generation. You control it with two flags:

- **`--cover-prompt`** — a short description of the episode theme (e.g. "morning news briefing, sunrise and cityscape"). podcast-helper shells out to `media-generation` to create a square icon-style image. Always provide this.
- **`--series-id`** — groups episodes that share the same cover art. Use the cron job ID for recurring episodes. Without this, each episode gets unique art.

**How artwork flows:**

| Scenario | Behavior |
|----------|----------|
| One-off episode | Unique cover generated per episode from `--cover-prompt` |
| Recurring/cron episode | First episode generates cover; subsequent episodes with same `--series-id` reuse it |
| Published episode | That feed's episode covers unified to its cover image |

**Fallback** when no `--cover-prompt` is provided: the bundled default cover
(`/opt/hatch/skills/generate_podcast/default-cover.jpg`). The user's avatar is
also tried first, but an avatar cover cannot currently be published — one more
reason to always pass `--cover-prompt` on an episode headed for a feed.

You do NOT need to call `media.generate_image` yourself for cover art — `podcast-helper` handles it internally.

`--cover-image` is not available right now: publishing takes only generated cover art or the bundled default. The flag is still accepted so it can be reconnected later, but an episode published with it fails, so do not use it.

## Scheduling
When a user asks for a recurring podcast, audio briefing, or scheduled audio content:

1. **Generate a first episode now** — don't just set up the cron and leave them with nothing to listen to. Generate and deliver the first episode immediately so the user has something right away.
2. **Ask about publishing** — offer to publish to a podcast feed so they can subscribe and listen in their preferred podcast app. If they agree, publish the first episode and present subscription links.
3. **Then create the cron job** — set up the recurring schedule.

For recurring podcasts, create a cron job using the `cron` tool. **Always set `timeout_secs: 1800`**.

Example `cron` tool call:
```json
{
  "action": "add",
  "file_name": "daily-podcast__daily@13:00:00.md",
  "id": "daily-podcast",
  "enabled": true,
  "mode": "task",
  "timeout_secs": 1800,
  "schedule": {
    "kind": "daily",
    "timezone": "UTC",
    "time": "13:00:00"
  },
  "body": "Generate a new podcast episode on <topic>. Follow the generate_podcast skill workflow. Keep the same cast every episode: hosts Alex (--speaker Alex=avocado_v2:MAI_01) and Jordan (--speaker Jordan=avocado_v2:MAI_03). Use --series-id daily-podcast and --cover-prompt '<topic description>' when calling podcast-helper generate. Before choosing today's angle, run podcast-helper manifest read and review each recent episode's topics field to avoid repeating what was already covered. Write a short topics summary to /tmp/topics.md and pass it with --topics-file so future episodes can dedup against it. Publish to the feed after generating."
}
```

Keep cron task descriptions concrete — include the topic angle, the fixed cast (host names and their voice ids, so every episode uses the same hosts and voices), `--series-id` matching the cron ID, and explicit instructions to research live results at generation time.

## Utility Commands

For edge cases and manual operations, `podcast-helper` exposes sub-commands:

- `podcast-helper manifest read` — print the current podcast catalog
- `podcast-helper manifest add-episode --slug ... --title ... --duration-secs ... --path ... --chunk-count ...` — add episode
- `podcast-helper manifest update-episode --slug ... [--episode-url ...] [--feed-url ...]` — update episode
- `podcast-helper generate-slug --title "..."` — generate a kebab-case slug with today's date

## Listening to Existing Episodes
If the user asks to listen to a podcast, hear their podcast, or asks about their episodes, read the podcast catalog with `podcast-helper manifest read` and present listen links for the relevant episodes:

`[{title}](sandbox://workspace/podcasts/{slug}/{slug}.mp3)`

If the feed is published, also include the subscription links (see section 6 format).

## Alur kerja

1. `podcast-helper manifest read`; bila ada `feed_url`, pakai `feed_title` persis (karakter per karakter).
2. Tulis naskah ke `/tmp/script.txt`; baca topik episode lama supaya tidak mengulang, tulis ringkasan ke `/tmp/topics.md`.
3. Generate dengan `--script --title --description --speaker --cover-prompt --topics-file`.
4. Publikasi: tambah `--publish --feed-title "<judul feed>"`; berulang: tambah `--series-id <id-cron>`.
5. Sajikan link episode `[{title}](sandbox://workspace/podcasts/{slug}/{slug}.mp3)` + link langganan bila terbit.
6. Episode berulang: buat episode pertama sekarang, tawarkan publish, baru buat cron `timeout_secs: 1800`.

## Perintah nyata

```bash
podcast-helper manifest read
podcast-helper generate --script /tmp/script.txt --title "Morning News - June 2" \
  --description "Today's top stories" \
  --speaker Alex=avocado_v2:MAI_03 --speaker Jordan=avocado_v2:MAI_01 \
  --series-id daily-news --cover-prompt "morning news briefing, sunrise and newspaper" \
  --topics-file /tmp/topics.md --publish --feed-title "Daily with Alex"
podcast-helper generate-slug --title "Deep Dive into Async Rust"
podcast-helper manifest add-episode --slug 2026-12-21-... --title "..." \
  --duration-secs 420 --path /tmp/x.mp3 --chunk-count 3
ls -la /tmp/script.txt /tmp/topics.md
```

## Jebakan

Daftar lengkap ada di `references/operating-rules.md`; yang paling sering kena:

- Default satu feed; jangan bikin feed baru tanpa diminta. `feed_title` harus sama persis untuk menambah ke show yang ada.
- `spotify_show_url` saja belum berarti punya RSS feed; pertama publish pilih judul personal dari nama Muse.
- `--cover-image` masih diterima tapi episode gagal saat publish; jangan dipakai.
- Selalu beri `--cover-prompt`; avatar tidak bisa dipakai sebagai cover yang dipublikasikan.
- Cover berulang: `--series-id` = id cron, kalau tidak tiap episode punya art sendiri.
- Cron wajib `timeout_secs: 1800`; cast + voice id harus sama tiap episode.
- Tanpa `--topics-file` episode berikutnya mengulang topik lama.
- Jangan panggil `media.generate_image` sendiri; `podcast-helper` yang mengurus cover.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/workflow.md` — Workflow
- `references/add-to-your-spotify-personal-optional.md` — Add to your Spotify (personal, optional)
- `references/operating-rules.md` — Operating Rules

## Sumber

- https://www.rssboard.org/rss-specification — format feed RSS 2.0 yang dipakai publisher podcast
- https://github.com/Podcastindex-org/podcast-namespace — namespace tag khusus podcast
- https://developer.spotify.com/documentation/web-api — distribusi/URL show Spotify
