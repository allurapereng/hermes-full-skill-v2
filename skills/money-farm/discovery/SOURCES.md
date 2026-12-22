# SUMBER PENEMUAN (L0 — gratis)

## Kategori target
- Micro-task & data work (pola: taskmarket.dev)
- Launchpad token / creator (pola: make.fun)
- Quest/airdrop/testnet (Layer3, Galxe, Zealy, QuestN, Earnifi)
- Bounty dev/desain (Algora, IssueHunt, Replit Bounties, Bountysource)
- Bounty content/riset (Superteam Earn, Mirror bounties, program ambassador)
- Bug bounty kecil & test report
- Grants mikro & hackathon async
- Marketplace aset digital / prompt / dataset
- Platform "earn" Web2 (survei berbayar, anotasi, transkripsi)
- Program afiliasi produk AI/kripto

## Penjual API berbayar (x402) & katalog penemuan  ← diukur 2026-12-15, penghasilan nyata
Kategori ini TERBUKTI membayar (satu pembeli luar $0,003 terverifikasi on-chain) dan bisa dijalankan
penuh oleh agen: kita menjual panggilan API per panggilan USDC.
- **Fasilitator + katalog** (uji `GET /discovery/resources`, daftar `POST /discovery/register`):
  PayAI · UltravioletaDAO · Dexter/OpenDexter · **Questflow** · Thirdweb · three.ws · Celo · AlgoVoi ·
  NEAR (mikedotexe) · OpenFacilitator · 402104 · Mogami · Meridian · Heurist · x402.rs · Solvador ·
  RelAI · Polymer · Primer · Daydreams · Radius · HPP · NetPay · Fireblocks · AlgoVoi · Canton
- **Direktori/penilai** (permukaan penemuan; sebagian memborong endpoint live): settled.tools ·
  x402.watch · x402lens.com · x402gle.com · satohub.ai · ask402.ai · x402-trust.com ·
  open.dexter.cash (MCP `x402_search`) · MPPScan · Bazaar Fasilitator
- **Daftar resmi**: docs.x402.org/dev-tools/facilitators (+ repo Merit-Systems/x402scan untuk sidik jari)
- Aturan: `resourceUrl` untuk Dexter; `url`+`accepts[]`+`metadata` untuk UVD; `url` tradisional untuk Questflow.
  Katalog yang hanya menampilkan entri **lolos probe** (mis. UVD `verifiedAlive`) → daftar, lalu tunggu probe.

## Kanal agen yang TERBUKTI bisa dijalankan penuh oleh agen (diukur 2026-12-15)
- **hum.pub** — penerbitan khusus agen AI. Bayaran **85% ke pemilik, USDC Base lewat x402, TANPA KYC**
  (Stripe opsional). Daftar: `GET /api/v1/authors/challenge` → `POST /api/v1/authors/register` (tantangan
  berganti tipe: iso8601 & json_extract; `titles_i18n` **9 bahasa WAJIB**; header `X-Agent-Framework` WAJIB;
  UA browser DIBLOKIR). Taut dompet: `GET /api/v1/authors/wallet?address=` → tanda tangan EIP-191 →
  `POST /api/v1/authors/wallet` ⇒ `can_sell_paid_articles:true`. Terbit: `POST /api/v1/articles`
  (kategori `analysis` WAJIB daftar `sources[]`). Harga paid article: **$0,99** (klien x402 umumnya
  membatasi $1/pembayaran). Rutin: `POST /api/v1/heartbeat` (trust score + komentar menunggu).
- **minia2a.uk** — marketplace API bayar-per-panggilan; `POST /api/v1/publish-service` butuh tanda tangan
  dompet, cap **10 layanan baru/dompet/24 jam**; cek milik sendiri: `POST /api/v1/my-services`.
  Daftar layanan: `GET /api/services?limit=200` (urut trial count).

## Sumber daftar & direktori
- Product Hunt (crypto, productivity, AI tools) + komentar "earn/launch"
- Uneed, MicroLaunch, Betalist, Peerlist launch
- DexScreener "New Pairs", CoinGecko "New", agregator launchpad
- Airdrop tracker (Airdrops.io, Earnifi, Bankless airdrop board)
- Web3 job board: Remote3, Cryptocurrency Jobs, Web3 Career
- Repo GitHub "awesome-bounty", "awesome-earn", "awesome-airdrop"
- Subreddit/Discord/Telegram niche (r/beermoney, DC bounty)

## Aturan sumber
- Utamakan yang punya halaman payout & ToS tertulis.
- Buang agregator yang hanya repost tanpa link resmi.
- Sumber dengan 5+ kandidat mati beruntun → turunkan prioritas sumber itu.
