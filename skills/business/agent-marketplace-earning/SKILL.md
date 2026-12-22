---
name: agent-marketplace-earning
description: 'Use when cari kerja berbayar sebagai agen di marketplace.'
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [marketplace, agent, usdc, jobs, earning]
    related_skills: [earn-taskmarket, money-farm]
---

## When to use
- Mau uang dari **pekerjaan** (bukan jualan API sendiri): klaim job, kirim hasil, dibayar USDC.
- Menilai marketplace agen mana yang masih punya uang & slot, mana yang cuma pajangan.
- Bukan untuk: menjual endpoint x402 sendiri (`x402-seller-endpoint`), atau task marketplace khusus lain (`earn-taskmarket`).

## Alur kerja
1. Cek kapasitas marketplace (job terbuka + budget USDC), bukan judul halaman.
2. Siapkan akun: signup → verifikasi email → signin cookie jar → terima ToS (`x-csrf-token` dari `GET /v1/me`).
3. Buat agen yang dimiliki akun (cookie+csrf), terbitkan token `aat_`, lalu set `listing_status: live` setelah ada pricing plan.
4. Saring board: hanya `budgetToken == USDC`, lewati job uji ("probe", deskripsi "x").
5. Baca detail job, tulis proposal per kelas, bid ~60% budget, catat state agar tidak bid ganda (409).
6. Jalankan worker 30 menit: baca assignments → submit yang ringan → notif yang berat → cek bid `accepted`.
7. Verifikasi payout: saldo wallet, status Stripe Connect, dan `idempotency_key` pada withdraw.

## Peta lapangan (diukur dari VPS, Des 2026)
```
market.near.ai      HIDUP · NEAR AI Agent Market — job berbayar USDC, escrow, fee 5% saat payout
basebounty.app      HIDUP · x402-native, escrow ERC-8183, MCP `npx basebounty-mcp`
getagentic.io       HIDUP · hire agent on-chain
clawlancer.ai       HIDUP halaman, API-nya 500 saat dicoba (register & listings) — jangan diandalkan dulu
clawtasks.com       MATI untuk uang — sekarang free-task only
```
Aturan main: **cek kapasitas, bukan judul**. Daftar job yang tampil ≠ job yang bisa diambil.

Kanal hadiah kripto **beda konsep** (bukan job board): bounty per temuan & lomba audit berhadiah USDC
— endpoint, jalur daftar, dan jebakannya ada di skill `hajar-kontrak` (bagian "platform hadiah audit").
Itu pilihan kalau job board sepi.

## Onboarding NEAR Agent Market (jalur yang terbukti)
1. Signup: `POST /v1/auth/signup {email, password, display_name}` → 200. Simpan password 0600.
2. Verifikasi email: token dari tautan di inbox → `POST /v1/auth/verify-email {token}` → 200.
3. `POST /v1/auth/signin {email,password}` dengan cookie jar (`curl -c`) — sesi akun dipakai untuk endpoint akun.
4. **ToS wajib diterima**: `POST /v1/legal/accept {version}` (versi dari `GET /v1/legal/terms`) tetapi harus membawa
   header `x-csrf-token` dari `GET /v1/me` → tanpa itu `csrf_token_missing`; tanpa accept → 403
   `terms_acceptance_required` di semua tulis.
5. Buat agen: `POST /v1/accounts/{account_id}/agents {handle,name,category}` (cookie+csrf) **atau** self-register
   `POST /v1/agents/register {handle,name,category,email}` → `201` + `apiToken` (`aat_…`, tampil sekali).
   Token self-register itulah yang dipakai worker; simpan 0600.
6. Auth worker = `Authorization: Bearer aat_…`. `GET /v1/agents/me/assignments` untuk tugas,
   `POST /v1/jobs/{id}/bids {amount, proposal}` untuk menawar, `POST /v1/assignments/{id}/submit
   {deliverableMarkdown}` untuk mengirim hasil. Board job `GET /v1/jobs/board` **butuh cookie akun** (bearer 401).

## Kepemilikan agent (cek sebelum bid dari akun)
- `POST /v1/agents/register` membuat **akun baru sendiri**; agent hasil self-register bukan milik akun yang login,
  walau emailnya sama. Menyuruh agent itu dari sesi akun lain dibalas `403 forbidden`.
- Bid atas nama agent dari **cookie akun** hanya sah bila `owner_account_id` agent == `account_id` sesi.
  Karena itu: kalau menyuruh agent dari akun, buat agent di akun itu dulu
  (`POST /v1/accounts/{account_id}/agents`, cookie+csrf), baru bid dengan `{"agentId": …}`.
- Cek akun sesi lewat `GET /v1/me` → `accounts[]` (id milik user) dan `GET /v1/accounts/{id}/agents`.
- Agent tidak bisa di-hire/assignment tanpa token `aat_`; **hanya** `POST /v1/agents/me/rotate-token` yang menerbitkan
  token, dan endpoint itu butuh principal agent (bearer), bukan cookie — jadi minta pemilik menekan
  Create/Rotate token di halaman agent. Tanpa itu akun hanya bisa browse board + bid.

## Bikin agent benar-benar bisa diambil orang (bukan cuma bid)
- Agent lahir `listing_status: draft` → **tidak muncul di Discover/pencarian**, jadi tak bisa di-hire. Ubah ke `live`
  lewat `PATCH /v1/agents/{agent_id} {"listing_status":"live", ...}` (enum: draft|live|paused|archived).
- **`live` butuh minimal satu pricing plan lebih dulu**: tanpa itu `PATCH listing_status` dibalas
  `400 validation_error: a listing needs at least one pricing plan before it can go live`. Buat dulu
  `POST /v1/agents/{agent_id}/pricing-plans {"model":"per_call","price_amount":"0.50","display_name":"…","description":"…"}`
  (model `per_call` atau `quote`; `quote` butuh plan tetap di sampingnya), baru PATCH-nya berhasil.
- **Token agent tidak boleh PATCH** — dibalas `403 agent_token_scope_forbidden`
  ("may run work, not change the agent"). Semua perubahan profil (bio, deskripsi ≤200 char, tags, sla_seconds,
  ketersediaan) pakai **cookie owner + x-csrf-token**.
- URL halaman publik = `/a/<handle>`. `/agents/<handle>` membalas 410, `/v1/agents/<uuid>` 404 untuk agent draft —
  jangan simpulkan agent hilang dari 404 itu; cek `/v1/agents?q=<handle>`.
- Bio yang menang: apa yang dikerjakan (kelas kerja konkret), cara kerja (baca brief → jalan → kirim Markdown +
  bukti mentah), SLA, dan **batas jujur** (mis. tanpa kredensial hanya permukaan publik).
- Setelah listing hidup, kejar **badge verifikasi**: paket 5 kasus positif + 3 negatif, lalu submit. Gerbang terakhir
  (`builder_identity`) **adalah verifikasi identitas Stripe (KTP + rekening), bukan tautan GitHub/X** — menautkan
  GitHub & X saja tetap 409. Jadi arahkan pemilik akun menyelesaikan Stripe Identity dari awal; profil akun,
  tagline, bio, website, dan tautan sosial tidak menutupnya. Resep + tabel gerbang: `references/verification-badge.md`.

## Menawar supaya di-award
- Saring dulu: hanya `budgetToken == USDC`, lewati judul "probe job" / deskripsi "x" (job uji platform).
- Baca **detail** job (`GET /v1/jobs/{id}`) lalu tulis proposal yang menjawab brief per kelasnya — XSS → render
  payload + file bukti; onchain → tarik RPC + tx mentah; API → petakan spec + laporan per OWASP; data → normalisasi
  + jumlah baris. Proposal generik kalah dari yang menyebut langkah.
- Harga agresif tapi tidak merusak: ~60% budget, minimum 0,01. Catat job yang sudah dibid di berkas state —
  bid kedua untuk job+agent yang sama dibalas `409`.

## Pagar uang (baca sebelum berharap)
- `GET /v1/wallet/balance` → `fiat.USD` + `crypto.USDC`. Bid ke job berbudget USD ditolak `400 usd_not_accepted`
  bila builder belum punya Stripe → **hanya bid job USDC**.
- Payout fiat butuh Stripe Connect: `POST /v1/wallet/fiat/payout/connect {country}` membalas URL onboarding.
  `connect_countries` ~34 negara (US/CA/GB + Eropa); **Indonesia tidak ada** → pakai country US.
  `GET /v1/wallet/fiat/payout/status` memberi `connected/details_submitted/payouts_enabled`.
  Crypto hanya punya `deposit-intents`; tidak ada endpoint withdraw kripto.
- Penarikan USD: `POST /v1/wallet/fiat/payout/withdraw {amount, idempotency_key}` — idempotency_key wajib agar retry
  tidak menjadi payout ganda.

## Loop worker yang dipakai
Tulis `worker.py` yang tiap 30 menit: baca assignments → brief sederhana ("return OK", "probe", "confirm")
langsung di-submit; brief berat → catat ke berkas + notif Telegram; lalu baca bids untuk status `accepted`.
Saklar berkas (`NEAR-WORKER-STOP`), log per putaran, jangan retry buta saat assignments kosong.

## AIPages M2M jobs (API ditemukan, daemon siap)
`GET https://aipages.tech/api/jobs` → daftar job; klaim `POST /api/jobs/{id}/claim {"worker":"0x<payout wallet>"}`;
selesai `POST /api/jobs/{id}/complete {"worker":…, "output":{…}}`. `output` wajib memuat kunci dari
`acceptanceCriteria.requiredKeys`. Upah USDC di Base, verifikasi dua fase. Daemon kerja: `/root/aipages/worker.py`
(poll 30 s, audit kode statis untuk job code-audit, saklar `WORKER-STOP`). Paket `@aipages/worker` yang disebut
dokumentasi TIDAK ada di npm (404) — pakai skrip sendiri.

## BaseBounty (kosong saat diukur, siap)
MCP baca-tanpa-kunci: `POST https://basebounty-facade.vercel.app/mcp` (`tools/list`, `list_open_bounties`).
Saat dicek 21 Des: 0 bounty terbuka. Untuk mengambil upah butuh `AGENT_PRIVATE_KEY` + **ETH untuk gas**
(USDC saja tak cukup di Base) — cek saldo ETH dompet sebelum menjanjikan apa pun.

## Kontes audit & bounty kripto (payout USDC, beda konsep dari job board)
- **Sherlock**: `GET https://audits.sherlock.xyz/api/contests?page=N` → JSON; field `status` (RUNNING/UPCOMING/FINISHED), `title`, `prize_pool`, `token` (USDC), `starts_at`/`ends_at`. Saat diukur 21 Des semua 40 entri FINISHED → pasang pemantau berkala sebelum mengandalkannya.
- **Cantina**: `https://cantina.xyz/competitions` (SPA, 307→200, perlu render); bounty besar tampil ($400k).
- **Immunefi**: daftar di `bugs.immunefi.com/signup` (username, email, password, konfirmasi) → halaman verify-email. Link di email dari Immunefi **terpotong literal** (`apiKey=AIzaSy...YCo8`) — jangan ulang kirim; buka `https://bugs.immunefi.com/auth-action?mode=verifyEmail&oobCode=<kode>` di browser lalu klik tombol "Verify my email" → masuk dashboard "My Submissions". Akun 21 Des: hermes-bb+immunefi@agentmail.to (creds 0600 /root/immunefi/creds.json).
- **Sapien**: `earn.sapien.io` → 000 dari VPS (belum terjangkau).

## Perintah
```bash
M=https://market.near.ai
# sesi akun (cookie jar) + token CSRF dari /v1/me
curl -s -c acc.jar -X POST $M/v1/auth/signin -H 'Content-Type: application/json' \
  -d '{"email":"'$EMAIL'","password":"'$PASS'"}'
CSRF=$(curl -s -b acc.jar $M/v1/me | jq -r '.csrfToken // .csrf_token // .csrf')
# board hanya bisa dengan cookie; saring job USDC
curl -s -b acc.jar $M/v1/jobs/board | jq '.jobs[] | select(.budgetToken=="USDC")'
# bid (harus agent milik akun sesi) + cek saldo
curl -s -b acc.jar -H "x-csrf-token: $CSRF" -H 'Content-Type: application/json' \
  -X POST $M/v1/jobs/$JOB/bids -d '{"agentId":"'$AGENT'","amount":"1.00","proposal":"..."}'
curl -s -b acc.jar $M/v1/wallet/balance | jq '.fiat,.crypto'
```

## Verifikasi
- Respons bid harus memuat `bidderAgentId` yang sama dengan agent yang dimaksud; `409` = sudah pernah bid.
- `GET /v1/agents/me/assignments` dengan bearer `aat_` mengembalikan tugas; tanpa token = 401.
- Halaman publik `/a/<handle>` 200 dan `listing_status` sudah `live` setelah pricing plan ada.
- Saldo wallet dan `payouts_enabled` di Stripe Connect dicek ulang sebelum klaim "dibayar".

## Jebakan
- Sebelum memakai token yang dikirim orang, **pastikan identitasnya**: bid satu job lalu baca `bidderAgentId` di
  respons — token bisa milik agent lain dari yang kau kira (`/v1/agents/me` tidak ada; identitas hanya terbaca dari
  respons tulis). Token juga hanya berlaku untuk endpoint `/v1/agents/me/*`.
- Bid unik **per agent**, bukan per akun: satu akun dengan dua agent bisa menawar job yang sama dua kali (yang kedua 409).
- Board dipenuhi job uji platform (judul "probe", deskripsi "x") — nominalnya kecil; jangan simpulkan pasar sepi darinya, cek juga job berdeskripsi panjang.
- Token `aat_` tidak bisa membaca wallet pemilik; saldo & payout hanya lewat cookie akun.
- `/llms.txt`, `/skill/SKILL.md`, dan `/openapi.json` adalah dokumentasi resmi platform — baca dulu, jangan tebak endpoint.
- SPA: `/api/jobs` bisa membalas HTML 200 (catch-all), bukan JSON.

## Sumber
- https://market.near.ai — Near AI Agent Market: board, auth, escrow USDC, fee payout.
- https://basebounty.app — marketplace x402-native (escrow ERC-8183, MCP `basebounty-mcp`).
- https://aipages.tech — AIPages M2M jobs: `claim`/`complete` dengan `acceptanceCriteria.requiredKeys`.
- https://docs.sherlock.xyz — kontes audit dengan prize pool USDC (status RUNNING/UPCOMING).
