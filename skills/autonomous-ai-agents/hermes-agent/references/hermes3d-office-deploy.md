# Hermes3D virtual office behind Tailscale (loopback-only, optional public gate)

Deploy the `iamlukethedev/Hermes3D` 3D office against `hermes serve`, bound to
127.0.0.1, reachable over a Tailscale tailnet address, and optionally published
through Tailscale Funnel behind a Basic-auth gate.

State achieved and verified end to end: HUD reads `HERMES-AGENT • CONNECTED ·
AGENTS 1`, `/office` answers 200, ports 3000/9120 refuse public connections, and
killing every component brings the office back within 5 minutes.

## Shape of the install

```
<dir>/Hermes3D                    repo (record `git rev-parse HEAD`)
<dir>/gateway.token              0600, scraped from the running serve
<dir>/ts-state/                  tailscaled state + socket
<dir>/start_h3d.sh               scrape token → DELETE settings → start studio with env
<dir>/keepalive.sh + loop       PM2 bash loop every 300 s
<dir>/gerbang.py                 Basic-auth + WebSocket-forwarding gate (127.0.0.1:3001)
<dir>/nyalakan_publik.sh         serve+funnel 443 → gate, prints activation link if off
~/.hermes/hermes3d/settings.json Studio settings — OVERRIDES environment variables

hermes serve  --host 127.0.0.1 --port 9120
Hermes3D      HOST=127.0.0.1 PORT=3000
Tailscale     tailscaled --tun=userspace-networking --socks5-server=127.0.0.1:1055
              tailscale serve  --bg --https=443 http://127.0.0.1:3001   (tailnet)
              tailscale funnel --bg --https=443 http://127.0.0.1:3001   (public, gated)
```

## Steps

1. **Build.** `git clone --depth 1`, `npm ci --ignore-scripts`,
   `NEXT_TELEMETRY_DISABLED=1 npm run build`. Build output must list `/office` and
   `/office/builder`; stop if either is missing.
2. **Serve.** `hermes serve --host 127.0.0.1 --port 9120`. `--insecure` is a no-op and a
   non-loopback bind demands a real auth provider — keep 127.0.0.1 + tunnel.
3. **Studio env.** `HOST`, `PORT`, `NODE_ENV=production`,
   `UPSTREAM_ALLOWLIST=localhost,127.0.0.1`. Without the allowlist the studio rejects
   every upstream connection in production with `studio.gateway_url_blocked`.
4. **Token sync — in the start script, and delete the settings file.** `hermes serve`
   mints a NEW session token on every start. The studio reads
   `~/.hermes/hermes3d/settings.json` first and falls back to env only when that file
   has no value, so a file left on disk keeps pinning a dead token. Working sequence:
   scrape `__HERMES_SESSION_TOKEN__` from `http://127.0.0.1:9120/` → write
   `<dir>/gateway.token` (0600) → `rm -f ~/.hermes/hermes3d/settings.json` →
   `pm2 delete hermes3d` → start with
   `HERMES3D_GATEWAY_URL=ws://127.0.0.1:9120 HERMES3D_GATEWAY_TOKEN=$TOK
   HERMES3D_GATEWAY_ADAPTER_TYPE=hermes-agent`.
   Writing values into settings.json and then deleting the same file in the same script
   is the bug shape: pick ONE source of truth — delete + env.
5. **Adapter.** `hermes-agent` is the JSON-RPC bridge that appends `/api/ws` and the
   token itself. Leave the URL as `ws://127.0.0.1:9120` (base), never bake
   `…/api/ws?token=…` into it.
6. **Tailscale.** Userspace mode has no tun device, so the node cannot resolve its own
   `*.ts.net` name from inside; add `--socks5-server=127.0.0.1:1055` and verify through
   it: `curl --socks5-hostname 127.0.0.1:1055 https://<node>.<tailnet>.ts.net/office`.
7. **Keepalive — must call the start script, not `pm2 restart`.** Every 300 s: restart
   tailscaled if not online; if `hermes-serve` was restarted OR `gateway.token` differs
   from the token in settings, run `start_h3d.sh` (a bare `pm2 restart hermes3d` keeps
   the stale token and 403s forever); re-apply `serve`/`funnel` only when the public
   marker is absent; `curl /office` must be 200. `pm2 save` afterwards — no crontab on
   this host.
8. **Public access (optional).** Put the Basic-auth gate on 3001 in front of the studio
   and point serve/funnel at the GATE, never at 3000. Funnel must first be enabled for
   the tailnet; `tailscale funnel --bg …` prints the activation URL when it is off.
   Verify from outside: no credentials → 401, correct credentials → 200.
9. **Report.** Give the URL plus per-check observed values. Say "installed, not connected"
   until the HUD reads CONNECTED.

## Pitfalls (symptom → cause → fix)

- **`upgrade rejected with HTTP 403`, repeatedly, even though the token was just
  written** → settings.json still holds an older token and outranks env. Delete the
  file, do not patch it, and start the studio with env only. Confirm the scraped token
  works first: `curl -s http://127.0.0.1:9120/api/ws?token=$TOK -H 'Connection: Upgrade'
  -H 'Upgrade: websocket' -H 'Sec-WebSocket-Version: 13'
  -H 'Sec-WebSocket-Key: x3JJHMbDL1EzLkh9GBhXDw=='` → 101.
- **Bridge connects (`hadConnect=true`) then `closed (1006)`** → the studio was running
  with a stale settings.json; delete-and-env start fixes it. `closed (1000): client
  closed` afterwards is the normal browser-close path, not a failure.
- **Page opens but the office is empty (no rooms, HUD never CONNECTED)** → the gate
  served the HTML and then rejected the WebSocket because browsers omit the Basic-auth
  header on WS upgrades. Authenticate WS by a signed cookie planted at login; confirm
  with `wss://<node>/api/gateway/ws` + `Cookie:` and assert `OPEN`.
- **Browser times out on `/office` while `curl` returns 200 instantly** → the gate read
  the upstream socket to EOF, but Next keeps it alive. Use `http.client` and
  `resp.read()`; forward `Content-Length` you compute yourself and drop the upstream
  `transfer-encoding`/`connection`/`set-cookie` headers.
- **Keepalive silently kills public access** → re-applying
  `serve --https=443 http://127.0.0.1:3000` overwrites the funnel that pointed at the
  gate (3001). Gate that block behind a marker file; the gate script re-aims serve and
  funnel at 3001.
- **Sending the Tailscale login link as "the address"** → the user lands on a Tailscale
  page reading "Waiting for your second device" and reports the office as broken. Send
  only the service URL, plus the note that the small browser credential box is expected.
- **`tailscale` CLI ignores `TS_SOCKET`** → pass `--socket=/path/tailscaled.sock` to
  every subcommand, and put `timeout` BEFORE the binary (`timeout 60 ./tailscale …`).
- **Login link dies mid-setup** → each `tailscale up` invalidates the previous auth URL.
  Run `up` once, send that link, and poll `status --json` for `BackendState == Running`
  instead of re-running `up`.
- **`tailscale cert` → 500 "account does not support getting TLS certs"** → HTTPS
  Certificates is off; the user enables it at `https://login.tailscale.com/admin/dns`.
- **`serve --https` prints "Serve is not enabled on your tailnet" yet still works** —
  trust `tailscale serve status`.
- **`hermes update` rolls back / "pull interrupted"** → the update is killed by the
  gateway restart it triggers. Use `hermes update --yes --backup --no-gateway-restart`,
  then restart `hermes serve` yourself; verify the version string changed.
- **Shell edits fail with `Bad substitution` / `Syntax error: "(" unexpected`** → these
  terminal calls run under `/bin/sh` (dash). Write a script file and run `bash file.sh`;
  use `env -u HTTPS_PROXY …` when a leftover proxy env breaks headless Chrome.

## Reading the studio UI state (do not trust the HTML)

`/office` is client-rendered: `curl` returns the shell, never `CONNECTED`. Verify with
headless Chrome routed through the tailnet SOCKS proxy:

```python
p.chromium.launch(executable_path="/opt/google/chrome/chrome",
                  args=["--no-sandbox", "--proxy-server=socks5://127.0.0.1:1055",
                        "--ignore-certificate-errors"])
```

Assert on `inner_text("body")` for `CONNECTED` and `AGENTS n | EVENTS n/m`, and save a
screenshot as evidence. The onboarding wizard can cover the HUD — close it
(`[aria-label*="close" i]`) before asserting. `wait_until="networkidle"` never settles on
this page; use `load` plus a fixed wait.

## Gate that must exist before any public URL

The studio loads the upstream URL/token into browser memory while connected. Behind a
public Funnel that is only acceptable with a credential gate in front:

- 127.0.0.1-only Python gate (`http.server` + WebSocket relay) on 3001 that answers
  401 without credentials and forwards `Upgrade` byte-for-byte;
- **the gate must authenticate WebSockets by COOKIE, not by the Authorization header.**
  Browsers do NOT attach the Basic-auth header to the `WebSocket` handshake, so a
  header-only gate serves the HTML and then 401s the socket: the page renders, the room
  is empty, HUD never reaches CONNECTED. On a successful header login, emit
  `Set-Cookie: <name>=<hmac(secret)>; Path=/; HttpOnly; Secure; SameSite=Lax` and accept
  that cookie for both HTTP and WS (12 h max-age is fine).
- **the gate's HTTP side must read the upstream with `http.client` (`resp.read()`), not
  by reading the raw socket until EOF.** Next.js answers with keep-alive/chunked, so the
  EOF loop never returns: `curl` looks fine (it stops on its own timeout) while a real
  browser times out on the page. `conn.request(...)` → `resp.read()` terminates correctly
  and also strips chunking for you.
- the studio's browser socket path is **`/api/gateway/ws`**; `/api/ws?token=…` is the
  Hermes gateway endpoint used by the server-side bridge. Relay every path unchanged and
  test the studio one when debugging a blank office.
- credentials stored 0600 in a file read at start, sent to the user once in a separate
  message;
- funnel/serve target = the gate, never 3000;
- verify: no credentials → 401 (three times in a row), correct credentials → 200, and
  the WS handshake `wss://<node>/api/gateway/ws` opens when the gate cookie is sent.

## Adding agents (the HUD counts Hermes profiles, not office roles)

`AGENTS n` is literally the number of profiles the multiplexed gateway serves. Office
"divisions" and sub-agents invented inside a panel are roles, not Hermes profiles — they
can never be moved into Hermes3D as agents. To give the office a real second agent:

```bash
hermes profile create <name> --description "<one line: what this profile decides>"
hermes profile list            # new row must read `running`
pm2 restart hermes-serve       # multiplexed gateway picks up the profile
./start_h3d.sh                 # token rotated by that restart → resync
```

Then assert `AGENTS 2` in the HUD. Two rules that bite:

- profile create deliberately does **not** copy bot tokens/allowlists. A new profile
  therefore cannot poll its own Telegram bot, and copying the token into a second
  profile is worse: two pollers on one bot get `409 Conflict`. It receives work from the
  office UI (click the agent) and reports outward through a script; give it its own bot
  from BotFather only when it must be the first receiver of Telegram messages.
- write the profile's `SOUL.md` (`~/.hermes/profiles/<name>/SOUL.md`) as the role card:
  what it receives, how it picks a model per job type, the exact report format, and the
  hard limits. A profile without a role card behaves like a generic assistant.
- give each role profile a tiny CLI instead of letting it improvise shell: one script
  with verb subcommands (`lapor "<text>"` → Telegram sendMessage, `pilih <job>` → model
  choice, `river <brain> "<prompt>" --maks N` → model call, plus role-specific verbs such
  as `audit`, `memori`, `skillbaru`). Keeps every agent's output in one report shape and
  makes the role testable from a terminal before anyone chats with it.
- when that CLI reads the shared `~/.hermes/.env`, parse BOTH `KEY=value` and the
  `KEY value` form (some installs write secrets space-separated): a regex that only
  matches `KEY=` silently returns an empty token and the report never sends.

## Reporting out of the office

A role profile cannot speak on its own unless it has a bot; it CAN always push a message
to the owner's chat with the shared token. Send with
`POST https://api.telegram.org/bot<token>/sendMessage` (urlencoded `chat_id`, `text`,
`parse_mode=HTML`), and assert on the returned `message_id` — that id is the proof the
report left the building, whereas "script exited 0" only proves it tried.

## Replacing an old office panel with the new one

When a legacy panel (own port, proxied through the main dashboard) must disappear so
every old bookmark lands on Hermes3D, redirect **pages only** and keep the API alive —
the machines and notifiers call it:

```python
if u.path == "/kantor":                       # old page
    self._kirim(302, b"", "text/plain", cookie=None,
                extra={"Location": "https://<node>.<tailnet>.ts.net/office"})
    return
sisa = u.path[len("/kantor"):] or "/"
if not sisa.startswith("/api"):               # every division page
    self._kirim(302, b"", "text/plain", cookie=None,
                extra={"Location": "https://<node>.<tailnet>.ts.net/office"})
    return
# else: proxy /kantor/api/* upstream unchanged
```

Verify with `curl -o /dev/null -w '%{http_code} %{redirect_url}'` for `/kantor`,
`/kantor/`, and one division path (all 302), then confirm `/kantor/api/...` still
answers 200. Redirecting the API as well silently breaks every status notifier.

## Rooms per agent (pixel map)

The office map is Phaser, not DOM. Giving each Hermes profile its own room takes FOUR
edits, and missing any one leaves the agent wandering into other rooms:

```
src/features/pixel-office/map/hermesHqMap.ts
  1) zones:      zone("z-…", kind, "WAR ROOM · Ketua Pelaksana", tx, ty, tw, th)
  2) floors:     fillRect(ground, "<tile>", tx, ty, tw, th)   // one tile per room
  3) stations:   station("lounge_seat", tx, ty, "down")       // the agent's "home seat"
src/features/pixel-office/sim/agentSimulation.ts
  4) RUMAH_AGENT: { <profileNameLowercase>: { tx, ty, r } }
     — read twice: spawn position AND the idle-station filter in pickRandomIdleStation
```

Rules that decided the outcome:

- Key the map by the PROFILE NAME (lowercase), because that is the id the studio passes
  to the simulation. Anything not in the map falls back to the shared spawn tile and
  mixes with the others.
- Stations carry `tx`/`ty` tiles (`PixelStation` has no `x`/`y` pixel fields; `desk` slots
  are a separate type) — a radius computed on missing fields fails typecheck.
- The radius must actually contain the room's own seat plus its nearest work stations:
  a room 21×15 needs r≈12, a 10×7 pod r≈6. Too small and the filter finds nothing and
  silently falls back to ALL idle stations.
- Available floor tiles are limited (`floor_cream`, `floor_white`, `floor_wood`,
  `carpet_purple`, `carpet_blue`, `kitchen_tile`, `gym_mat`, `server_floor`). Reuse across
  distant rooms is fine; inventing a new tile name renders nothing.

**Verification:** room labels and agent names are drawn INTO the canvas, so
`inner_text("body")` never contains them — a passing `AGENTS n` check says nothing about
placement. Screenshot the page and read the image (`vision_analyze`) asking, per agent,
which labelled room it stands in. Fix placement from that answer, not from the DOM.

## Flattening many divisions into a few sub-agents

A 20+ division panel is unusable as an agent roster: too many roles to route work to and
no owner per task. Collapse it into ~10 profiles, each absorbing 2–3 divisions, and keep
the old division codes only as the execution units a sub-agent calls.

- Write each sub-agent's `SOUL.md` as its FULL inherited workload (list the absorbed
  divisions' duties verbatim, one numbered item each) — summarising duties away is how
  the restructure loses capability the user explicitly asked to keep.
- Keep the parent's role card as the routing table: sub-agent → focus → absorbed
  divisions, plus "one task = one sub-agent = one deliverable".
- The dispatch CLI maps sub-agent names to the underlying unit codes and groups the call
  in waves (≤6 units per request), printing each wave's job id and per-unit result. A
  single oversized request is the failure mode: it returns a wall of output nobody reads.
- After creating the profiles, `hermes profile list` must show every one `running`, then
  `pm2 restart hermes-serve` + the office start script (token rotation) before the HUD
  counts them.

### Chain of command (encode it, do not remember it)

When the owner describes who commands whom, that is a durable contract, not a one-off
arrangement. Write the same block at the top of every role's `SOUL.md` so no profile can
invent its own shortcut:

```
OWNER
  → ENTRY agent      (first receiver; picks the model; only sender of the final report)
  → RESEARCH/QA      (turns the order into a plan; also the quality gate afterwards)
  → FIELD LEAD       (splits the plan across sub-agents, ≤6 units per wave)
  → SUB-AGENTS       work per skill, hand results BACK to RESEARCH/QA (never to the owner)
  → RESEARCH/QA      reviews, repairs, re-dispatches until it passes
  → ENTRY agent      final report out (Telegram/chat), with numbers and evidence paths
```

Rules that keep it real:

- Each SOUL names its own position in the chain in one sentence ("I do not hand results
  to the owner; I hand them to QA"), otherwise the profiles default to answering upward.
- Record the owner's shorthand for an agent in that agent's SOUL and in memory ("if the
  owner writes <word>, it addresses the entry agent"). Shorthands are not guessable and
  a future session will route them to the wrong profile.
- The QA gate is only meaningful if it can send work BACK. Give it the dispatch CLI too,
  not just a report verb.

### Adding specialist sub-agents later

Growing the roster one specialty at a time (coding, web, game, app) is the normal path.
Each new profile needs all four of: `hermes profile create`; a `SOUL.md` stating duties as
DELIVERABLES (what artifact, what measurement, what proof) rather than topic labels; its
name appended to the field lead's routing table; and a row in the dispatch CLI's
sub-agent→unit map. Skipping the last two produces an agent that exists, is counted in
the HUD, and never receives work.

Give each specialty an evidence contract the QA gate can check, e.g. web → screenshots at
1440 and 390 px plus zero console errors plus a live URL; game → 3–4 screenshots of
distinct states plus frame rate; app → build artifact, size, and it actually launching.
Without that, "done" from a specialist is unverifiable and the repair loop has nothing to
work on.

## 3D mode layout (retro-office / Three.js)

The office has two renderers: `2d` = the Phaser pixel map above, `3d` = the Three.js
`src/features/retro-office` scene. Room layout there is FURNITURE, not zones:

```
src/features/retro-office/core/furnitureDefaults.ts   seed: { type: "desk_cubicle", x, y, id: "desk_N" }
src/features/retro-office/core/constants.ts           STORAGE_KEY, CANVAS_W/H=1800, EAST_WING_START_X=1092
src/features/retro-office/core/district.ts            zone rectangles (local office / city path / remote)
```

- **Bump `STORAGE_KEY` in the same change as any seed edit.** Furniture is persisted in
  the browser's localStorage under `hermes-office-furniture-v<key>`; an existing layout
  outranks `furnitureDefaults.ts`, so new desks silently never appear and the room looks
  untouched. Raising `v9`→`v10` makes every client re-seed from the defaults — that also
  discards the user's manual arrangement, so do it deliberately and say so.
- A workstation is at least three items: `desk_cubicle` + `chair` + `computer` at ~+20,
  −10, −13 offsets. A desk alone renders as a bare table.
- One open room = many desks sharing a coordinate block (e.g. rows at y=300/500/700,
  x=100…700). Separated rooms exist beyond `EAST_WING_START_X` (gym, QA lab, server,
  phone/sms booths); do not drop desks there without checking those bounding boxes.
- The `id` (`desk_N`) is what a seat map would key on. Placement alone does NOT bind an
  agent to a desk — they still roam and pick idle stations. Binding needs a name→desk-id
  map inside the simulation. Say "rooms laid out, seats not yet pinned" rather than
  claiming fixed desks.
- Verify the 3D render, not the 2D one: set localStorage
  `hermes-office-render-mode-v1 = "3d"` before the first load, launch Chrome with
  `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader` (software WebGL),
  wait ~40 s, screenshot, then `vision_analyze` asking how many desks exist and which
  agents sit at them. The DOM exposes none of it.

## Verification checklist (all must pass before calling it done)

```
/office over the tailnet URL (curl via socks 1055) ....... 200
ws://127.0.0.1:9120/api/ws?token=… ...................... 101 + {"type":"gateway.ready"}
gateway.token == settings.json token (or settings absent)  identical / absent
HUD (headless Chrome via socks 1055) ................... CONNECTED + agent count == profiles
ports 3000 / 9120 from the public IP ................... refused
kill all components → alive within 5 min ............... keepalive log shows start_h3d
public URL (if enabled): no creds → 401, creds → 200 .... both observed
wss://<node>/api/gateway/ws with gate cookie ........... OPEN, HUD CONNECTED + agents
HUD through the GATE (not just 3000) ................... CONNECTED, 0 console errors
```
