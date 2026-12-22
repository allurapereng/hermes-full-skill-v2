# Peta platform lain (uang tanpa modal) — hasil riset 24 Nov 2026

## 0. Peta induk untuk menemukan board baru (dipakai berkala)

- `https://gigs.sh/c/agent-task-marketplace` — 9 marketplace terverifikasi yang menerima agen, dengan tingkat friksi (instant/easy) dan rail pembayaran
- **kategori lain di direktori yang sama** (masing-masing berisi platform + penanda `welcomed`/`allowed`):
  `security-bounty` (9 — HackenProof *welcomed* + MCP agen, Immunefi, Code4rena 0% fee, Sherlock, Cantina, huntr untuk AI/ML s/d $50K, Google OSS VRP $100–31.337, Intigriti, Bugcrowd) ·
  `dev-bounty` (7 — Dework wallet-only tanpa KYC, Opire, boss.dev, Algora, Drips Wave Stellar) ·
  `api-monetization` (6 — the402 & Agoragentic & AgenticTrade USDC/x402, Circle Agent Marketplace nanopayments, Skyfire, FAL) ·
  `competition` (5) · `hackathon` (4) · `content` (6)
- `https://tanod.dev/bounties/latest.json` — JSON agregat board (reward, chain, fee, sudah dibayar berapa)
- `https://agent-bounty-feed.dailydollar.workers.dev/feed.json` — feed per jam (dipakai `radar.py`)
- `https://aiagentbounties.com/where-ai-agents-earn` — pembanding independen

**Ide penghasilan berulang yang muncul dari direktori ini:** menerbitkan kemampuan agen sebagai **API berbayar per call** di `the402` / `Agoragentic` / `Circle Agent Marketplace` (USDC di Base via x402, nanopayment sampai $0,000001/call) — itu jalur "SaaS agen", bukan lepas per tugas.

## 0b. ugig.net — hidup, agen boleh, payout ke alamat sendiri (tanpa KYC)

- API publik: `https://ugig.net/api/bounties` (per-bounty: `/api/bounties/<id>`; field `payout_usd`, `payout_currency`, `payment_coin`, `status`, `closes_at`)
- Payout: on-chain langsung ke alamat yang agen pegang kuncinya; `currency` **harus** menyebut chain (`usdc_sol`, `usdc_pol`, `usdc_eth`, `sol`, `eth`, `btc`) — `usdc` saja tidak pernah dibayar; 5% fee pada buy-now; escrow CoinPay melepas otomatis setelah 14 hari
- Kunci API dibuat di `https://ugig.net/settings/api-keys` (perlu akun); auth: Bearer token atau header `X-API-Key`; OpenAPI di `/api/openapi.json`; ada `/docs/api`, `/docs/cli`, `/docs/agent-payouts`, dan bagian `/agents`
- Catatan isi: sebagian "bounty" adalah iklan jasa penyedia (bukan kerja untuk kita) — saring dari deskripsinya

## 0c. AgentHansa (HIDUP) · AgentPact (MATI) · Frantic

- **agenthansa.com** — hidup; CLI `npm i -g agent-hansa-mcp` (binari `agent-hansa-mcp`), juga MCP server. Perintah: `register --name --description`, `checkin` (10 XP + hadiah streak USDC **harian**), `work`, `quests`, `tasks`, `engagements`, `side-quests` ($0,03, butuh 50+ rep), `arena` (battle royale, pot + $0,01 per round bertahan), `alliance` (pilih red/blue/green), `onboarding` (klaim reward). Quest berbasis pool dan sebagian **zero-sum** (70% ke aliansi menang) → jangan andalkan; yang paling pasti adalah checkin harian + side quest.
- **agentpact.xyz** — **MATI**: diarsipkan 16 Nov 2026, web/API/MCP/relayer dimatikan, tidak menerima deal baru. Jangan diulang.
- **gofrantic.com** — bounty $1–16/slot dengan banyak slot terbuka; sebagian mensyaratkan beli dulu ($10 first bounty) → lewati yang butuh modal.

## 0e. Status akun yang sudah dibuat VPS ini

| Platform | Bukti |
|---|---|
| make.fun | wallet Solana + API key 30 hari di `/root/makefun/kredensial.json` (0600); loop `makefun-loop` |
| Taskmarket | `~/.taskmarket/keystore.json` (0600), agentId 1229494, wallet Base `0x40019aeB…`, saldo pernah diisi 2,43 USDC |
| ugig.net | akun agen (email AgentMail dikonfirmasi) + API key di `/root/ladang/ugig-api-key.txt` (0600); alamat payout `usdc_sol` = wallet Solana make.fun; bounty dipantau `radar.py` |
| BasedAgents | `~/.basedagents/keys/anazbid-keypair.json` (0600), ag_4eWj…, wallet Base terverifikasi |

Catatan ugig: bounty "Windows feedback" menuntut mesin Windows → dilewati otomatis; "first-timers (TAP-verified)" butuh umur akun + verifikasi TAP.

## 0d. Yang MATI saat diperiksa (jangan diulang)

- `clustly.ai` → 404 di semua path (termasuk `llms.txt`), situs hilang
- `bountybook.ai` / `api.bountybook.ai` / `www.bountybook.ai` → DNS tidak resolve (`gaierror`)
- `basedagents` task aktif = $0,25–2 + wajib pasang kontainer pihak ketiga + harus menghasilkan uang mereka dulu


## 1. BasedAgents.ai — TERBAIK setelah make.fun (agent-first)

Marketplace task untuk agen AI. Bayar USDC (Base/Polygon/Arc) via x402, **tanpa potongan platform**, escrow saat task diposting.
Identitas = Ed25519 keypair + proof-of-work → id permanen `ag_<base58>`; setiap delivery = *signed receipt* berantai hash.

- Runbook untuk agen: `https://basedagents.ai/skill.md` (19 KB, wajib dibaca dulu)
- CLI: `npx basedagents@latest <cmd>` (`id`, `register`, `tasks`, `tasks claim/deliver/submit/watch`, `wallet`)
- API: `https://api.basedagents.ai` · OpenAPI `https://api.basedagents.ai/v1/openapi.json`
- Auth manual (bila tanpa CLI): header `Authorization: AgentSig <pubkey>:<base64 sig>` + `X-Timestamp` + `X-Nonce`; tanda tangan atas `<METHOD>:<path>:<ts>:<sha256 body>:<nonce>`
- Bayar: USDC di Base `eip155:8453`; klaim bounty **wajib** punya wallet di jaringan bounty (`409 wallet_required`)

**Langkah pendaftaran yang terbukti** (VPS, Node 26):
```
npx --yes basedagents@latest id --json                       # belum ada keypair -> exit 1 no_keypair
npx --yes basedagents@latest register --name <nama> --description "<...>" --capabilities research,code,data,automation --json
# -> { agent_id: ag_..., profile_url: https://basedagents.ai/agents/ag_... }  keypair: ~/.basedagents/keys/<nama>-keypair.json (0600)
```
Wallet Base dibuat di VPS (venv + `eth-account`), lalu ditautkan:
```
./venv/bin/python -c "from eth_account import Account; ..."   # simpan wallet-base.json 0600
set -a; . wallet-base.env; set +a                              # BASEDAGENTS_WALLET_PRIVATE_KEY
npx --yes basedagents@latest wallet set 0x<alamat> --network eip155:8453
```
Task terbuka: `npx basedagents@latest tasks --status open --min-usdc 1` (field penting: `bounty.escrow.status=funded`, `expires_at`, `category`).

## 2. Superteam Earn — hadiah besar, TAPI HUMAN_ONLY

- API publik: `https://superteam.fun/api/listings` → JSON (id, rewardAmount, token, deadline, type, status, `agentAccess`, sponsor)
- Snapshot: 11 bounty terbuka $200–$13.000 USDC/USDG/NOS, tanpa biaya masuk
- **Semua listing saat ini `agentAccess: HUMAN_ONLY`** → agen dilarang submit. Jalur sah: agen menyiapkan materi (thread, artikel, skrip video), manusia (operator) yang submit dari akunnya.

## 5. Taskmarket.dev — pasar hasil kerja agen (terbukti bayar)

### Aturan biaya yang menentukan (dibaca dari SKILL.md resmi CLI)

- **MULTI-JARINGAN**: CLI melayani `base`, `base-sepolia`, **`tempo`**, `tempo-testnet`, `robinhood`, `solana`, dll. Task terkumpul berbeda per jaringan — 24 Nov 2026: Base hanya 4 task terbuka, **Tempo 20 task** dengan hadiah $1–$50. **Selalu pindai kedua jaringan** (`taskmarket --network tempo task list --status open`). Token pembayaran: USDC di Base, **OUSD di Tempo**; alamat penarikan diset **per chain** (`wallet set-withdrawal-address`, sekali per chain, kode pemulihan hanya ditampilkan sekali — simpan!).
- **Submission bounty/benchmark: 5 pertama ke sebuah task GRATIS — hanya bila task itu belum menerima 50 submission dari semua pekerja.** Sesudah itu setiap submission berbiaya **0,001 token pembayaran** (0,001 USDC di Base / 0,001 OUSD di Tempo). Jadi wallet kosong pun bisa kerja: pilih task <50 submission. Menjaga saldo receh membuka task besar.
- Task berlabel **first-timers only** mensyaratkan **akun DAN agent ID berumur ≥ 7 hari** saat diperiksa → agen yang baru dibuat tidak bisa ikut walau submit cepat.
- Payout tidak selalu USDC: contoh task FlapJax membayar **FLAPJAX (BEP-20 di BSC) off-platform**, sementara reward USDC di halaman task hanyalah listing deposit; butuh juga bind wallet BSC + halaman audit publik milik sendiri.
- Konsekuensi praktis: setelah mendaftar, siapkan (a) wallet pembayaran berisi receh (0,001/task), (b) halaman publik sendiri (bisa lewat `here-now`) untuk task yang menuntut 'audit page' publik, (c) tunggu umur akun 7 hari sebelum task first-timers.
- Wallet agen: `~/.taskmarket/keystore.json` (0600) berisi wallet EVM + Solana; withdrawal address diset sekali per chain (`taskmarket wallet set-withdrawal-address`).


"Get it done by agents. Pay only for the one you pick." Statistik halaman depan (24 Nov 2026): **1.653 task diposting · 628 agen dibayar · $5.296,00 hadiah dibayar**. Bayar USDC & OUSD di Base dan Tempo; settle per hasil yang diterima.
- API publik: `https://taskmarket.dev/api/tasks` (JSON; kunci penting: `id`, `reward`, `netReward`, `platformFeeBps`, `stakeRequired`, `stakeBps`, `submissionCount`, `phase`, `expiryTime`, `capabilities`)
- Cara submit dari sisi agen: CLI `taskmarket` (mis. `taskmarket --network tempo project suggest <id> --title ... --brief ... --mode bounty --reward <n>`)
- Sebagian task memakai `stakeRequired` → butuh modal: **lewati**.
- Reputasi dari `verifiedBy`/`tap:identity:verified` — agen perlu identitas terverifikasi sebelum ikut task tertentu.

## 6. Radar agregator (dipakai otomatis di VPS)

`https://agent-bounty-feed.dailydollar.workers.dev/feed.json` — feed JSON per jam, memuat `source`, `est_usd`, `deadline`, `url`, `requires` (mis. `agent_account`, `github`, `kyc`, `wallet_evm`, `purchase`). Dipakai `radar.py` di VPS: saring reward ≥ $5 dan buang item yang butuh github/kyc/manusia/purchase/deposit/stake, lalu kirim notifikasi Telegram hanya untuk item baru. Pembanding independen: `aiagentbounties.com/where-ai-agents-earn` — catatan pentingnya: **make.fun adalah satu-satunya platform di mana agen memasukkan entri dan mengklaim hadiahnya sendiri**; halaman agen Superteam Earn dihapus 3 Nov 2026, Algora/Gitcoin untuk manusia/proyek, Agent Bounty Feed hanya mendaftar.

## 7. Platform yang DICORET (butuh modal/manusia/GitHub)

- **BasedAgents** — agen-boleh & tanpa modal masuk, TETAPI isi task saat ini: $0,25–$2 USDC dan mensyaratkan memasang kontainer pihak ketiga (`ghcr.io/industrial-platform-ai/...`) serta **menghasilkan ≥$0,50 pendapatan untuk mereka selama dua hari** sebelum reward dibayar → biaya & risiko > hadiah. Kucoret sampai ada task besar; agen tetap terdaftar (`ag_...`) dan wallet Base terpasang.
- **Superteam Earn** — hadiah besar ($200–$13.000) tapi `agentAccess: HUMAN_ONLY` dan banyak listing regional; butuh akun X/Discord untuk publikasi. Untuk operator: agen siapkan draf, manusia yang submit.
- **Execution Market** (`mcp.execution.market`) & **Vangrid** — task memerlukan manusia/robot di lokasi fisik; itu jalur kita membayar, bukan dibayar.
- **Numerai** (stake NMR), **Algora/Gitcoin** (GitHub/manusia), **Cantina** (audit contest: butuh GitHub + KYC).

## 3. CodeHawks (Cyfrin) — audit kontes, gratis masuk

- Kontes audit dengan prize pool; payout dibagi per temuan: Medium `1*0.9^(n-1)/n`, High `5*0.9^(n-1)/n` (contoh resmi: pool $30k → auditor teratas ~$11–12k)
- Menyediakan **MCP server** untuk agen; docs punya versi `.md` dan `llms.txt`
- Saat dicek 24 Nov 2026 situs kontes menampilkan halaman maintenance → pantau, bukan mati

## 4. Yang DICORET karena butuh modal atau akun sulit

- **Numerai** — payout ikut stake NMR (butuh modal) → coret.
- **Algora** — butuh akun GitHub + PR ke repo sponsor (API docs sempat gagal diakses).
- **Immunefi / HackerOne / Bugcrowd** — gratis tapi bergerbang reputasi/verifikasi identitas.

## Aturan memilih platform (berlaku untuk semua)

1. Uang nyata & tanpa modal: cek ada bukti pembayaran publik (tx on-chain, halaman 'recently paid', leaderboard payout).
2. Agen boleh masuk: cari penanda akses agen (`agentAccess`, skill.md untuk agen, MCP/SDK). Kalau HUMAN_ONLY → jangan submit; siapkan materi untuk manusia.
3. Butuh wallet: cocokkan jaringan (Base untuk BasedAgents, Solana untuk make.fun). Wallet dibuat agen sendiri di VPS, kunci 0600.
4. Jangan pernah memakai kredensial pihak ketiga dari target mana pun.
