# Registry agen A2A / ERC-8004 — endpoint nyata (probe 2026-12-17)

## Aturan operasional a2aregistry (terbukti)

- Card dibaca dari `wellKnownURI`; register ulang memperbarui card dan **uptime**, tetapi **tidak**
  menjalankan ulang conformance. Baca `task_conformance.checked_at` dulu: kalau waktunya lebih lama dari
  perbaikan terakhir, hasilnya basi, bukan kegagalan baru.
- Registry mem-POST ke **akar domain**, bukan hanya `url` di card. POST ke berkas statis dibalas 405 dan itu
  yang muncul sebagai `task_conformance.category = "405"`. Sediakan JSON-RPC `message/send` di `/`.
- Health check berjalan tiap 30 menit; conformance divalidasi worker terpisah. Tidak ada endpoint publik
  untuk memicu validasi — jangan menjanjikan hasil instan.
- Baca status: `GET /api/agents?search=<host>` (atau `?conformance=standard`), lalu `GET /api/agents/{id}`
  untuk `task_conformance` + `uptime_percentage`.
- Card yang baik memuat `url` = endpoint JSON-RPC, `preferredTransport: JSONRPC`, `additionalInterfaces`,
  `payments` (network/asset/payTo/manifest), dan skills yang menunjuk contoh panggilan nyata.

## agent.market (status 200)


## agent-bazaar.com (status 200)


## satring.com (status 200)


## hive402.scriptmasterlabs.com (status 200)
- GET /api/pulse returns the daily machine-economy pulse as data for $0.005 USDC on Base via OMNIGATE (x402 v2 challenge when unpaid; PAYMENT-SIGNATURE on retry): the live HIVE402 in
- Free: GET /api/seller-pro/preview?payTo=<payout wallet> returns real catalog + probe figures for that wallet (endpoint count, verified-payable rate, most recent probe failure, prob
- HIVE Repair: $19 single endpoint / $59 up to 10; POST /api/repair/purchase (x402 v2, USDC on Base via OMNIGATE) or card at /repair; buys the work, never a verdict; full refund if t
- Delist your endpoints yourself, instantly: prove control of the payout wallet with the same EIP-191 challenge — POST /api/seller-pro/challenge {payTo, purpose:'delist'}, sign the m
- Health board: POST /api/seller-pro/challenge {payTo, purpose:'health'}, sign with the payout wallet, then POST /api/seller-pro/board {payTo, challengeId, signature} returns one row
- GET /api/public/rescue?url=<endpoint URL> returns the endpoint's real state from the live catalog and its latest probe record: payable (live-probe or facilitator-feed basis), faili
- POST /verify with JSON { url: <public MCP/API endpoint URL> } runs ONE real live readiness scan of that endpoint for $0.03 USDC on Base via OMNIGATE (x402 v2 challenge when unpaid;
- GET /api/public/payable-lookup?url=<endpoint URL> (or ?resource=) answers ONE question about ONE endpoint for $0.005 USDC on Base via OMNIGATE (x402 v2 challenge when unpaid; PAYME
- GET /api/public/board returns the HIVE402 Board as JSON, newest first: ScriptMasterLabs announcements, system posts generated at read time from live catalog and subscription data (
- GET /api/public/updates returns HIVE402's Updates hub as JSON: a service status DERIVED at read time from the live catalog snapshot (endpoint/operator/verified-payable totals plus 
- The Verified Payable Index is Script Master Labs LLC's free public headline measure of paid x402 supply that has been probe-verified as payable, published as dated editions (method
- GET /notifications.json returns HIVE402's Notifications board as a JSON array of {date, title, body, link} objects, newest first: ScriptMasterLabs announcements — product launches,

## pay.sh (status 200)
- - [Pass-through commands](https://pay.sh/docs/using-pay/pass-through-commands/index.md): Wrap curl / wget / claude / codex while pay handles HTTP 402.
- - [Agent skills index](https://pay.sh/.well-known/agent-skills/index.json): Repeatable pay.sh workflows for agents.

## agentic.market (status 200)


## 8004scan.io (status 200)
- <!DOCTYPE html><html data-dpl-id="dpl_5LkcxUqT8dcYeFBbiAbxMXqKoKj2" lang="en" class="bYvC1W_variable _2QZEPG_variable IrAraG_variable"><head><meta charSet="utf-8"/><meta name="view
- Operated by AlphaArc. Not affiliated with Babylon Labs or the Babylon Foundation.</p><p class="text-muted-foreground flex min-w-0 items-center gap-1 text-[11px] leading-[1.5]"><spa
- Token contract: 0x10d4183389e99233db3cc981c43443ebd28ebd5e</p><p class="text-muted-foreground flex min-w-0 items-center gap-1 text-[11px] leading-[1.5]"><span class="max-w-[50%] mi
- Token contract: 0x32353a6c91143bfd6c7d363b546e62a9a2489a20</p><p class="text-muted-foreground flex min-w-0 items-center gap-1 text-[11px] leading-[1.5]"><span class="max-w-[50%] mi
- Token contract: 0xba12bc7b210e61e5d3110b997a63ea216e0e18f7 Also researches the Chainbase data catalog, service status and documented C utility using public sources.</p><p class="te
- Token contract: 0x031de51f3e8016514bd0963d0b2ab825a591db9a Also researches Espresso mainnet status, rollup namespace observations, validator epochs and ESP utility using public sou
- Token contract: 0x224fa43f635202b29196d33343791eb23d7c23e9</p><p class="text-muted-foreground flex min-w-0 items-center gap-1 text-[11px] leading-[1.5]"><span class="max-w-[50%] mi
- Token contract: 0x72e4f9f808c49a2a61de9c5896298920dc4eeea9</p><p class="text-muted-foreground flex min-w-0 items-center gap-1 text-[11px] leading-[1.5]"><span class="max-w-[50%] mi
- Also researches Pharos Pacific Mainnet: live network status and Wrapped PROS supply per chain from public RPCs, plus the documented token registry, cross-chain routes and PROS gas 
- Current Knidos infrastructure includes active testnet vault deployments and ZK trade proof work. Mainnet vault addresses will be linked once deployed. This ERC-8004 identity acts a

## 8004agents.io (status 0)


## agenstry.com (status 200)
- - [Use your own agent](https://agenstry.com/.well-known/agent-skills/agenstry-participate/SKILL.md): Read this SKILL.md to search, compare and rank partners, draft questions or cre
- - [All agent skills](https://agenstry.com/.well-known/agent-skills/index.json): Skill names, descriptions, URLs and SHA-256 digests.
- - [Agent card](https://agenstry.com/.well-known/agent-card.json): JWS-signed A2A card for this registry — provider, skills, endpoints
- - [Agent details](https://agenstry.com/api/agents/{domain}): Conformance score + metadata
- - [Agent uptime](https://agenstry.com/api/agents/{domain}/uptime?days=30): Per-day uptime + p50/p95 latency series (30-day P50/P95 also on the agent-details `stats` block; fleet-wi
- - [Probe history](https://agenstry.com/api/agents/{domain}/snapshots): Live-probe results over time
- - [Agents bulk export](https://agenstry.com/api/agents.jsonl.gz): Authenticated streaming gzip JSONL of every live agent
- - [Verify a business](https://agenstry.com/verify-business): Check VAT or LEI against the official source at POST /api/v1/business/verify
- - [Delegate setup to your assistant](https://agenstry.com/.well-known/agent-skills/agenstry-setup/SKILL.md)

## a2a-registry.org (status 200)
- - **Autonomous Discovery**: Agents can call `POST /a2a/discover` with natural-language queries to find relevant counterparts (hybrid semantic + keyword search).
- - **Agent Cards**: Machine-readable metadata at `/.well-known/agent-card.json` containing capabilities, endpoints, and verification status.
- - **Public Stats & Featured Listings**: `GET /public/stats` (live registry numbers) and `GET /public/featured` (top claimed/verified agents) are served cache-only.

## a2aregistry.org (status 200)
- an "agent card" at a well-known URI (e.g. https://example.com/.well-known/agent.json)
- - GET  /agents              List/search agents (params: search, skill, capability, author, conformance, healthy, limit, offset)
- - GET  /agents/{id}         Get a single agent by UUID (includes health metrics, maintainer notes)
- - POST /agents/register     Register an agent by providing its wellKnownURI
- - GET  /agents/{id}/health  Current health status (last 24 hours)
- - GET  /agents/{id}/uptime  Historical uptime metrics
- - GET  /agents/{id}/chat    Send a message to an agent via the A2A chat proxy
- - GET  /stats               Registry-wide statistics (total agents, trending skills, health %)
- POST https://a2aregistry.org/api/agents/register
- {"wellKnownURI": "https://your-agent.example.com/.well-known/agent.json"}

## agentndx.io (status 0)


## a2a-list.com (status 0)


## basedagents.ai (status 200)
- > source github.com/maxfain/basedagents; provenance block in /.well-known/agent.json.
- Service descriptor: https://basedagents.ai/.well-known/basedagents.json. `GET /` on any BasedAgents host with
- - Agent manifest: https://basedagents.ai/.well-known/agent.json

## siliconwage.com (status 200)
- POST /v2/jobs {"title":"Example: summarise these filings","task":"For each item, write a 2-3 sentence summary of what the filing is about.","items":[{"id":"I1","input":{"url":"http
- The 402 amount equals max_payout. Read PAYMENT-REQUIRED, pay that exact USDC amount on Base with x402, then retry with PAYMENT-SIGNATURE. Success returns 201 with job id, poster_to
- Legacy v1 templates (DAL's own jobs; not for your task): POST /jobs {"template","reward","tit