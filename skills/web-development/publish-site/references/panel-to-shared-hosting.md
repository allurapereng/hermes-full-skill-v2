# Delivering a local panel to shared hosting the user owns

Use when the user says "make me a zip so I can upload this to my hosting" for a panel that runs on the VPS
(Python/Node backend, live data). Shared/PHP hosting cannot run that backend, so a naive copy of the source
folder produces a page that renders but never fills with data.

## 1. Decide the mode from the host's capability, not from the user's wording

Ask one question: can the host run a long-lived process? cPanel shared hosting: usually no. VPS: yes.

| host can run the backend | deliver |
|---|---|
| yes (VPS, cPanel "Setup Python App", Docker) | the app itself + `jalankan.sh` + config template + a README with the reverse-proxy block |
| no | **Mode A** (iframe to the live panel) or **Mode B** (static snapshot), see below |

Say this out loud to the user before shipping: a static copy shows a snapshot, not live data.

## 2. Mode A — live iframe ("works exactly like on the VPS")

One HTML page whose body is a full-viewport `<iframe src="http://<origin>:<port>/<path>/">`, plus a hidden
fallback panel that appears if the frame never fires `load` (6 s timeout) with a direct link, and a retry
counter. No copying of data, no session faking: the user logs in on the real panel.

- Works when the origin sends no `X-Frame-Options` and no CSP `frame-ancestors`. Test that, don't assume:
  `curl -sI` may not answer if the server refuses HEAD (`501 Unsupported method`) — that is not a denial,
  it just means headers must be read from a POST/GET response (`-D -`).
- If the host itself sets a CSP that blocks external frames, the fix is on the host (`.htaccess`
  `Header always unset Content-Security-Policy`) — offer it, but do not promise it.
- Verify with a real browser: load the page, count `page.frames` (expect 2), read the inner frame's
  `title()`, and assert the fallback is hidden. A 200 on the wrapper proves nothing.

## 3. Mode B — static snapshot of the same UI

Keep the app's own front-end byte-for-byte so the look is identical, then make it read files instead of the API:

1. Copy `index.html` + assets.
2. `curl` the live JSON endpoints into extensionless files: `api/data`, `api/ping`.
3. Inject a `<script>` **before any other script** (in `<head>`) that overrides `window.fetch`:
   - the session probe (`api/sesi`) answers `{masuk:true}` so the UI opens without a login wall;
   - write endpoints (`api/masuk`, `api/sandi`, `api/setelan`, `api/uji`) answer `{ok:false,error:'panel statis: aksi tulis dimatikan'}`;
   - everything else passes through to the real `fetch` (which reads the static files).
4. `api/.htaccess` with `ForceType application/json` for those extensionless files (Apache/LiteSpeed), and a
   root `.htaccess` with `DirectoryIndex index.html` + `Options -Indexes`.
5. Ship a `segarkan.sh` that re-curls the live endpoints and re-zips, so refreshing the hosted snapshot is one
   command; optionally `push_ftp.sh` using `FTP_HOST/FTP_USER/FTP_PASS` from env (never argv) writing to
   `api/data` and `api/ping` only.

## 4. Pitfalls that cost real time

- **Verify on a port that is actually free.** `python3 -m http.server <port>` fails silently when the port is
  taken — and the browser then loads *another project* that happens to own it, so your "verification" passes on
the wrong app (clean page, zero console errors, wrong title). Check `ss -lnt | grep :<port>` first, or pick from a
  loop of candidate ports and confirm the served `<title>` is the expected one before trusting any assertion.
- **A static package must not carry secrets.** Running the app once to test it makes it write its runtime files
  (logs, `admin.json`, `akses*.txt` with the real panel password). Re-clean the data directory after the test and
  before zipping, and list the zip contents to prove only `CONTOH-*` templates remain.
- **Don't ship `.venv`, `__pycache__`, `*.bak-*`, or the app's own logs.** They bloat the zip and leak history.
- **Fetch override must be installed before the app's scripts.** Appending it at the end of `<body>` leaves the
  first render without the session answer and the page can lock itself behind the login form.
- **A bot-protection page is not your app.** Managed hosts answer unknown paths with a challenge page
  ("One moment, please…" / "Mohon tunggu sebentar…") that returns 200 and reloads itself. If the status is 200 but
  the body has no app markup, you are behind a challenge, not debugging your upload.

## 5. Report

Give the user: zip path + sha256, the exact upload folder and file list, the one command that refreshes data, and
one honest sentence about what the static mode cannot do (no live data, write actions disabled). Then show a
screenshot of the verified page — the user judges from the picture, not from the file listing.
