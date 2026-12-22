# Pitfalls (symptom → cure)

## Pitfalls (symptom → cure)

- **Speed was raised and it buffers MORE** → the uplink itself is never shaped; only per-client
  queues exist, so the sum of all max-limits far exceeds the link and the queue overflows into the
  modem/ISP buffer (hundreds of ms). Cure: one aggregate shaper on the uplink
  (`/queue tree add name=UP parent=<uplink> max-limit=90-95% queue=pcq-...`), then prove it with
  ping under 3 parallel downloads. Raising packages is not a fix — it fills the link faster.
- **Buffer far larger than the link can drain** → a queue type with `pfifo-limit=200-300` holds
  300-450 KB; at 5-10 Mbps that is 360-720 ms of standing queue. Cure: drop the limit to 50 on the
  types used by customer queues (hotspot-default, ethernet-default), keep `default-small` as-is.
- **CPU high, traffic normal** → check `/tool profile` first; many simple queues is a per-packet cost,
  not a throughput problem. Cure: tree + PCQ, not a faster uplink.
- **Pages slow but ping fine** → first check MSS, not DNS: on a PPPoE link (MTU 1480) with no active
  `change-mss` rule, full-size packets vanish and pages hang while ping/speedtest stay clean.
  Cure: clamp to 1400 (`references/mss-clamp.md`). Only after the clamp exists blame DNS: cold cache,
  wrong forwarder, or hotspot intercepting 53 — cure: forwarder pinned by `ping` RTT, cache tuned,
  clients forced to router DNS.
- **Every page takes seconds after the first paint** → `udp-timeout` left at 4s (factory 10s) breaks
  QUIC/HTTP-3 repeatedly, so the browser falls back to TCP on every navigation. Cure:
  `/ip firewall connection tracking set udp-timeout=30s`.
- **Masquerade has no `out-interface`** → one generic srcnat rule evaluates for every packet while the
  more specific rules sit `disabled`. Cure: enable the rule that names the uplink, disable the catch-all,
  and prove with `/ip firewall nat print stats`.
- **Rate limit "does nothing"** → a fasttrack rule is active. Cure: exclusion list or remove fasttrack.
- **Client can't get IP after a firewall edit** → the DNS guard rules landed above
  `established/related` or a naked drop hit DHCP. Cure: rollback block in the same reference.
- **Setiap perintah lewat klien API balas `'NoneType' object has no attribute 'write'`** → socket belum dibuka;
  kelas `RouterosAPI` butuh `.buka()` (atau `with`) sebelum `.jalankan()`, dan `tutup()` sesudahnya. Jangan
  menyimpulkan "API mati" dari galat ini — uji `socket.create_connection((host, port))` dulu. Satu koneksi per
  perintah lebih aman: galat `no such command or directory (wireless)` dan `koneksi kotor (balasan sebelumnya
  tidak habis)` muncul saat socket dipakai ulang setelah balasan yang tidak habis dibaca.
- **Query bernama di ROS 6** → `api.jalankan('/interface/print', '=stats=', '?name=OLT')` bekerja dan
  mengembalikan `rx-byte`/`tx-byte`; gaya ROS 7 (`find where …`, `$var`) ditolak. Untuk statistik interface
  tertentu ini jauh lebih ringan daripada menarik seluruh tabel.
- **Operator says "jangan salahkan CPU"** → treat that as a scope instruction, not a hypothesis: CPU is the
  symptom. Answer with the packet-path causes in measured order (MSS clamp → queue count → open resolver →
  udp-timeout → NAT scoping), each with the number read from the router, and put the CPU figure in one line
  labelled "akibat", not as the diagnosis. A page that hangs while ping is clean is never a CPU problem.
- **`dropped=0` yet lag** → saturation shows as rate pinned at 99–104 % of max-limit, not as drops.

