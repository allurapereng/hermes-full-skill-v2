---
name: mikrotik-performance
description: 'Use when RouterOS lags or CPU is high; size queues.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [mikrotik, routeros, qos, queue, dns, cpu, lag]
triggers:
  - "router lag / wifi berat / gaming rubber-band"
  - "CPU tinggi di RouterOS tanpa lonjakan trafik"
  - "mau mengubah DNS, queue, fasttrack, atau hotspot"
dependencies:
  - routeros-6.49 atau 7.x (target ukur: CCR1009, ROS 6.49.23)
  - scripts/audit_lag.py
  - references/
metadata:
  hermes:
    category: devops
---

# MikroTik Performance — DNS, CPU, Queue, Lag

Router target (measured 2026-11-30): CCR1009-7G-1C-1S+ · ROS 6.49.23 · 8 core · CPU 45–65 % ·
741 simple queue · 37 filter · PPPoE 341 · hotspot 393 · uplink 1 Gbit · **port 53 open**
(allow-remote-requests=yes, no firewall rule) · cache-size 9900 KiB · queue type default = pfifo.

## When to use

- clients say "wifi berat / lag", pages slow, gaming rubber-bands
- CPU on the router stays high with no obvious traffic spike
- a change is being planned to DNS, queues, fasttrack or hotspot and you want the cost first

Bukan untuk: mengubah batas ISP/PPPoE pelanggan (`mikrotik-isp-tuning`), membangun panel monitoring (`mikrotik-monitoring-panel`), operasi login hotspot (`mikrotik-netops`), atau memperbaiki server yang lambat karena CPU container (`vps-housekeeping-and-resource-audit`).

## Langkah kerja

1. Jalankan `scripts/audit_lag.py --config <setelan.json>` (read-only). Simpan JSON + ringkasan satu layar.
2. Cocokkan gejala dengan satu baris ringkasan: DNS (cache/hit), queue (jumlah & type), CPU (profile), conntrack, interface drops.
3. Baca reference yang cocok (`dns.md`, `queues.md`, `cpu.md`, `fasttrack.md`, `conntrack.md`) — setiap rekomendasi di sana menyertakan rollback.
4. `ping` kandidat resolver DARI router sebelum menyalahkan forwarder (`/ping address=1.1.1.1 count=4`).
5. Terapkan satu perubahan saja sebagai paste block + baris rollback; canary 1 profile / ±100 user.
6. Ukur ulang dengan perintah yang sama 2×; angka harus berubah ke arah yang dijanjikan, bukan hanya "terasa lebih cepat".

## Rule zero

Measure before touching. Every number below comes from a command, not from an opinion.
Any command that changes the router is written in `references/` as a paste block **with rollback**;
no script in this skill writes to a router.

## First-pass audit (one command, read-only)

Run `scripts/audit_lag.py --config <setelan.json>` before reading any reference. It snapshots
(resource, DNS, queue counts and types, filter/mangle/NAT, conntrack, interfaces, PPP/hotspot
profiles, logs) to JSON and prints a one-screen summary. Every later decision cites one of its lines.
It never writes to the router — `jalankan()` calls only `/print` and `/ping`.

**Ping the candidate resolvers FROM THE ROUTER** before judging the DNS forwarders
(`/ping address=1.1.1.1 count=4`). A forwarder that looks wrong in config is often already the
fastest path; the fault is usually that clients bypass the cache, not that the upstream is slow.

## Sizing a queue buffer (pfifo-limit) without guessing

`pfifo-limit` is counted in **packets**, so standing queue time depends on the rate of that queue:

```
1 packet (1500 B) = 12 kbit
queue delay (ms)  = limit × 12 ÷ rate (Mbps)

limit 50  → 86 ms @7 Mbps · 60 ms @10 · 40 ms @15 · 15 ms @40
limit 300 → 720 ms @5 Mbps · 360 ms @10   ← hotspot-default factory value
limit 30  → 51 ms @7 Mbps · 24 ms @15 · 12 ms @40
```

Do not simply take the smallest number: the buffer must still hold one **BDP** (bandwidth-delay product)
or TCP stalls and throughput drops. `BDP_packets ≈ rate(Mbps) × RTT(ms) ÷ 12`, e.g. 7 Mbps at 40 ms ≈ 23
packets, 15 Mbps at 40 ms ≈ 50.

| Customer rate | pfifo-limit | Standing queue |
|---|---|---|
| ≤ 15 Mbps | **30** | 24–51 ms |
| 20–40 Mbps | **40** | 12–32 ms |
| 100 Mbps+ | **50** (default) | 6 ms |
| hotspot (many small clients) | **40** (not 300) | ~100 ms @5 Mbps |

One number for every PPP profile is acceptable: **30** stays under ~55 ms at the slowest 7 Mbps plan
and still covers the BDP. Never go to 10–15 on plans above 10 Mbps — that is below the BDP and caps speed.

Verify on the router, not on paper: `ping 1.1.1.1 count=20 interval=0.2` while a client downloads at
full rate. Delay stays under ~30 ms → the buffer is right. Delay still 100 ms+ with limit=30 → the
queue is **not** the bottleneck; the uplink is unshaped (see the first pitfall) and no pfifo number fixes it.

## Pagar (hard gates)

- Every command must be valid on ROS **6.49**. Anything v7-only (use-doh-server variants,
  `match-subdomain`, `/ip/dns/cache` object, `mq-pfifo` tuning, CAKE/fq-codel) is marked as such
  in the references and must not be pasted into 6.49.
- Never `allow-remote-requests=no` to "close" DNS — that kills client resolution and the hotspot
  login page. Close with firewall rules from an address-list instead.
- Never enable fasttrack while per-client queues must keep working; if both are needed, exclude the
  shaped address-list and prove rate limits still bind (queue counter must stop at max-limit).
- `action=drop` naked in `chain=input` kills DHCP (67/68) and PPPoE keepalive → clients land on
  169.254.x.x. Always scope: accept established/related, allow DNS only from LAN list, then drop.
- Every change ships as a paste block + rollback lines + "test on one profile / canary 100 users".
- Jangan pernah menempel blok perintah yang belum dibaca ulang terhadap output `/system resource print` — versi 6.49 dan 7.x berbeda sintaks.

## Verified command set (ROS 6.49)

```
/system resource cpu print interval=1
/tool profile
/ip dns print
/ip dns cache print count-only
:put [/queue simple print count-only]
/queue simple print stats
/queue type print
/ip firewall connection print count-only
/ip firewall connection tracking print
/ip firewall filter print stats
/interface monitor-traffic interface=sfp1G once
/interface ethernet print stats
/python free socket probe for port 53 (see references/firewall-dns-guard.md)
```

## Pitfalls

- **FastTrack melewati simple queue.** Dokumentasi RouterOS 7.26 menulis eksplisit: "simple queues do not limit FastTracked connections"; konfigurasi default punya rule FastTrack untuk established. Kalau queue tidak menahan apa pun, cek `/ip firewall filter print where action=fasttrack-connection` sebelum menyetel ulang `pfifo-limit`.
- **Queue pertama yang cocok menang.** Simple queue dievaluasi berurutan dari atas; paket masuk ke queue pertama yang target-nya cocok dan melewati sisanya. Urutan baris adalah bagian dari konfigurasi.
- **Sumber dan tujuan di dalam target yang sama** membuat semua paket koneksi dihitung sebagai download dan batas upload tidak berlaku (manual 7.26). Jangan taruh kedua ujung trafik dalam satu queue.
- **v7 vs 6.49**: `CAKE`, `fq-codel`, `mq-pfifo`, `/ip/dns/cache` object, dan `use-doh-server` bukan milik 6.49 — tandai dan jangan tempel.
- **Angka `pfifo-limit` terlalu kecil** di plan > 10 Mbps memotong throughput karena di bawah BDP; gejala "speed turun setelah tuning" datang dari sini.
- **DNS terasa lambat walau forwarder benar**: klien bypass cache (pakai DNS 8.8.8.8 sendiri) — perbaiki lewat NAT redirect, bukan dengan mengganti upstream.

## Verifikasi

- Jalankan `scripts/audit_lag.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Kriteria selesai

- [ ] Ringkasan `audit_lag.py` tersimpan dan angka sebelum/sesudah tercatat.
- [ ] Hanya satu perubahan yang diterapkan, dengan baris rollback.
- [ ] Ping dari router sesudah perubahan ≤ ~30 ms saat unduhan penuh (atau penyebab lain disebut).
- [ ] Perintah dijalankan ulang 2× dan hasilnya konsisten.
- [ ] Verifikasi terhadap keterbatasan versi (6.49 vs 7.x) disebut di laporan.

## Sumber

- https://manual.mikrotik.com/docs/firewall-and-quality-of-service/queues/queue-size — `pfifo`/`mq-pfifo`/`red` menghitung paket; minimum 1.
- https://manual.mikrotik.com/docs/firewall-and-quality-of-service/queues/simple-queue — urutan evaluasi, aturan sumber+tujuan, FastTrack melewati simple queue.
- https://manual.mikrotik.com/docs/cli-reference/tool/profile — `/tool profile` untuk profil CPU.
- https://manual.mikrotik.com/docs/introduction — manual RouterOS 7.26 (dirujuk sebagai pembanding, bukan pengganti 6.49).

## References

`dns.md` · `firewall-dns-guard.md` · `mss-clamp.md` · `cpu.md` · `queues.md` · `fasttrack.md` · `conntrack.md` ·
`hotspot-tuning.md` · `pppoe-profiles.md` · `wifi-clients.md` · `lag-checklist.md`

Scripts: `scripts/audit_lag.py` (read-only snapshot + summary — run this first).

Each reference ends with **"## Yang ditolak"** — claims that were checked and rejected, so the next
session does not re-import them as facts.

## Detail references
- `references/pitfalls-symptom-cure.md` — Pitfalls (symptom → cure)
- `references/decision-procedure-ordered-by-measured-impac.md` — Decision procedure (ordered by measured impact on this box)
