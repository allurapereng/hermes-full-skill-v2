# Decision procedure (ordered by measured impact on this box)

## Decision procedure (ordered by measured impact on this box)

0. **Is there an MSS clamp for PPPoE?** — `/ip firewall mangle print` and count the `change-mss` rules.
   MTU 1480 on PPPoE with **zero** clamp rules = every full-size packet is dropped silently; pages hang
   and images stall while ping and speed tests look perfect. On a "browsing feels heavy" complaint this
   is checked BEFORE CPU and BEFORE DNS: `references/mss-clamp.md`.
1. **Where does CPU go?** — `/system resource cpu print interval=1` and `/tool profile`.
   One core pinned at high load with others idle = a process/IRQ problem, not traffic.
   Read cost table: `references/cpu.md`.
2. **Is DNS a free amplifier?** — `/ip dns print`; port 53 open to the internet?
   Open resolver invites floods and pays CPU for strangers. Close it without breaking clients:
   `references/firewall-dns-guard.md` (address-list + rule order + external proof script).
   Cache sizing arithmetic and chatty-domain pruning: `references/dns.md`.
3. **How many queues exist?** — `:put [/queue simple print count-only]`. On this router 741.
   Simple queues are matched per packet in order; a tree with PCQ is a handful of entries.
   Migration path with rollback: `references/queues.md`.
4. **Is fasttrack silently voiding the rate limits?** — fasttracked packets skip queues, mangle and
   most filters. On a box with per-client queues, fasttrack is usually *wrong*:
   `references/fasttrack.md`.
5. **Conntrack pressure?** — `count-only`, per-client tally, timeouts, NAT scoping:
   `references/conntrack.md`.
6. **Hotspot is heavy?** — servlet/redirect chain, walled-garden lists, cookie reuse:
   `references/hotspot-tuning.md`.
7. **PPPoE profiles feel slow?** — burst math, limit-at vs max-limit, which queue type:
   `references/pppoe-profiles.md`.
8. **Client-side "heaviness"?** — what a router can do (rate-limit, DNS cache, broadcast
   suppression, per-IP connection caps) and what only the AP can: `references/wifi-clients.md`.
9. **Still laggy?** — run the 12-check ladder in order, each with a threshold:
   `references/lag-checklist.md`. Ends with the "first 30 minutes" evidence block to run
   before changing anything.

