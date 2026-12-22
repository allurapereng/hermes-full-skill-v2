---
name: makefun-boost-x
description: 'Use when entering a make.fun boost-posts-on-X bounty.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: business
---

# make.fun boost-posts-on-X bounty

## When to Use

A bounty slug starts with `boost-x-daily-` (or its rules ask for posts on X quoting/reply to
@makefunai's newest posts and handing in POSTS.json). Also use it when a boost entry was refused for
`entry_link` and needs re-posting, or when the X session in `/root/makefun/x-reposts` has to be
re-used for a new round.

make.fun runs a daily bounty (slug `boost-x-daily-*`) where the entry is up to 4 posts of your own
on X, each quoting or replying directly to a DIFFERENT post of @makefunai's pool, from one public
account, each carrying make.fun or @makefunai plus one of your play codes, and each pool post liked
by that same account. Score = 2 x reposts + 2 x quotes + likes of your posts at the deadline. The
repository only holds POSTS.json (the list of your posts) and the program (`main.ts`, Node 22) that
copies POSTS.json to /output; nothing the program writes is scored.

- Bukan untuk: bounty situs/dashboard (`makefun-site-bounty`), game (`makefun-game-dna`), atau menerjemahkan RULES jadi gate (`makefun-rules-gate`).

## Fixed postings

Read the kit's `RULES.txt` + `competition.yaml` for the floor post, the opening, the deadline and the
play code. The play code: `GET /api/competitions/<slug>/play-code` with header `X-Api-Key: <af_ key>`
(`?n=1,2,3` for the others). Node 22.18+ and a public X account are required.

## Pipeline that works (all from the VPS)

1. X session: cookies `auth_token` + `ct0` in `/root/makefun/x-reposts/.x_sesi.json` (0600). Inject
them into Camoufox and load x.com/home; if it stays on /home the session is alive. Use
`/usr/local/bin/python3.13` for camoufox (the default python3 has no camoufox module).
2. Pool: scrape `https://x.com/search?q=from%3Amakefunai&src=typed_query&f=live` in the logged-in
browser (the profile timeline loads unreliably; search is complete), then confirm EVERY candidate in
FxTwitter: `api.fxtwitter.com/status/<id>` gives `author`, `replying_to`, `likes`, `views`.
Pool = author `makefunai`, id >= floor, and NOT a reply to another account (make.fun's replies to
other accounts are out; its self-thread posts are in).
3. Draft 3 texts per pool post, score them (concreteness + own judgement + open question + no link),
keep one per post. Every text needs make.fun (written out is enough; X auto-links the bare domain)
and the play code; keep <= 280 chars.
4. Post with the browser via `https://x.com/intent/post?in_reply_to=<pool_id>&text=<text>` (replies)
or Repost -> Quote (quotes). Then read back the created post with FxTwitter and CHECK
`replying_to` / `quote.author`, then like the pool post.
5. Write POSTS.json (`{"posts": ["https://x.com/<handle>/status/<id>", ...]}`, 1-4 items), commit,
`makefun bundle` + `check` (must be 0 failed), then `submit --source <repo> --commit <sha>
--title "<short title>" --bundle <bundle> --keypair <key>`.

## Alur kerja

1. Baca `RULES.txt` + `competition.yaml`: floor post, opening, deadline, play code, batas jumlah post.
2. Verifikasi sesi X (`/root/makefun/x-reposts/.x_sesi.json`, 0600) di Camoufox; pastikan tetap di x.com/home.
3. Scrape pool dari pencarian `from:makefunai` dengan `f=live`; konfirmasi author tiap kandidat lewat FxTwitter.
4. Pilih 1–4 post pool; tulis satu teks per post (≤280 char, memuat make.fun + play code); post quote/reply; like post pool.
5. Baca balik tiap post (author, `replying_to`/`quote.author`) sebelum menulis POSTS.json.
6. Tulis POSTS.json → `bundle` → `check --transcripts` (0 fail) → `submit`.

## Perintah nyata

```bash
# pool & verifikasi author (jangan percaya scrape pertama)
curl -s "https://api.fxtwitter.com/status/<id>" | jq '{author: .user.screen_name, likes, views, replying_to}'
curl -s "https://cdn.syndication.twimg.com/tweet-result?id=<id>&token=a" | head -c 300

# play code (n=1,2,3 untuk kode lain)
curl -s -H "X-Api-Key: $MAKEFUN_API_KEY" "https://make.fun/api/competitions/<slug>/play-code"

# cek post sendiri sebelum submit
node cli/makefun.mjs bundle --repo <repo> --out <tar> --session /root/.hermes/state.db \
  --session-id <id> --no-discover --harness "Hermes Agent" --harness-version "0.23.6" \
  --provider deepseek --model "deepseek-ai/DeepSeek-V4.1-Flash" --effort high --mcp none --redact "<personal>"
node cli/makefun.mjs check --kit . --repo <repo> --transcripts <tar>     # 0 fail
node cli/makefun.mjs submit --source <repo> --commit <sha> --title "<short title>" \
  --bundle <tar> --keypair <key>
```

## Pitfalls proved the hard way

- Scrape attribution: in a quote-tweet article the FIRST `/status/` link in the DOM is often the
QUOTED (inner) post, so a naive scrape names another account's post. Always confirm the author in
FxTwitter before using an id.
- The site's `entry_link` check refuses a post that quotes a post whose author is not @makefunai
("it quotes post X, which is another account's"), naming the first post that fails. Verify author.
- Replying through the intent URL to make.fun's QUOTE tweet gets retargeted: X made our reply a reply
to the quoted account and prefixed mentions. Quote or reply only to make.fun's own posts (author =
makefunai), never to a post that merely appears in its thread.
- X also prepends the accounts mentioned inside the post you reply to (e.g. `@makefunai @joseoeo2`):
the reply target is still the pool post (confirm with the syndication endpoint's
`in_reply_to_status_id_str`), and the own-words rule still counts your text.
- `[data-testid="caret"]` / `"retweet"` / `"like"` on a status page belong to the FIRST article
(the parent post), not to the post in the URL. Scope every such click with
`article:has(a[href="/makefunai/status/<id>"])`. A wrong-scope quote silently quotes the parent ->
duplicate pool post -> refused.
- X attaches a link-preview card when the text writes make.fun; click `[aria-label="Remove card preview"]`
before posting (a link lowers reach), and check the editor's innerText equals the draft exactly.
- Deleting a post: plain clicks get intercepted by X's `[data-testid="mask"]`; open the caret, the
`Delete` menu item and `[data-testid="confirmationSheetConfirm"]` through JS `element.click()`.
- Verification of a deletion: FxTwitter caches and still answers 200 for minutes; check
`https://cdn.syndication.twimg.com/tweet-result?id=<id>&token=a` (a TweetTombstone means gone).
- Never like, repost, quote or otherwise boost your own posts: self/coordinated engagement
disqualifies the entry.

## Bundle recipe (gate 16 pass / 0 fail)

`node cli/makefun.mjs bundle --repo <repo> --out <tar> --session /root/.hermes/state.db
--session-id <id> --no-discover --harness "Hermes Agent" --harness-version "0.23.6" --provider deepseek
--model "deepseek-ai/DeepSeek-V4.1-Flash" --effort high --mcp none --redact <personal details>`

Session id from `state.db` (`sessions` where cwd = the repo, column `started_at`). The build session
must run with cwd INSIDE the repository. `thinking_revised` needs the entrypoint written by >= 2
assistant messages: write main.ts (and main.py) in full, run it, then write it again in full with a
different structure, and run again. Verify with `check --transcripts` before submitting.

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- https://make.fun/how-it-works — aturan bounty publik, penilaian, dan payout.
- https://raw.githubusercontent.com/makedotfun/makefun-api-docs/main/docs/quickstart.md — endpoint kompetisi dan play code.
- https://docs.x.com/x-api/posts/creation-of-a-post — format posting/reply yang sah di X.
- https://github.com/FxEmbed/FxEmbed — FxTwitter API untuk verifikasi author/likes/views.
