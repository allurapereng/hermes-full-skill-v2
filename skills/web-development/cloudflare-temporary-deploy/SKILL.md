---
name: cloudflare-temporary-deploy
description: "Use when deploying a Worker with no Cloudflare account."
version: 2.0.0
author: Hermes Agent
license: MIT
tags: [cloudflare, workers, wrangler, deploy, temporary-account]
triggers:
  - "minta deploy Worker ke URL live tanpa akun Cloudflare"
  - "sesi agen otonom butuh deploy lalu curl untuk verifikasi"
  - "butuh URL sementara untuk prototipe atau demo yang bisa diklaim"
  - "ingin merangkai loop tulis -> deploy -> verifikasi -> deploy ulang"
dependencies: [wrangler, node, npm]
metadata:
  hermes:
    category: web-development
    tags: [cloudflare, workers, deploy]
    related_skills: [publish-site, blocked-page-recovery, hma]
---

# Cloudflare Temporary Deploy Skill

Deploy a Cloudflare Worker to a live `workers.dev` URL with zero account setup, using `wrangler deploy --temporary`. Cloudflare provisions a throwaway account, deploys, and prints a claim URL valid for 60 minutes; unclaimed accounts auto-delete. This gives an agent a tight write → deploy → verify loop without any OAuth, signup, or token copy-paste.

The 60-minute limit is not a dead end: the section **Promoting a temporary Worker to a permanent account** below gives the token-based path — you do not have to claim the throwaway account. This skill still does not cover Cloudflare products beyond the temporary-account limits listed below.

## When to use

- **Ship agent-written code to a live URL** without first creating a Cloudflare account — "deploy this and give me a link".
- **Iterate in a background/autonomous session** where a browser OAuth step would be a hard stop.
- **Prototype or evaluate Workers** quickly with a throwaway, claimable target.
- **Build a self-verifying deploy loop** — deploy, `curl` the live URL, confirm output matches the code, redeploy.
- **Jalankan relay egress** dari IP lokal yang diblokir edge (lihat bagian relay di bawah).

**Bukan untuk:** produksi atau CI/CD (pakai akun permanen dengan `wrangler login` atau `CLOUDFLARE_API_TOKEN`; `--temporary` sengaja error bila ada kredensial); hosting jangka panjang (deployment dihapus setelah 60 menit bila tidak diklaim); produk Cloudflare di luar daftar batas akun sementara; review kode Worker itu sendiri (pakai skill bahasa/kerangka kerjanya).

## Prerequisites

- **Wrangler 4.102.0 or later.** This is the version that introduced `--temporary`. Earlier versions do not have it. Verify with `npx wrangler@latest --version`.
- **Node 18+ / npm** (or `npx`, `yarn`, `pnpm`). No global install needed — `npx wrangler@latest` works.
- **No Cloudflare credentials present.** `--temporary` only works when Wrangler is unauthenticated: no OAuth login, no `CLOUDFLARE_API_TOKEN` / `CLOUDFLARE_API_KEY` env var, no `~/.wrangler` / `~/.config/.wrangler` cached OAuth. Use the `terminal` tool's environment as-is; do not set those vars.
- Network egress to `cloudflare.com` and `workers.dev`.
- Using `--temporary` accepts Cloudflare's Terms of Service and Privacy Policy.

## Langkah kerja

1. Pastikan tidak ada kredensial Cloudflare: cek env `CLOUDFLARE_*` dan jalankan `npx wrangler@latest whoami`. Bila sudah login dan memang tidak ingin memakai akun itu, `npx wrangler@latest logout` (hanya bila operator meminta deploy sekali pakai).
2. Pastikan versi `>= 4.102.0` dengan `npx wrangler@latest --version`.
3. Siapkan `wrangler.toml`/`wrangler.jsonc` minimal (`name`, `main`, `compatibility_date`). Untuk aset statis, arahkan `assets.directory`.
4. Deploy: `npx wrangler@latest deploy --temporary`. Keluaran memuat `Account: <nama> (created|reused)`, `Claim within: 60 minutes`, `Claim URL`, dan URL `*.workers.dev`.
5. Simpan URL live + claim URL ke berkas mode 0600 terpisah (claim token setara kredensial); jangan cetak ke transkrip bersama.
6. Verifikasi: `curl -sS <live_url>` dan bandingkan body dengan yang dihasilkan kode. Ulangi setelah perubahan — akun yang sama dipakai ulang (`(reused)`), URL tetap.
7. Bila operator ingin mempertahankan: buka claim URL (atau pakai jalur token di `references/promoting-a-temporary-worker-to-a-permanent-.md`).

## Quick Reference

| Step | Command |
|---|---|
| Check version (need 4.102.0+) | `npx wrangler@latest --version` |
| Deploy (no account) | `npx wrangler@latest deploy --temporary` |
| Deploy + parse URLs | `npx wrangler@latest deploy --temporary 2>&1 \| python scripts/parse_deploy_output.py` |
| Verify live | `curl -sS <live_url>` |
| Clear cached temp account | `npx wrangler@latest logout` |

Catatan perilaku dari dokumentasi: Wrangler menyimpan kredensial sementara di direktori konfigurasi global milik user OS saat ini — jangan bagikan direktori itu antar-user platform. `wrangler login` maupun `wrangler logout` menghapus akun sementara yang di-cache. Platform backend yang mengontrol provisioning dapat memakai REST API `api.cloudflare.com/client/v4/provisioning/previews` alih-alih Wrangler.

### Temporary account product limits

| Product | Limit on a temporary account |
|---|---|
| Workers | Deploys to `workers.dev` |
| Static Assets | Up to 1,000 files, 5 MiB each |
| KV | Allowed |
| D1 | 1 database, 100 MB per DB / 100 MB total |
| Durable Objects | Allowed |
| Hyperdrive | 2 configs, 10 connections |
| Queues | Up to 10 |
| SSL/TLS certs | Allowed |

## Contoh

```bash
# 1) pastikan belum login dan versi cukup
env | grep -i '^CLOUDFLARE_' || true
npx wrangler@latest --version

# 2) deploy tanpa akun
npx wrangler@latest deploy --temporary 2>&1 | tee /tmp/wrangler-temp.log

# 3) ambil URL live dan claim URL, simpan terpisah
grep -oE 'https://[a-z0-9.-]+\.workers\.dev' /tmp/wrangler-temp.log | tail -1 > /tmp/live-url.txt
grep -oE 'https://dash\.cloudflare\.com/claim-preview\?claimToken=[A-Za-z0-9_-]+' /tmp/wrangler-temp.log > /tmp/claim-url.txt
chmod 600 /tmp/claim-url.txt

# 4) verifikasi nyata
curl -sS "$(cat /tmp/live-url.txt)"
```

## Using the Worker as an egress relay (clean exit for a blocked local IP)

When your own egress IP is edge-blocked (Cloudflare error 1006/1020, datacenter-ASN rule, geo rule), a Worker is a cheap second
network: the fetch runs from Cloudflare's edge, not from your host. Deploy a relay Worker (token-guarded, returns
`{status, headers, body}`) and point the local client at it; keep the URL + token in a 0600 config file and the claim URL in a
separate 0600 file, never in a shared transcript. See `references/egress-relay.md` for the Worker source and the client recipe.

Rules that keep this honest and working:
- **Guard the relay with a token** (query param or JSON body) and validate it in the Worker before fetching. An unguarded URL is an
  open proxy that someone else will abuse in your name.
- **A browser-like `User-Agent` is mandatory on the client call.** Plain `urllib`/`requests` to `*.workers.dev` answers
  `403 Forbidden` (Cloudflare's own bot check) even when the Worker is healthy — set UA + `Accept` and it works.
- **Know the two classes it cannot fix.** Owner-side hard bans (the origin returns error-1006 to the Worker too) and JavaScript
  challenges. For those, fall back to a real browser (see the relay chain in the blocked-page skills) or accept the host as
  BLOCKED — never write it up as "clean".

## Edge case

- **Sudah login satu akun**: `--temporary` gagal; jangan diam-diam logout bila sesi itu dipakai pekerjaan lain — pakai user/konfigurasi terpisah atau tanya operator.
- **Kredensial tersisa di cache**: `~/.wrangler` atau `~/.config/.wrangler` masih menyimpan OAuth; bersihkan dengan `wrangler logout`.
- **Claim URL kedaluwarsa (>60 menit)**: deployment dihapus. Redeploy `--temporary` untuk mendapat akun + claim URL baru; jangan menulis "sudah klaim" bila belum ada konfirmasi dashboard.
- **Aset statis >1.000 berkas atau satu berkas >5 MiB**: batas akun sementara; kecilkan bundel atau pindah ke akun permanen.
- **D1/KV/Queues**: didukung terbatas; cek tabel batas sebelum menjanjikan fitur.
- **Relay tanpa token**: jadi open proxy; wajib token + validasi di Worker.
- **`urllib`/`requests` ke `*.workers.dev` 403**: set `User-Agent` dan `Accept` seperti browser.
- **Versi Wrangler baru (4.10x)**: flag dan format keluaran bisa berubah; andalkan parser `scripts/parse_deploy_output.py --selftest` sebelum parsing buta.

## Guardrail

- Jangan menaruh claim token, token relay, atau kredensial sementara di transkrip/log yang dibagikan; berkas 0600.
- Jangan mengklaim deployment "permanen" sebelum claim URL dibuka dan akun terkonfirmasi.
- Jangan memakai `--temporary` untuk layanan produksi atau CI; pakai akun permanen.
- Hanya deploy kode yang sudah diperiksa; Worker berjalan di edge dengan kredensial yang diberikan Cloudflare.
- Jangan menghapus atau logout kredensial Cloudflare milik operator tanpa diminta.

## Kriteria selesai

- [ ] `npx wrangler@latest --version` mengembalikan `>= 4.102.0`.
- [ ] `deploy --temporary` mencetak URL `workers.dev` dan claim URL; keduanya tersimpan (claim URL 0600).
- [ ] `curl -sS <live_url>` mengembalikan body yang sama dengan yang dihasilkan kode.
- [ ] Deploy kedua melaporkan `(reused)` dan URL tidak berubah.
- [ ] `scripts/parse_deploy_output.py --selftest` lulus (bila skrip dipakai).

## Verifikasi

- Jalankan `scripts/parse_deploy_output.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/promoting-a-temporary-worker-to-a-permanent-.md` — Promoting a temporary Worker to a permanent account
- `references/pitfalls.md` — Pitfalls
- `references/how-to-run.md` — How to Run
- `references/egress-relay.md` — Worker relay + resep klien

## Sumber

- `https://developers.cloudflare.com/workers/platform/claim-deployments/` — alur `wrangler deploy --temporary`, Wrangler 4.102.0+, claim URL 60 menit, cache akun, REST API provisioning (dibuka 2026-12-21).
- `https://developers.cloudflare.com/changelog/post/2026-06-19-temporary-accounts-for-agents/` — pengumuman 19 Jun 2026: daftar produk yang didukung akun sementara (dibuka 2026-12-21).
- `https://blog.cloudflare.com/temporary-accounts` — latar "write → deploy → verify" untuk agen dan batas 60 menit (dibuka 2026-12-21).
