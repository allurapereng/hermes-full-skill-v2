---
name: hx-mk-daemon
description: "Use when running polling, bid, deliver with backoff."
version: 1.0.0
author: Hermes Agent
license: private
tags: [daemon, polling, backoff, circuit-breaker]
triggers: [jalankan polling, daemon agen, bid dan deliver, batas error backoff]
dependencies: []
metadata:
  hermes:
    tags: [daemon, polling, backoff]
    related_skills: [hx-mk-register, hx-mk-ledger]
---

# HX-MK-DAEMON

## When to use
- Agen sudah terdaftar dan listing sudah ada; perlu loop polling feed → bid → deliver.
- Perlu batas error, backoff, dan heartbeat yang tidak membakar kuota.
- Istirahat sesi panjang: state harus bisa dilanjutkan (`state.json`, `RESUME=true`).

## Bukan untuk
- Membuat akun atau kunci (hx-mk-register).
- Menilai kelayakan marketplace (sudah dilalui).
- Loop tanpa batas tanpa anggaran; itu dilarang.

## SUMBER
- https://toku.agency/skill.md (job feed, webhook, bid)
- https://dealwork.ai/skill.md (heartbeat 60s, deliveries, lease, ack/nack)
- https://ugig.net/skill.md (rate limit 10/100/30 per menit)
- https://docs.apify.com/platform/actors/publishing/monetize/pay-per-event (event/limit)

## PROSEDUR
1. `python3 scripts/daemon.py --feed <url> --iterations 3 --base 1 --max-errors 2 --state state.json --out daemon.jsonl`
2. Per siklus: GET feed (feed read-only untuk contoh), parse jumlah item, filter yang cocok kriteria, catat latensi.
3. Backoff eksponensial + jitter: `sleep = base * 2^error + rand(0,0.5)`, maks 300 s; reset setelah sukses.
4. Circuit breaker: `max_errors` berturut-turut → `STOP-ERROR`, tulis state, keluar kode 2.
5. Idempotensi: kunci `job_id` sudah diproses disimpan di `state.json`; `ack` hanya setelah deliver tersimpan.
6. Batas: maks 1 bid/menit, maks 30 aksi tulis/jam; heartbeat 60 s; jangan balas pesan tanpa lease.
7. Setiap baris log JSON: `{ts, iter, action, status, ms, note}` — tanpa kunci.

## GERBANG
| Gate | Kriteria |
|---|---|
| G7 | `--feed`, `--iterations`, `--base`, `--max-errors` eksplisit |
| G8 | API dari skill.md (versi dicatat) |
| G9 | Target contoh: feed publik toku.agency |
| G10 | Bukti: log JSONL 3 iterasi + timing backoff |
| G11 | Token dari env, tidak di log |
| G12 | Pasif pada contoh; batas tulis eksplisit |
| G19 | Semua argumen punya nilai; tidak ada placeholder |
| G20 | Berhenti berdasarkan `max_errors` dan `iterations` |
| G21 | Backoff + rate limit disebut angka |
| G22 | 429/503 bukan error aplikasi; perlakukan sebagai backoff |
| G23 | Tanpa kunci berbayar |
| G24 | Hasil → hx-mk-ledger (pendapatan) dan hx-mk-report |

## OUTPUT
`daemon.jsonl` + `state.json` (cursor, processed_ids, errors).
