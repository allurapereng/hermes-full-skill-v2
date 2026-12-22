---
name: publish-site
description: "Use when deploying a static site and need a live URL."
version: 2.0.0
author: Hermes Agent
license: MIT
tags: [deploy, static-site, github-pages, cloudflare-pages, netlify]
triggers:
  - "situs statis siap dan pengguna minta link yang bisa dibagikan"
  - "akan memperbarui situs yang sudah online dengan versi baru"
  - "perlu rollback deploy ke versi sebelumnya"
  - "harus memilih host: GitHub Pages, Cloudflare, atau Netlify"
dependencies: [git, gh, curl, wrangler, netlify]
metadata:
  hermes:
    category: web-development
    tags: [deploy, static-site, github-pages, cloudflare-pages, netlify]
    related_skills: [web-build-ship, cloudflare-temporary-deploy]
---

# Publish Site

Mengonlinekan situs statis/SPA di infrastruktur milik pengguna: preview lokal untuk persetujuan,
versi tiap deploy dengan tag git, deploy lewat tangga provider, verifikasi URL live dengan HTTP
nyata, dan rollback satu perintah. Tidak mencakup server runtime; untuk deploy sementara tanpa akun
pakai `cloudflare-temporary-deploy`.

## When to use

- Pengguna meminta "publish ini", "hosting di mana", atau "beri link yang bisa dibagikan".
- Situs/dashboard/laporan/prototipe yang baru dibuat siap online.
- Perlu memperbarui situs yang sudah online sebagai versi baru.
- Perlu rollback deploy buruk ke versi sebelumnya.
- **Bukan untuk:** hosting shared/cPanel dengan PHP (lihat `references/panel-to-shared-hosting.md`);
  deploy tanpa akun (pakai `cloudflare-temporary-deploy`); server/API dengan proses persisten.

## Langkah kerja

1. Build output produksi (`dist/`/`build/`); deploy folder output, bukan source.
2. Preview lokal (`python3 -m http.server` atau `cloudflared tunnel`) dan minta persetujuan.
3. Commit + tag `deploy-YYYYMMDD-HHMM` sebelum deploy.
4. Deploy lewat provider ladder: GitHub Pages (default) → Cloudflare → Netlify, sesuai CLI yang
   sudah terautentikasi.
5. Verifikasi URL live: status 200, konten `index.html` benar, deep route SPA juga 200.
6. Laporkan URL dan tag rollback; simpan log deploy.

## Contoh

```bash
# preview lokal
python3 -m http.server 8080 --directory dist

# versi sebelum deploy
git add -A && git commit -m "deploy: laporan x" && git tag deploy-20261221-1200

# GitHub Pages (branch gh-pages)
git subtree push --prefix dist origin gh-pages

# Cloudflare Pages direct upload
npx wrangler@latest pages deploy dist --project-name my-site

# Netlify: draft dulu, lalu produksi
netlify deploy --dir=dist
netlify deploy --prod --dir=dist

# verifikasi live
curl -sS -o /dev/null -w '%{http_code}\n' https://my-site.example/
```

## Edge case

- **GitHub Pages pertama**: butuh beberapa menit; ulangi curl sebelum menyatakan gagal.
- **SPA deep route**: pastikan fallback ke `index.html` atau laporkan 404 sebagai temuan.
- **Custom domain**: verifikasi domain dan DNS/CNAME sebelum mengklaim aktif; ikuti dokumentasi
  GitHub Pages untuk record yang benar.
- **Cloudflare Pages vs Workers**: dokumentasi Cloudflare sekarang menyarankan Workers Static Assets
  (`wrangler deploy`) untuk situs statis/CLI baru; Direct Upload Pages masih tersedia.
- **Netlify default draft**: `netlify deploy` tanpa `--prod` tidak mengubah situs live.
- **Build output salah folder**: jangan deploy source; periksa isi `dist/`.

## Guardrail

- Jangan mengklaim sukses dari log deploy saja; verifikasi URL dengan HTTP nyata.
- Jangan merilis `.env`, token, source map berisi secret, atau berkas internal.
- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Hanya deploy ke akun/infrastruktur milik pengguna.
- Jangan mematikan cache HTML sepenuhnya tanpa alasan; gunakan header yang sesuai.

## Kriteria selesai

- [ ] Build output dan folder yang dideploy benar.
- [ ] Preview disetujui dan tag deploy dibuat.
- [ ] URL live mengembalikan 200 dan konten yang diharapkan.
- [ ] Deep route SPA diuji; rollback tag disebutkan.
- [ ] Tidak ada secret/internal yang ikut terpublish.

## Prerequisites

At least ONE authenticated provider CLI (check in this order):

- **GitHub Pages (default):** `gh auth status` succeeds. Needs `git` too.
- **Cloudflare Pages:** `wrangler whoami` succeeds (or `CLOUDFLARE_API_TOKEN` is set). Install: `npm i -g wrangler` or use `npx wrangler@latest`.
- **Netlify (fallback):** `netlify status` succeeds. Install: `npm i -g netlify-cli`.

Plus:

- A directory of static output to publish (site root or a `dist/`/`build/` folder). If the project needs a build step, run it first and publish the output directory, never the source.
- For local preview sharing: `cloudflared` (optional — `python3 -m http.server` covers local-only preview).

## How to Run

All commands below run via the `terminal` tool from the site's project directory. The pipeline is always the same five moves:

1. Build → 2. Preview for sign-off → 3. Commit + tag (version-before-deploy) → 4. Deploy via the provider ladder → 5. Verify the live URL with `curl` and report it.

## Quick Reference

| Step | Command |
|---|---|
| Local preview | `python3 -m http.server 8080 --directory dist` |
| Shareable preview | `cloudflared tunnel --url http://localhost:8080` |
| Version a deploy | `git add -A && git commit -m "deploy: <what>" && git tag deploy-YYYYMMDD-HHMM` |
| GitHub Pages (branch mode) | `git subtree push --prefix dist origin gh-pages` |
| Enable Pages on repo | `gh api repos/{owner}/{repo}/pages -X POST -f 'source[branch]=gh-pages' -f 'source[path]=/'` |
| Cloudflare Pages | `npx wrangler@latest pages deploy dist --project-name <name>` |
| Netlify | `netlify deploy --prod --dir dist` |
| Rollback | `git checkout <previous-tag> -- . && redeploy` (or provider dashboard) |
| Verify live | `curl -sS -o /dev/null -w '%{http_code}' <url>` → expect `200` |

## Verifikasi
Do NOT report success from the deploy log alone. Before telling the user anything:

1. `curl -sS -o /dev/null -w '%{http_code}' <live-url>` returns `200` (retry over ~2 minutes for a first GitHub Pages deploy).
2. `curl -sS <live-url> | head -30` shows the expected `index.html` content — optionally confirm markup with `web_extract` on the live URL.
3. For SPAs, also curl one deep route (e.g. `/about`) and confirm it returns `200`, not `404`.
4. `git tag --list 'deploy-*'` shows the tag for this deploy.

Then report the live URL to the user, along with the deploy tag they can roll back to.

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/pitfalls.md` — Pitfalls
- `references/procedure.md` — Procedure

## Sumber

- `https://docs.github.com/articles/setting-up-your-pages-site-repository` — mengelola custom domain
  GitHub Pages dan verifikasi DNS (dibuka 2026-12-21).
- `https://developers.cloudflare.com/pages/get-started/direct-upload/` — Direct Upload Pages;
  catatan bahwa situs statis/CLI baru disarankan memakai Workers Static Assets (`wrangler deploy`)
  (dibuka 2026-12-21).
- `https://cli.netlify.com/commands/deploy/` — `netlify deploy`: draft default, `--prod` untuk live,
  `--dir` untuk folder output (dibuka 2026-12-21).
