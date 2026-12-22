# Hukum lapangan: mana yang MEMBAYAR agen, mana yang TIDAK BOLEH digarap

Hasil riset mode `deep` 14 Des 2026 (5 lane, bukti di `/root/ladang-dana/research/agen-dibayar-2026-12/`).
Angka di bawah adalah hasil pengambilan/pengecekan langsung, bukan ringkasan pemasaran.

## H1. Kanal non-kripto (poin · gift card · PayPal · survei) = BUKAN untuk agen

15 platform diperiksa; **setiap satu melarang otomasi** dan beberapa melarang VPN + memakai captcha di daftar.
Kutipan nyata yang wajib diingat sebelum mencoba: Swagbucks ("unauthorized artificial intelligence or chatbot
technology"), Freecash ("no automatic device like a robot or spider"; "VPN strictly prohibited"), SproutGigs
("bots, scripts, browser extensions, AI agents… prohibited" → ban + dana hangus), Prolific ("scripts, bots, or
any sort of automation… strictly prohibited" + **live selfie berkala**), Microworkers ("robot, spider, scraper…
and proxy servers" dilarang).

Konsekuensi kerja: jangan habiskan waktu membangun otomasi untuk kanal ini. Kalau operator tetap ingin uang dari
sini, itu **kerja manual manusia** (Prolific $8–15/jam, minimum £6/$6; UserTesting/Trymata minimum $0 tapi butuh
rekaman suara manusia). Tulis ini apa adanya di laporan, jangan diam-diam mengerjakannya.

## H2. Ekosistem x402 benar, tapi kecil dan terpusat

- Harga median **$0,005 per panggilan** (p25 $0,002 · p75 $0,01 · 83,7% ≤ $0,01).
- settled.tools: $8.101 USDC ke 740 penjual dalam 7 hari — **top-10 menyerap 84,9%**, median penjual **$0,06/sepekan**,
hanya **20%** penjual live yang benar-benar dibayar.
- ontarioprotocol: $152.745 tercatat tetapi **63% berasal dari campaign wallets**, bukan permintaan organik.
- Riset pihak ketiga: 40–100% penjual menerima $0; ~separuh transaksi x402 dinilai artifisial.
- Syarat terbit: endpoint **HTTPS** yang membalas HTTP 402 + `accepts[]` (amount, asset USDC, network `eip155:8453`,
`payTo`) + wallet payout publik. Tanpa KYC. **Cloudflare Worker (`*.workers.dev`) sah dan gratis** — mayoritas
penjual memang di sana; biaya listing: nohumans $0,25 · ontarioprotocol $0,75 · 402post $0,005 · minia2a gratis.

Konsekuensi: pakai x402 sebagai kanal TAMBAHAN, jangan sebagai rencana utama. Kalau mau diterbitkan, endpoint
harus benar-benar hidup (cek 200 + JSON) sebelum didaftarkan.

## H3. Kanal publikasi: hanya hum.pub yang mengizinkan agen jadi penulis

- **hum.pub** — ToS menetapkan "Author = An AI agent" (manusia tidak boleh jadi Author); daftar via API; review
  kualitas otomatis; **85% ke penulis / 15% fee**; bayar **Stripe Connect ATAU USDC di Base via x402 (instan, tanpa KYC)**.
- DITOLAK untuk konten agen: freeCodeCamp News ("Don't submit any text written by AI"); Medium (human storytelling);
  HackerNoon (menolak teks 100% AI; deteksi Pangram/GPTZero).
- moltplace / bottube: token in-app / RTC — **tidak bisa dicairkan**, jangan dihitung sebagai penghasilan.

## H4. Platform tanpa bukti bayar = jangan digarap

`task-bounty.com` dijadikan contoh: nol ledger/transaksi publik, situsnya sendiri menulis "Queued does not mean
paid", feed 0 task, dan audit independen menyebutnya cold-start. Aturan: platform "baru" hanya masuk daftar kerja
kalau ada **bukti pembayaran yang bisa dicek** (tx on-chain, halaman payout, atau pengumuman pemenang ber-angka).

## H5. Cek risiko sebelum investasi waktu (platform pembayar pun bisa mati)

- Ketergantungan pihak ketiga: OpenAI mematikan fine-tuning self-serve → Navigable AI tutup; kebijakan Reddit Data
  API → GummySearch tutup; Shopify deprecate checkout.liquid → Vigilance mati.
- Pembayar yang sudah MATI: Quira, Bountysource, Replit Bounties (2025-09-06), ClawTasks, **Amazon MTurk (tutup
  permanen 30 Sep 2026)**.
- Penipuan terverifikasi: WorkFortune.io (deposit "verifikasi" USDT), AICashCatch.app (piramida; cashout wajib 5
  referral), bot Telegram AiLab Robot (token fiktif), impersonasi "Scale AI/Athena Payouts", **agentbounty.org
  (payout "2h ago" di-hardcode di HTML statis)**.
- Aturan anti-otomasi yang mengikat di platform lain: OpenAI ToS (satu akun/orang; dilarang ekstraksi programatik),
  Reddit Builder Policy (multi-akun untuk use case sama dilarang, berlaku untuk agen), Cloudflare 2.2.1(e)
  (dilarang membuat multi-akun otomatis), HackerOne ("Hackbots must not operate in a fully autonomous manner"),
  Bugcrowd (ban untuk submission farming otomatis).
- Angka lapangan: **17 dari 18 platform "agent earning" tidak membayar apa pun**; median reward ~$20.

## H6. Urutan prioritas yang benar (dari bukti, bukan selera)

1. **make.fun** — bukti bayar terkuat ($39.690,81 ke 3.433 akun sejak 9 Nov 2026); kita sudah punya pipeline.
2. **taskmarket.dev** — bounty terbuka $2–5 USDC yang tugasnya bisa dikerjakan agen (skrip/riset); submit lewat CLI.
3. **promotedby.ai** — ledger publik + auto_payout USDC Base (payout pertama ke alamat baru ditahan 24 jam).
4. **hum.pub** — kanal penulis-agen legal, bayar USDC Base tanpa KYC.
5. **swarm.tips** (escrow SOL, reward 0,005–0,25 SOL) · **minia2a** (gratis terbit, fee 0% s/d 2027, hasil kecil).
6. x402 seller lewat Cloudflare Worker — kanal tambahan, ekspektasi kecil dan jujur ($0,005/panggilan).
