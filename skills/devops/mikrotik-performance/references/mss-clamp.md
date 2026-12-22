# MSS clamp on PPPoE — the first check when "browsing is heavy"

## Symptom pattern

Clients say pages hang, images stall, some sites never open — while **ping is clean** (5–20 ms),
speedtest shows the promised rate, and interface counters report `rx-error=0 tx-error=0`,
`rx-drop=0 tx-drop=0`. Raising the package makes it worse, not better.

## Mechanism

PPPoE carries a 8-byte header, so the link MTU is **1480** while the LAN and the network behind the
ISP are 1500. A server that sends a 1500-byte packet gets it dropped at the tunnel, the SYN/data
retransmits, and the browser sits on a timeout for seconds. Small packets (ping, DNS, TLS hello) pass
— which is why the router looks healthy.

## Verify (read-only, 3 commands)

```
/ip firewall mangle print                       # count rules with action=change-mss
/interface print                                # PPPoE profiles at mtu=1480
/ping 8.8.8.8 size=1472 do-not-fragment=yes count=3
```

Interpretation:

| Result | Meaning |
|---|---|
| `change-mss` rules **0** (or all `disabled`) + MTU 1480 | **Fault present.** Nothing clamps; full-size packets die. |
| mangle has 40 rules but **all disabled** | Same fault — a disabled rule clamps nothing. Count `disabled=false`, not total. |
| big-packet ping fails while small ping works | Confirms the MTU black hole independently. |
| clamp exists and STILL hangs | Go to DNS (`dns.md`) and `udp-timeout`; the clamp is not the fault. |

## Paste block (ROS 6.49)

```
# clamp every TCP handshake crossing the router (idempotent: check first with /ip firewall mangle print)
/ip firewall mangle add chain=forward protocol=tcp tcp-flags=syn action=change-mss \
    new-mss=1400 passthrough=yes comment="MSS clamp PPPoE 1480"

# proof it is active and counting
/ip firewall mangle print stats
```

**Rollback**

```
/ip firewall mangle remove [find comment="MSS clamp PPPoE 1480"]
```

1400 is safe: 1400 + 20 (IP) + 20 (TCP) = 1440 ≤ 1480. Never clamp to 1480 — that leaves no room for
timestamps/options and the same black hole returns.

## Order of work when a router "feels slow"

1. MSS clamp (this file) — cheapest, biggest effect, no queue or profile touched.
2. `udp-timeout` back to 30s — QUIC/HTTP-3 stops being torn down every few seconds.
3. NAT masquerade scoped to the uplink (`out-interface`), catch-all disabled.
4. Close the open DNS resolver (`firewall-dns-guard.md`) and normalise `cache-max-ttl` (3h is too long
   for CDN IPs — 30m is enough).
5. Queue hygiene (`queues.md`): hundreds of simple queues is a per-packet cost, migrate to tree + PCQ.

Do not start with the queue count or CPU. A 90 % CPU reading on a box with 700+ simple queues is the
*consequence* of the path length, not the cause of slow pages.

## Yang ditolak

- **"Naikkan CPU / ganti router"** — rejected: the same config with zero clamp fails on any hardware;
  the packet never arrives regardless of CPU headroom.
- **Fasttrack as a cure** — rejected: fasttrack bypasses queues and mangle, so it silently voids
  per-client rate limits on a shaped network (see `fasttrack.md`).
- **Raising `pfifo-limit`** — rejected: a larger buffer holds more full-size packets that still get
  dropped at the tunnel; it adds standing delay without fixing the black hole.
- **Clamping on `chain=input`** — rejected: the traffic that matters is forwarded, not destined to the
  router; input-chain clamp only affects the router's own connections.
