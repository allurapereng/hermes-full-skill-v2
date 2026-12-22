---
name: watchers
description: 'Use when pantau RSS, API JSON, atau GitHub berkala.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [devops, watcher, rss, github, cron]
triggers:
  - watch_rss.py
  - watch_github.py
  - "notify me when"
  - watermark
dependencies:
  - python>=3.10
  - feedparser
metadata:
  hermes:
    category: devops
---

# Watchers

Poll external sources on an interval and react only to new items. Three ready-made scripts plus a
shared watermark helper; wire them into a cron job (or run them ad-hoc from the terminal).

## When to use

- User wants to watch an RSS/Atom feed and be notified of new entries.
- User wants to watch a GitHub repo's issues / pulls / releases / commits.
- User wants to poll an arbitrary JSON endpoint and get notified on new items.
- User asks for "a watcher for X" or "notify me when X changes".

Bukan untuk: scraping halaman tanpa feed (pakai browser/`scrapling`), mengirim notifikasi berulang
(tugas ini hanya menghasilkan item baru di stdout), atau cron yang menjalankan command langsung
tanpa watermark (pakai `crontab`/systemd timer biasa). Untuk penarikan banyak dokumen, lihat
`references/harvester-watchers-ingesting-many-documents-.md`.

## Mental model

A watcher is just a script that:

1. Fetches data from the external source
2. Compares against a watermark file of previously-seen IDs
3. Writes the new watermark back
4. Prints new items to stdout (or nothing on no-change)

The scripts below handle all three. The agent runs them via the terminal tool — from a cron job, a
webhook, or an interactive chat — and reports what's new.

## Ready-made scripts

All three live in `$HERMES_HOME/skills/devops/watchers/scripts/` once the skill is installed. Each
reads `WATCHER_STATE_DIR` (defaults to `$HERMES_HOME/watcher-state/`) for its state file, keyed by
the `--name` argument.

| Script | What it watches | Dedup key |
|---|---|---|
| `watch_rss.py` | RSS 2.0 or Atom feed URL | `<guid>` / `<id>` |
| `watch_http_json.py` | Any JSON endpoint returning a list of objects | Configurable id field |
| `watch_github.py` | GitHub issues / pulls / releases / commits for a repo | `id` / `sha` |

All three:

- First run records a baseline — never replays existing feed
- Watermark is a bounded ID set (max 500) to cap memory
- Output format: `## <title>\n<url>\n\n<optional body>` per item
- Empty stdout on no-new — the caller treats that as silent
- Non-zero exit on fetch errors

## Usage

Run a watcher directly from the terminal tool:

```bash
python $HERMES_HOME/skills/devops/watchers/scripts/watch_rss.py \
  --name hn --url https://news.ycombinator.com/rss --max 5
```

Watch a GitHub repo (set `GITHUB_TOKEN` in `${HERMES_HOME:-~/.hermes}/.env` to avoid the 60 req/hr
anonymous rate limit):

```bash
python $HERMES_HOME/skills/devops/watchers/scripts/watch_github.py \
  --name hermes-issues --repo NousResearch/hermes-agent --scope issues
```

Poll an arbitrary JSON API:

```bash
python $HERMES_HOME/skills/devops/watchers/scripts/watch_http_json.py \
  --name api --url https://api.example.com/events \
  --id-field event_id --items-path data.events
```

## Wiring into cron

Ask the agent to schedule a cron job with a prompt like:

> Every 15 minutes, run `watch_rss.py --name hn --url https://news.ycombinator.com/rss`. If it
> prints anything, summarize the headlines and deliver them. If it prints nothing, stay silent.

The agent invokes the script via the terminal tool inside the cron job's agent loop; no changes to
cron's built-in `--script` flag are needed. Jadwal 5 menit = `*/5 * * * *` bila memakai crontab
langsung; jangan menjalankan dua watcher dengan `--name` sama (state file saling timpa).

## State files

Every watcher writes `$HERMES_HOME/watcher-state/<name>.json`. Inspect:

```bash
cat $HERMES_HOME/watcher-state/hn.json
```

Force a replay (next run treated as first poll):

```bash
rm $HERMES_HOME/watcher-state/hn.json
```

## Writing your own

All three scripts use the same template: load watermark, fetch, diff, save, emit.
`scripts/_watermark.py` is the shared helper; import it to get atomic writes + bounded ID set +
first-run baseline for free. See any of the three reference scripts for how little boilerplate it
takes.

## Common Pitfalls

1. **Printing a "no new items" header every tick.** Callers rely on empty stdout = silent. If you
   print anything on an empty delta, you spam the channel. The shipped scripts handle this; custom
   scripts must too.
2. **Expecting the first run to emit items.** It won't — first run records a baseline. If you need
   an initial digest, delete the state file after the first run or add a `--prime-with-latest N`
   flag in your own script.
3. **Unbounded watermark growth.** The shared helper caps at 500 IDs. Raise it for high-churn feeds;
   lower it on constrained filesystems.
4. **Putting the state dir where the agent's sandbox can't write.** `$HERMES_HOME/watcher-state/`
   is always writable. Docker/Modal backends may not see arbitrary host paths.
5. **Reporting a zero-delta run as a failure.** Verify liveness with an output hash, then report
   "pool exhausted, dedup intact".
6. **Letting the store grow by appending only.** Every ingest path needs a matching prune/threshold
   path, or the knowledge base degrades into noise faster than it gains signal.
7. **GitHub 403/429**: tanpa `GITHUB_TOKEN` batasnya 60 req/jam; jangan jalankan tiap menit. Pakai
   `since=` (ISO-8601) untuk mempersempit dan cek `X-RateLimit-Remaining` sebelum banyak panggilan.

## Verifikasi

- Jalankan `watch_rss.py --name uji --url <feed>` pertama kali: stdout kosong, berkas state muncul,
  exit 0. Jalankan lagi: tetap kosong (tidak ada item baru).
- Hapus state lalu jalankan ulang: tetap baseline baru, bukan replay.
- Kasus salah: URL yang tidak ada harus exit non-zero, bukan mencetak kosong lalu dianggap sukses.
- `watch_github.py` dengan token: cek tidak ada pesan rate-limit di stderr.

## Kriteria selesai

- [ ] State file `$HERMES_HOME/watcher-state/<name>.json` ada dan berisi id yang terlihat.
- [ ] Run kedua tanpa item baru menghasilkan stdout kosong (bukan header).
- [ ] Feed/endpoint diuji dengan satu URL nyata; kegagalan jaringan exit non-zero.
- [ ] Nama watcher unik; jadwal cron tidak lebih rapat dari batas API.

## Sumber

- https://docs.github.com/en/rest/issues/issues — parameter `since`, `state`, `per_page`, dan batas API.
- https://feedparser.readthedocs.io/en/stable/common-atom-elements.html — `entries`, `id`, `published` untuk dedup.
- https://linuxize.com/post/cron-jobs-every-5-10-15-minutes/ — sintaks jadwal cron.
- https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api — batas 60 req/jam anonim.

## Referensi

- `references/quota-discipline-for-write-side-loops-regist.md` — quota discipline for write-side loops (registering, submitting, posting).
- `references/harvester-watchers-ingesting-many-documents-.md` — harvester watchers (ingesting many documents, not just alerting).
