---
name: stripe-link-cli
description: "Bayar pembelian agen lewat Stripe Link CLI dan SPT."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [payments, stripe, link, spt, checkout, agent-payments]
triggers: ["bayar pakai Stripe Link", "link-cli beli", "shared payment token", "checkout agen"]
dependencies: [nodejs, "@stripe/link-cli", link-account]
metadata:
  hermes:
    category: payments
    requires_toolsets: [terminal]
---

# Stripe Link CLI Skill

Wraps [@stripe/link-cli](https://github.com/stripe/link-cli) so Hermes can complete purchases on the user's behalf using one-time-use virtual cards or Shared Payment Tokens (SPT). Every spend is gated by an in-app approval in the Link mobile/web app — Hermes cannot self-approve.

US-only at the moment (Link account requirement). Windows is not supported by the upstream CLI — this skill is gated `[linux, macos]`.

## When to Use

Trigger phrases:

- "buy X", "pay for X", "make a purchase", "complete checkout"
- "get me a card", "I need a payment method"
- "log in to Link", "connect my Link wallet"
- HTTP 402 response from a merchant API with `www-authenticate: ... method="stripe"`

If the user wants a paid API call (HTTP 402, no checkout form), the `card` path is wrong — use SPT via this same skill, or hand off to the `mpp-agent` skill.

Bukan untuk: pembayaran HTTP 402 murni tanpa metode Stripe (`mpp-agent` / `x402-client`), atau
pembuatan kartu uji (`card-list-generation-validation`, dibekukan).

## Prerequisites

- Node.js 20+ available on `PATH` (`node --version`)
- US-based (Link account requirement)

The Link account, payment method, and spend-approval app do NOT need to be set up before Hermes attempts to pay — the CLI walks the user through them on first run:

- A Link account at https://app.link.com — created/linked during first `link-cli` auth
- At least one payment method — added during first run at https://app.link.com/wallet
- The Link mobile/web app — opened to approve the first spend request when it's made

No env vars required — auth state is stored locally by the CLI under its own config directory.

## Install

Install once, globally:

```
npm install -g @stripe/link-cli
```

Or invoke ad-hoc via `npx @stripe/link-cli`. The skill below uses the installed `link-cli` form.

## How to Run

All commands run through the `terminal` tool. The CLI auto-detects non-TTY callers and emits compact `toon` output by default — fine for the model. Pass `--format json` if a step needs structured fields.

Discover commands: `link-cli --llms-full`.
Get a command's schema before invoking: `link-cli <command> --schema`.

## Procedure

- `references/procedure.md`
## Kemampuan & bentuk keluaran (link-cli 1.7.1, repo MIT)

- **Agent payments:** kredensial sekali-pakai untuk pembelian sekali maupun berulang; kartu asli
  tidak pernah diberikan ke agen. Setiap pengeluaran butuh persetujuan di app Link.
- **Shared Payment Token (SPT):** untuk penjual yang menerima pembayaran programatif — lewat API
  mereka atau lewat Machine Payments Protocol (MPP). Ini jalur untuk `mpp pay`.
- **Checkout:** halaman Stripe memakai WebMCP supaya agen bisa menyelesaikan checkout.
- **Financial insights:** membaca data transaksi/saldo/rekening via Financial Connections.
- Keluaran `toon` kompak secara default untuk pemanggil non-TTY; `--format json|yaml|md|jsonl` bila
  butuh field terstruktur. `link-cli --llms-full` = daftar perintah; `link-cli <cmd> --schema` = skema.
- `link-cli serve` mengekspos CLI sebagai endpoint MCP lewat HTTP (selain `--mcp` via stdio).
- SDK resmi: `@stripe/link-sdk` 3.3.1 (Node, untuk membangun agen) dan `@stripe/link-integrations-eve`;
  CLI tetap jalur tercepat untuk satu pembelian.
- Restriksi geografis & pembayaran berlaku (README: "See Restrictions"); jangan menjanjikan harga/
  ketersediaan sebelum `link-cli` membalas sukses.

## Optional: run as an MCP server instead

`@stripe/link-cli --mcp` exposes the same commands as MCP tools over stdio. To register it with Hermes' native MCP:

```
hermes mcp add stripe-link --command "npx" --args "@stripe/link-cli --mcp"
```

Then `hermes mcp list` should show `stripe-link`. The same approval rules apply — MCP doesn't bypass the Link app approval step.

## Pitfalls

- `references/pitfalls.md`
## Verifikasi
```
link-cli --version && link-cli auth status
```

Exit code 0 means installed and logged in.

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Verifikasi ulang

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
