---
name: tailscale
description: "Set up and troubleshoot Muse's Tailscale connector."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: MuseAI-Skills
tags: [agent, tailscale, networking, muse, connector]
triggers: ["tailscale", "tailnet", "muse connector", "magicdns", "tailscale status"]
dependencies: ["/opt/hatch/bin/tailscale", "docs/devices/tailscale.md"]
metadata:
  hermes:
    category: agent
    related_skills: ["hermes-agent"]
---

# Tailscale

## When to use

- Setting up Muse's built-in Tailscale connector or joining a tailnet.
- Networking or capability questions about Tailscale inside Muse.
- Debugging device connectivity, MagicDNS names, or ACL access for a Muse device.

Bukan untuk: installing upstream Tailscale on an ordinary server, running a self-hosted Headscale control server, or configuring a generic VPN.

## Langkah kerja

1. Read `~/docs/devices/tailscale.md` **before** touching the network. It covers connection steps, supported commands, approvals, DNS, and network limits.
2. Use the bundled `/opt/hatch/bin/tailscale` CLI described there.
3. Check state with `status`, `ip`, and `ping <peer>` before changing anything.
4. Join or reconnect through the documented connector flow, not by installing a client.
5. Verify reachability with `tailscale ping <peer>` and resolve devices by MagicDNS name rather than memorising IPs.

```bash
/opt/hatch/bin/tailscale status
/opt/hatch/bin/tailscale ip -4
/opt/hatch/bin/tailscale ping peer-name
```

## Edge case

- `~/docs/devices/tailscale.md` missing → say so and stop; do not guess flags from upstream Tailscale.
- Connector not enabled in Muse → tell the user to enable it in Muse settings; do not install binaries as a workaround.
- Device shows in the tailnet but ping fails → check ACLs and whether the peer's client is online; ACL denials are a policy-owner decision, not something to bypass.
- Auth keys or node keys appear in output → never echo them into chat or logs.

## Guardrail

- Use the bundled CLI only; do not install the upstream client or start a separate `tailscaled` daemon.
- Do not change DNS, ACL, or approval settings outside the documented Muse flow.
- Do not claim connectivity from `status` alone; confirm with an actual `ping`.

## Kriteria selesai

- Device state and IP verified from CLI output.
- Peer reachability proven by a successful ping or a clear, reported blocker.
- No upstream install, daemon, or secret disclosure occurred.
