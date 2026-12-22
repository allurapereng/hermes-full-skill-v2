---
name: blocked-page-recovery
description: 'Use when a fetch fails: 403/429, paywall, WAF, bot wall.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: web
tags: [research, archives, wayback, paywall, waf, fallback]
triggers: [fetch kena 403, halaman kena paywall, cloudflare just a moment, ambil salinan arsip]
dependencies: [python3, playwright, wayback-api]
metadata:
  hermes:
    category: web
    tags: [research, archives, wayback, paywall, waf, fallback]
    related_skills: [grounded-citations]
---
# Blocked-Page Recovery

## When to Use
Use when a fetch fails: 403/429, paywall, WAF, bot wall.

When a page won't fetch — 403/429, Cloudflare "Just a moment...", a paywall,
or a bot-detection interstitial — don't give up and don't loop on the same
URL. Third-party services often hold a **copy** of the page. Work down this
ladder, cheapest first.

- Bukan untuk: memalsukan identitas atau memutar IP untuk menembus paywall/captcha; di situ berhenti dan lapor.

## The ladder

```
1. Wayback Machine  — archive.org "available" API  (snapshot + timestamp)
2. archive.today    — domain rotation: archive.ph → .md → .li → .is
3. Jina Reader      — only if JINA_API_KEY is set  (live server-side render)
4. API-first pivot  — look for /api/, /graphql, .json, or RSS on the same host
5. Real browser     — browser tool for one-off reads; when a PIPELINE must
                      fetch the same kind of page repeatedly, drive headless
                      Chromium over CDP yourself (section 5 below)
```

Run it in one shot with the bundled script:

```bash
python3 scripts/recover_page.py "https://example.com/blocked-article" --json
```

The script tries each route in order, validates every body (see "Fake
successes" below), and prints the first genuine hit with its provenance.

## Provenance discipline (non-negotiable)

Every recovered copy carries a provenance you MUST preserve when citing:

| Route | Provenance | How to cite |
|-------|-----------|-------------|
| Wayback / archive.today | `snapshot` | Cite WITH the snapshot date: "as archived 2026-08-06". Never present a snapshot as the live page — it may be stale. |
| Jina Reader | `live` | Server-side re-render of the live page; cite normally. |
| Live fetch / browser | `live` | Cite normally. |

If the user needs *current* data (prices, availability, breaking news), a
snapshot is context, not an answer — say so explicitly and note its age.

## 6. Walk through the site's OWN gate (proof-of-work / ToS)

Small body + inline script that fetches a challenge = a **proof-of-work gate the
site expects every client to solve**, not a wall. Solve it (sha256 with N leading
zero bits → POST verify → reuse the cookie), or accept the ToS form by resending
its own `csrf`/`redir` fields. Back off 90-120 s between challenges, give up
honestly if the gate persists, and never dodge it with IP/UA/proxy rotation.
Recipe, recognition signs and the crawler persistence rule:
`references/site-native-pow-tos-gates.md`.

## Fake successes — routes that LIE

These return HTTP 200 with a plausible body that is NOT the page. The script
rejects them automatically; reject them manually too:

- **Google Cache is dead** (since mid-2024). `webcache.googleusercontent.com`
  returns 200 + tens of KB, but it's a Google Search interstitial with a JS
  redirect, not a cache. Never use it.
- **AMP caches** (`*.cdn.ampproject.org`) mostly return a ~300-byte
  `<title>Redirecting</title>` meta-refresh stub pointing back at the
  original (blocked) URL. Treating that as success creates a fetch loop.
- **Rate-limit bodies**: archive.today 429 pages are multi-KB HTML. Check for
  the target's actual content (title words, expected strings), not just size.

Detection heuristics the script applies: body under a per-route byte floor;
meta-refresh/JS-redirect stubs whose target is the original host; interstitial
titles ("Just a moment", "Redirecting", "Google Search", "Attention Required").

## Proxy relays: don't

Generic "web proxy" relays are man-in-the-middle by construction. Never send
cookies or Authorization headers through one, and don't use them for anything
the user will rely on — provenance is unverifiable. Prefer archives, which at
least timestamp their copies.

## Verifikasi

- `python3 scripts/recover_page.py <url> --json` exit 0 hanya bila `provenance` terisi (`snapshot`/`live`) dan body lolos floor byte.
- Kontrol negatif: respons 200 berupa interstitial (`Just a moment`, `Google Search`, meta-refresh ke host asal) wajib ditolak; `webcache.googleusercontent.com` tidak pernah dipakai.
- Kutipan Wayback/archive.today menyertakan tanggal snapshot; untuk harga/berita terkini snapshot ditandai sebagai konteks, bukan jawaban.
- Tanpa `JINA_API_KEY`, rute Jina dilewati dan tangga lanjut ke rute berikutnya — bukan retry berulang.
- Script `scripts/recover_page.py` mencetak rute yang menang beserta provenance-nya.

## Detail references
- `references/7-residential-socks5-egress-when-the-wall-is.md` — 7. Residential SOCKS5 egress — when the wall is the IP class
- `references/5-headless-chromium-over-cdp-scriptable-for-.md` — 5. Headless Chromium over CDP (scriptable, for pipelines)
- `references/manual-routes.md` — Manual routes
- `references/classify-the-block-before-spending-routes.md` — Classify the block before spending routes

## Sumber diperiksa

- `https://hermes-agent.nousresearch.com/docs/user-guide/skills/bundled/web/web-blocked-page-recovery` — definisi bundel skill ini (path, tag, related `grounded-citations`) (dibuka 2026-12-21).
- `https://github.com/jina-ai/reader` — Jina Reader, rute render server-side; ekstraksi gagal 429 saat audit, heuristik tetap dari dokumen lokal (2026-12-21).
