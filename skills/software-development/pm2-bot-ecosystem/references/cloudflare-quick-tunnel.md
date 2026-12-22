# Cloudflare Quick Tunnel (cloudflared) — Expose a Dashboard When the Provider Blocks ALL Ports

## When to use

Some VPS providers restrict every inbound port except a handful (e.g., SSH on 38943).
Symptoms that this is the situation (NOT a code bug):

- `ss -tlnp | grep PORT` shows the server listening on `0.0.0.0:PORT` — the app is fine.
- `ufw status` is inactive / `iptables` only allows the SSH port — no server firewall blocking.
- `curl http://PUBLIC_IP:PORT` from outside returns **HTTP 000** (connection failed) — and
  the same for port 80, 443, and 22. Every port is blocked at the provider edge.
- `curl -sI https://github.com` returns 200 — **outbound** internet works.

The NAT-panel and provider-firewall fixes only help when there is a panel mapping or a port to
open. When there is nothing to open, use an outbound tunnel instead.

## Verified working recipe (Aug 2026, Debian/Ubuntu VPS)

```bash
# 1. Install cloudflared
cd /tmp && curl -sL -o cloudflared.deb https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
dpkg -i cloudflared.deb
which cloudflared && cloudflared --version

# 2. Run the quick tunnel in the background (long-lived process — keep it alive)
cloudflared tunnel --url http://localhost:3010 --no-autoupdate
# Log prints:
#   "Your quick Tunnel has been created! Visit it at (it may take some time to be reachable):"
#   "https://<random>.trycloudflare.com"

# 3. Verify from OUTSIDE — curl the trycloudflare URL, NOT localhost / public IP
curl -s -o /dev/null -w "%{http_code}\n" https://<random>.trycloudflare.com/           # 200
curl -s -o /dev/null -w "%{http_code}\n" https://<random>.trycloudflare.com/api/status  # 200
```

The tunnel needs a few seconds to register; poll the process log for the URL line
(`process action=log`) rather than expecting it instantly.

## Key facts

- **No Cloudflare account, no DNS, no inbound ports required.** cloudflared opens an
  *outbound* QUIC/HTTP2 connection to Cloudflare's edge (`region*.v2.argotunnel.com`), so
  it works even when 80/443/22 are all blocked. That is the whole point.
- **The `trycloudflare.com` URL is EPHEMERAL**: it dies with the process and a new random
  URL is issued on every restart. Reboot the VPS or restart the process and the link changes.
  For a stable URL you need a **named tunnel** (`cloudflared tunnel create <name>` + route a
  DNS record), which requires a Cloudflare account + domain.
- Hand the user the tunnel URL, never `http://PUBLIC_IP:PORT` — the raw-IP URL is dead and
  just confuses them.
- Account-less quick tunnels have **no uptime guarantee** (Cloudflare's own warning); fine
  for "let me see the dashboard now," not for production.
- App-agnostic: works for any local HTTP server (Express dashboards, Next.js standalone,
  Python `http.server`, etc.) — the tunnel just forwards to `localhost:PORT`.

## Pitfalls

- Do not try to "open the port" or edit the app to listen on another port — the app was
  already fine; nothing to change in code.
- Do not verify by curling the public IP:PORT (always HTTP 000) — verify the tunnel URL.
- If the tunnel process dies, the URL 404s. Run it under PM2 or `background=true` and note
  that the URL will rotate on restart.
