---
name: stripe-projects
description: 'Provision SaaS + sinkron kredensial lewat Stripe CLI.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [stripe, provisioning, cli, dotenv, vault, billing, saas]
triggers:
  - "provision provider lewat Stripe Projects"
  - "stripe projects init / add / rotate / env --pull"
  - "sinkron kredensial SaaS ke .env"
  - "batasi billing Stripe Projects per provider"
dependencies: [stripe-cli, stripe-projects-plugin, git]
metadata:
  hermes:
    category: payments
    requires_toolsets: [terminal]
    related_skills: [stripe-link-cli, x402-seller-endpoint, mpp-agent]
---

# Stripe Projects Skill

Wraps the [Stripe Projects](https://projects.dev) CLI plugin so Hermes can provision SaaS services
(Neon, Supabase, Vercel, Twilio, Clerk, PostHog, OpenRouter, ...), generate and sync credentials into
the user's `.env`, and manage billing across providers from one place.

Gated `[linux, macos]` while the broader payments cluster matures on Windows. The Stripe CLI itself
is cross-platform; this gate is a posture for the cluster, not a hard limit.

> **Status 2026-12-21:** plugin masih **developer preview** - perintah/flag bisa berubah.
> Selalu cek `stripe projects --help` atau `stripe projects <cmd> --help` untuk versi terpasang.

## When to Use

- "set up <provider>", "provision <Neon|Supabase|Vercel|Twilio|...>", "create a database"
- "give me a <Postgres|Redis|Twilio number|...> for this project"
- "manage my stack credentials", "rotate this key", "upgrade my plan", "pull env ke .env"
- "what providers can I add?", "cari provider untuk <kategori>"
- "batasi pengeluaran Stripe Projects ke $X/bulan"

- Bukan untuk: membayar pembelian/invoice lewat Stripe Link (`stripe-link-cli`); menerbitkan
  endpoint berbayar x402 (`x402-seller-endpoint`); mengelola langganan Stripe biasa (dashboard Stripe,
  bukan skill ini).

If the user already has a provider account, connect it with `stripe projects link <provider>` before
`add`. Existing resources (database/Vercel project yang sudah jalan) umumnya **tidak** bisa diimpor;
yang didukung adalah provisioning resource baru.

## Prerequisites

- Stripe CLI + plugin `projects` (`stripe plugin install projects`)
- Akun Stripe (CLI memandu login/registrasi di browser)
- `git` terpasang - `init` menulis ke `.gitignore` dan membuat `AGENTS.md`

## Install

```bash
# macOS (Homebrew)
brew install stripe/stripe-cli/stripe && stripe plugin install projects

# Linux / npm (lintas platform)
npm install -g @stripe/cli@latest && stripe plugin install projects
# upgrade plugin yang sudah ada
stripe plugin upgrade projects
```

Untuk skill agen (opsional): `npx skills add https://github.com/stripe/ai --skill stripe-projects -y -g`.

## How to Run

Semua perintah lewat `terminal` dari **root proyek** (CLI menulis `.env` dan `.projects/` ke CWD).

## Procedure

### 1. Initialize the project

```bash
cd <project-root>
stripe projects init [project-name]
```

Membuat: `.projects/state.json` (aman di-commit), `.projects/state.local.json` (jangan),
`.projects/vault/vault.json` (terenkripsi, jangan), `.env` (plaintext, jangan), `AGENTS.md`
(konteks provider untuk agen), dan **menambahkan path kredensial ke `.gitignore` otomatis**.

### 2. Discover providers / services

```bash
stripe projects catalog                 # semua provider (70 per 2026-12)
stripe projects catalog supabase        # layanan + tier + harga
stripe projects catalog supabase --json # untuk parsing
stripe projects search database         # cari per kata kunci
```

### 3. Add a service

```bash
stripe projects add <provider>/<service>
# contoh: supabase/project, vercel/project, twilio/sms, openrouter/api
# non-interaktif + tier eksplisit:
stripe projects add amplitude/analytics \
  --config '{"plan_tier":"plus-v3-10k-mtu-monthly"}' --no-interactive --accept-tos
# keluaran JSON untuk agen:
stripe projects add openrouter/api --no-interactive --json --yes
```

CLI mengautentikasi ke provider, mem-provision resource, menyimpan kredensial ke vault, menulis
variabel ke `.env`, dan mencatat resource. **Untuk tier berbayar, jalankan `stripe projects billing add`
dulu** atau `add` akan berhenti meminta metode pembayaran.

### 4. Verify

```bash
stripe projects status      # provider, service, tier, health
stripe projects env         # tampilkan env vars yang di-sync
stripe projects env --pull  # tarik ulang kredensial terbaru ke .env lokal
```

`env --pull` wajib setelah `rotate`, `upgrade`, atau saat rekanan menambah resource.

### 5. Manage / upgrade / remove / share

```bash
stripe projects upgrade <provider>/<service|resource-id>
stripe projects rotate <provider>/<service|resource-id>   # lalu: stripe projects env --pull
stripe projects remove <provider>/<service|resource-id>   # DESTRUKTIF, tidak bisa undo
stripe projects billing add                               # pasang metode bayar
stripe projects billing show
stripe projects billing update --limit 50                 # plafon global $50/bulan
stripe projects billing update --limit 20 --provider supabase
stripe projects list                                      # semua proyek di akun Stripe
stripe projects pull <proj_id>                            # tarik proyek ke direktori kosong
stripe projects share                                     # URL stack untuk dibagi/diinisialisasi ulang
```

## Pitfalls

- **`.env` writes are real writes.** `init` menambahkan path ke `.gitignore`, tetapi verifikasi manual
  (`git check-ignore -v .env`) sebelum commit; jika repo tidak di-git, tidak ada jaring pengaman.
- **Per-project state.** `.projects/vault/vault.json` per proyek. Provisioning layanan sama di dua
  proyek = dua resource dan dua tagihan.
- **`remove` menghapus resource di provider**, bukan sekadar melepas dari proyek. Backup data dulu.
  (Beberapa provider meninggalkan resource dorman - cek dashboard provider untuk layanan mahal.)
- **Billing nyata.** Tier/mana di `add`/`upgrade` adalah charge nyata. Pasang plafon sebelum eksperimen:
  `stripe projects billing update --limit <USD>`.
- **Katalog berubah.** Provider yang disebut user belum tentu ada: `catalog <provider>` / `search` dulu
  daripada menebak slug; slug salah = error, bukan provisioning.
- **Vault terenkripsi, `.env` plaintext.** Jangan pernah `cat .env` ke chat/log; kalau perlu kutip nama
  variabel saja (`stripe projects env | cut -d= -f1`).
- **`link` vs `add`.** `link` hanya mengasosiasikan akun provider yang sudah ada; jika user sudah punya
  resource, jangan panggil `add` (bisa membuat resource kedua).
- **Developer preview.** Breaking change bisa terjadi antar versi; setelah upgrade plugin, jalankan
  `stripe projects status` sebelum menyimpulkan proyek rusak.

## Verifikasi

```bash
stripe projects --version && stripe projects status
echo "exit=$?"            # 0 di dalam proyek yang sudah init = plugin sehat
git check-ignore -v .env  # harus menyebut .env (kalau repo git)
stripe projects env | cut -d= -f1   # hanya NAMA variabel, jangan nilainya
```

- Uji satu kasus sah (`catalog supabase --json` -> exit 0) dan satu kasus salah (`catalog nope` -> exit != 0).
- `add` dianggap berhasil hanya bila `status` menampilkan service `healthy` **dan** nama variabel muncul
  di `stripe projects env`; `add` exit 0 tanpa dua itu belum bukti.
- `rotate` dianggap berhasil hanya bila `env --pull` menghasilkan nilai baru (bandingkan hash nama
  variabel, bukan menampilkan rahasia).

## Sumber diperiksa

- `https://docs.stripe.com/cli/projects.md` - referensi subperintah (init/list/pull/status/catalog/search/
  add/link/remove/upgrade/open/rotate/env/billing/spend/share/import/llm-context), berkas yang dibuat
  `init`, catatan developer preview, `billing update --limit` (dibuka 2026-12-21).
- `https://docs.stripe.com/projects.md` - gambaran, quickstart, "60+ providers", tipe objek
  (project/provider account/service/resource), `env --pull` (dibuka 2026-12-21).
- `https://projects.dev/llms.txt` - daftar provider + slug layanan (70 provider per 2026-12-21),
  perintah instalasi `npm i -g @stripe/cli` (dibuka 2026-12-21).
