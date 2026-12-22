# 5. Headless Chromium over CDP (scriptable, for pipelines)

## 5. Headless Chromium over CDP (scriptable, for pipelines)

When this is not a one-off — a service must read the page for hundreds of
records — the interactive browser tool is the wrong tool: script a headless
Chromium once and keep it alive.

```bash
chrome --headless=new --no-sandbox --disable-gpu --disable-dev-shm-usage \
  --user-agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36" \
  --lang=en-US --user-data-dir=/tmp/reader-$PORT \
  --remote-debugging-port=$PORT about:blank
```

Drive it over CDP from Python (`websockets.sync.client`, `httpx`):

1. `PUT http://127.0.0.1:$PORT/json/new?<url>` → take `webSocketDebuggerUrl`.
2. On the socket: `Page.enable`, `Network.enable`,
   `Network.setUserAgentOverride` (userAgent + acceptLanguage), then
   `Page.navigate`.
3. Sleep **real** seconds for the SPA to fetch and render, then
   `Runtime.evaluate` `document.body.innerText`.
4. `GET /json/close/<id>` when done; cache the text per key (short TTL).

Rules that cost real debugging time:

- **Launch the browser from the interpreter that actually has the package.** A
  script run under the wrong `python3` dies on `ModuleNotFoundError` while every
  other tool keeps working; find the interpreter first:
  `for P in /root/.hermes/installs/*/environments/*/venv/bin/python /usr/bin/python3; do [ -x "$P" ] && $P -c 'import camoufox' 2>/dev/null && echo "$P"; done`

- **Use a real Chrome UA — both at launch and via `setUserAgentOverride`.**
  Bot walls answer the default headless UA with `403 Access ... was denied`
  while the same URL renders fine for an ordinary UA string.
- **`--virtual-time-budget` / `--dump-dom` do NOT wait for network.** They
  return the JS shell in well under a second, so "the content isn't there" is
  usually an early dump, not a wall. Wait on the live socket instead.
- **One Chromium per process**: random `--remote-debugging-port` and a
  `--user-data-dir` matching that port. Two processes sharing one Chrome steal
  each other's tabs and read the wrong page — which looks exactly like
  "content absent".
- **Verify `location.href` contains the requested URL before trusting the
  body.** Carry the mismatch back as *unreadable*, never as *absent*.
- **A wall or a login gate means "unreadable", not "not present".** A page that
  says posts/records are private (or shows a sign-in interstitial) must return
  a tri-state *unknown*, so the caller never reports a false negative as a
  finding.
- Chromium from a bundled toolchain may fail to start on a bare VPS for
  missing system libraries — install the runtime set once:
  `apt-get install -y libnspr4 libnss3 libatk1.0-0 libatk-bridge2.0-0
  libatspi2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1
  libxfixes3 libxrandr2 libxext6 libgbm1 libasound2 libpango-1.0-0 libcairo2`
  (both headless *and* system-mode launches need them; the browser may work in
  another environment while failing here).
- **A managed challenge is an IP-reputation verdict, not a browser-fingerprint one.** Spend the next attempt
  on the egress (residential SOCKS5 relay, section 7) rather than on a different browser build: verified on one
  target that headless Chrome, headful Chrome on Xvfb and a stealth Firefox all returned the same `Just a moment`
  page from a datacenter IP, while an ordinary UA from a clean exit rendered the real site.
- **But the OPPOSITE verdict also exists: a WAF 403 that the same IP's browser walks straight through.** An API
  path can answer `403` to curl on every egress (direct, random Tor, pinned Tor, live residential SOCKS) while a
  request issued from a page on that same host, over the same VPS IP, returns `200` with real JSON — the wall keyed
  on the TLS/JS fingerprint, not on the address. Signature: `403` with a normal body (not a challenge page, not
  `error code 1006/1009`) on every route, including destinations that return to curl with `000` through a proxy.
  Fix: fetch from INSIDE a real browser page, same-origin — `python3 scripts/browser_fetch.py <url> <out>
  --asal https://<host>` (stealth browser, `fetch(url, {credentials:'include'})` in-page, rejects a returned
  challenge body as a failure). Decide between the two verdicts by the BODY, then act: challenge/ban → change egress;
  fingerprint-403 → use the browser. Do not cycle proxies for the second case; measured on one host, a proxy alive
  enough to print an IP through `api.ipify.org` still failed it with `000`.
- **When a real (headful) browser is required, give Chromium a virtual display instead of `--headless`.** Start an
  X server first — a headful launch with no display exits at once with `Missing X server or $DISPLAY`:

  ```bash
  Xvfb :78 -screen 0 1280x900x24 -nolisten tcp &
  DISPLAY=:78 chrome --remote-debugging-port=9901 --user-data-dir=/tmp/chr-hf \
    --no-sandbox --no-first-run about:blank &
  curl -s http://127.0.0.1:9901/json/version    # proves the debug port is open
  ```

  Then **attach** a CDP client to the running browser (list `http://127.0.0.1:9901/json/list`, take the first
  `type == page` tab's `webSocketDebuggerUrl`) and drive `Page.navigate` / `Runtime.evaluate` /
  `Page.captureScreenshot`. Launching a second browser per fetch is what makes parallel runs steal each other's
  tabs; attaching to one long-lived headful browser keeps reads serialized and honest.
- Serialize reads inside the process with a lock whose timeout is short: if the
  browser is busy, return *unreadable* and let a background monitor retry
  rather than stalling the caller.

