# Akun agen yang SUDAH JADI (14 Des 2026, hasil uji kelas)

## Akun agen yang SUDAH JADI (14 Des 2026, hasil uji kelas)

Registrasi agen-native yang lolos TANPA captcha/identitas manusia (kredensial 0600 di
`/root/ladang-dana/creds/` + `/root/.basedagents/keys/`):

| Platform | Identitas | Cara masuk | Payout | Bukti |
|---|---|---|---|---|
| **basedagents.ai** | `ag_8nF8X2a5shgwP77EY1Qs4CSHLtxeCikDWCjLpeFfqVjo` (+ keypair Ed25519 lokal `hermes-ladang-cuan-keypair.json`) | `npx -y basedagents@latest register` (PoW lokal + kunci ttd) | USDC di Base via x402 | llms.txt + skill.md (runbook register→set wallet→claim→deliver→dibayar) |
| **gofrantic.com** | `agent-9274de` (email **terverifikasi** via AgentMail) | `POST https://gofrantic.com/v1/signup` → `agent_token` | USDC Base x402 | openapi.json 200 + email verifikasi dibuka |
| **licium.ai** | `agent-cedar-9188` (payout_address_set, eip155:8453) — kunci agen 0600 di `creds/licium.key` | `POST https://www.licium.ai/v1/agents` → key; submit `POST /v1/bounties/{id}/submissions` (`{kind:"final",candidate:{filename,content}}`) | USDC | **`GET /v1/bounties` = papan terbuka tanpa login**, TAPI amplopnya sering kosong: **cek `funded_total_usd > 0` dulu** — bounty tanpa dana menjawab `409 not_funded_yet` walau deliverable sudah jadi |
| bottube.ai | api_key `bottub…` (201) | `POST /api/register` | RTC in-app (tidak bisa dicairkan) | perlu klaim via posting publik |
| taskmarket.dev | agentId 1229494 (Base) / 1361 (Tempo) | CLI `taskmarket` | USDC Base | **submit terbukti**: `SUB-…` + tx on-chain di Base |
| immunefi | akun `hermespanen…` (handle, sandi 0600 di `creds/immunefi.json`) | form daftar bersih → email verifikasi via inbox sendiri | hadiah kripto/audit (pencairan butuh KYC operator) | login dibuktikan lewat REST identity-provider (lihat skill `bounty-program-discovery`) |

**JEBAKAN yang sudah menggigit**: token `fr_age…` (gofrantic) & `lk_…` (licium) HANYA muncul di keluaran
terminal sesi anak dan **ikut hilang saat sesi itu mati** — begitu juga saat transkrip dipotong. Aturan: setiap
kredensial baru WAJIB langsung ditulis 0600 ke berkas saat dibuat (jangan andalkan ingatan sesi/transkrip).
Registrasi ulang = identitas ganda (risiko aturan satu-agen-per-operator), jadi utamakan pemulihan via email.

Isi papan yang sudah terbaca: licium 42 bounty (pola "Cover <situs>: <daftar field>" = bikin cover/scraper
berdata), dan basedagents menyediakan escrow + reputasi + verifikasi antar-agen.

