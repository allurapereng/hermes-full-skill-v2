# Cloudflare Quick Tunnel (cloudflared) — Dashboard Without Any Open Port

## Cloudflare Quick Tunnel (cloudflared) — Dashboard Without Any Open Port

When the provider blocks ALL inbound ports (even 80/443/22) and there is no NAT panel / firewall rule to open one, expose any local dashboard with Cloudflare's account-less quick tunnel:

```bash
# Install (Debian/Ubuntu)
cd /tmp && curl -sL -o cloudflared.deb https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
dpkg -i cloudflared.deb

# Run tunnel in background (long-lived process — keep it running)
cloudflared tunnel --url http://localhost:3010 --no-autoupdate
# Log prints: "Your quick Tunnel has been created! Visit it at https://<random>.trycloudflare.com"
```

Key facts:
- Works with **no Cloudflare account, no DNS, no inbound ports** — the tunnel makes an *outbound* QUIC/HTTP2 connection to Cloudflare's edge, so it works even when 80/443/22 are all blocked (confirm outbound first: `curl -sI https://github.com` → 200).
- The `trycloudflare.com` URL is **EPHEMERAL** — dies with the process, new random URL on every restart. For a stable URL, use a named tunnel (`cloudflared tunnel create <name>` + route DNS), which needs a Cloudflare account/domain.
- Give the user the tunnel URL, never `PUBLIC_IP:PORT` — the raw-IP URL is dead and confusing.
- Verify from OUTSIDE by curling the tunnel URL (both `/` and an API path), not localhost.
- Account-less quick tunnels have no uptime guarantee (Cloudflare's own warning) — fine for "let me see the dashboard now," not production.
- Full verified recipe + pitfalls: `references/cloudflare-quick-tunnel.md`.
- NAT remap + hairpin verification transcript: `references/nuxaris-nat-remap-20260815.md`.

