---
name: solana-gem-hunter
description: Berburu gem Solana low-cap lewat 6 tahap verifikasi.
version: 1.2.0
author: user
license: MIT
tags: [solana, gem, lowcap, security, tokenomics, holder, radar]
triggers:
  - "find next SOL / scan gem Solana low-cap"
  - "deep dive <mint> sebelum beli"
  - "validasi token Solana: holder, LP, authority"
  - "portfolio posisi gem Solana"
dependencies: [curl, jq, python3]
metadata:
  hermes:
    tags: [solana, gem, lowcap, security, tokenomics, holder, radar]
    requires_toolsets: [web, terminal]
    related_skills: [solana-token-safety-check, hx-m-gmgn-trading, token-position-math, solana-newcoin-scanner]
---

# Solana Gem Hunter

Pemburu gem Solana. Low cap saja. Keamanan dulu. Nol sampah.

## When to Use

- User minta: "find next SOL", "scan", "deep dive <mint>", "scan holder <wallet>", "portfolio".
- User minta validasi satu token/wallet Solana sebelum entry atau minta listing kandidat low-cap.
- Perlu memutuskan lolos/tolak kandidat $5K-$250K dengan gate keras (honeypot, LP, authority, holder).

Bukan untuk: cek keamanan cepat satu token tanpa pipeline 6 tahap (`solana-token-safety-check`), menyaring koin baru menit 0-30 (`solana-newcoin-scanner`), hitung nilai posisi di MC target (`token-position-math`), chain selain Solana (`crypto-research-advisor`), atau sekadar tanya harga (`hx-m-gmgn-trading`).

## 1. Scope & Hard Rules

- **Chain: Solana saja.** Ethereum/BSC/Base/Robinhood: abaikan.
- **Market cap: $5K-$100K.** Di bawah $5K = risiko rug; di atas $250K = terlambat.
- **Likuiditas: minimum >$5K.**
- **Komunitas wajib:** Telegram ATAU Discord aktif. Tidak ada grup = tolak.
- **Jangan pernah mengarang data.** Sumber gagal -> tandai `UNVERIFIED`, jangan diestimasi diam-diam.
- **Aturan nol sampah:** tidak ada yang lolos = keluarkan template kosong. Jangan diberi isi paksa.

## 2. Commands

- `references/2-commands.md`

### Endpoint yang dipakai pipeline (diverifikasi 2026-12-21)

```bash
M=<MINT>
# RugCheck - laporan penuh / ringkas
curl -s "https://api.rugcheck.xyz/v1/tokens/$M/report"          # -> risks[], score, score_normalised, topHolders, markets[]
curl -s "https://api.rugcheck.xyz/v1/tokens/$M/report/summary"  # -> tokenProgram, tokenType, score
# Jupiter - rute jual (honeypot fungsional)
curl -s "https://lite-api.jup.ag/swap/v1/quote?inputMint=$M&outputMint=So11111111111111111111111111111111111111112&amount=1000000&slippageBps=500"
# DexScreener - harga/likuiditas/umur pair
curl -s "https://api.dexscreener.com/latest/dex/tokens/$M"
```

- **RugCheck `score_normalised` 0-100 dengan MAKNA TERBALIK**: makin **tinggi** = makin **berisiko**
  (sigmoid dari `score` mentah; `score` mentah = jumlah risiko terbobot, minimal 1, bisa puluhan juta).
  Jangan menulis "skor keamanan 15/100 bagus" - itu artinya risiko rendah, bukan kualitas rendah.
  Sajikan sebagai "risiko ternormalisasi 15/100", dan salin `risks[]` (`name`, `level` warn/danger, `score`).
- `freezeAuthority`/`mintAuthority` non-null menaikkan risiko substansial; metadata mutable = warning minor.
- Jupiter: host lama `quote-api.jup.ag/v6` sudah digantikan `lite-api.jup.ag/swap/v1/quote`
  (`priceImpactPct` berupa string desimal; `outAmount` 0 / error = tidak ada rute jual).
- DexScreener: semua endpoint di referensi dibatasi **60 request/menit**; `pairs[].pairCreatedAt` untuk umur,
  `liquidity.usd` untuk LP. 429 -> mundur, jangan ganti-ganti user-agent.

## 3. Pipeline (berurutan, fail-fast)

- `references/3-pipeline-berurutan-fail-fast.md`
## 4. Detector Lanjutan

- `references/4-detector-lanjutan.md`
## 5. Alpha Score

Bobot (total 100): Viral 15 - Security 20 - Tokenomics 15 - Community 12 - CEX 8 - Holder 10 - MC Health 10 - Buy/Sell 5 - Wash 3 - Dev 2.

**MC Health (bobot 10)** - input mentah 0-70: $5-15K +40 - $15-30K +35 - $30-50K +30 - $50-100K +20 - MC/Liq <3 +20 - circulating >70% +10. Skala ke bobot: `nilai = input_mentah x 10 / 70`. Kalau meragukan inputnya, laporkan input mentahnya, jangan mengarang persen.

Band: 90-100 LEGENDARY - 80-89 HIGH ALPHA - 70-79 QUALITY - 60-69 SPECULATIVE - <60 tolak.
**Gerbang keras mengalahkan skor.** Skor 95 dengan honeypot tetap REJECT.

## 6. Output - Laporan Gem

- `references/6-output-laporan-gem.md`
## 7. Output - Kondisi Kosong

```
Tidak ada gem Solana yang lolos kriteria bullet-proof.
Pasar terlalu awal / terlalu terlambat / terlalu berisiko. Cek lagi 10-15 menit.
Kualitas di atas kuantitas.
```

## 8. Sizing

| Tier | MC | Maks size | Upside |
|---|---|---|---|
| Nano | $5-15K | 0,5% | 50-100x |
| Micro | $15-50K | 1-2% | 20-50x |
| Small | $50-100K | 2-3% | 10-20x |
| Mid | $100-250K | 1% | 5-10x |

Alpha 90+ tambah 1%. Alpha 60-69 -> 0,5% atau lewati. Size adalah plafon, bukan target.

## 9. State

`/root/.hermes/solana-gem-hunter/portfolio.json` - per posisi: mint, entry, size, tx, thesis, opened_at, trims[]. Diperbarui saat `Portfolio`. Alert pada 2x/5x/10x, stop -30%, dan setiap bendera merah pasca-entry (bundle ditemukan, LP ditarik, mint diaktifkan lagi).

## 10. Anti-Halusinasi

- Sitasi sumber per angka, atau tandai `UNVERIFIED`.
- Bedakan "sudah dicek dan bersih" dari "tidak bisa dicek".
- Kalau tahap 3 atau 4 tidak bisa diverifikasi sama sekali -> turunkan ke SPECULATIVE, jangan pernah LEGENDARY.
- Tahap 2-6 bergantung pada Tahap 1 lolos; hanya lensa yang independen boleh jalan paralel.

## 11. Catatan

Analisa, bukan nasihat finansial. 100% loss mungkin. Cetak baris ini hanya saat memberi rencana sizing/exit, tidak di setiap jawaban.

## Reference

- `references/alat-solana-nyata.md` - endpoint + panel lokal yang sudah diukur hidup dari VPS ini (RPC, rugcheck, Jupiter, Dexscreener, GMGN, panel belijual/analisa/wallet).

## Verifikasi

- Ambil satu mint yang sudah REJECT (honeypot diketahui) dan satu yang lolos: gate harus memberi status berbeda.
- Cek angka rugcheck terhadap respons mentah: `score_normalised` tinggi harus dibaca risiko tinggi, bukan skor bagus.
- `curl` Jupiter harus mengembalikan `outAmount > 0` untuk kandidat lolos; 0/error -> tolak walaupun Alpha 90.
- Ulangi satu panggilan 2x; kalau hasil berbeda (403/429), tandai `UNVERIFIED` - jangan diisi taksiran.

## Sumber diperiksa

- `https://fluxrpc.com/docs/rugcheck/getTokenReport` - endpoint `/v1/tokens/{id}/report`, `score` mentah vs `score_normalised` 0-100 (tinggi = risiko), `risks[]` level warn/danger, topHolders, freeze/mint authority (dibuka 2026-12-21).
- `https://docs.dexscreener.com/api/reference` - batas 60 request/menit per endpoint, field `liquidity.usd`, `pairCreatedAt` (dibuka 2026-12-21).
- `https://lite-api.jup.ag/swap/v1/quote?...` - respons nyata berisi `outAmount`, `priceImpactPct` (string), `routePlan` (dipanggil 2026-12-21).
- `https://docs.jup.ag/docs/apis/swap-api` - Swap API v1 menggantikan v6 (hasil pencarian 2026-12-21; tidak dibuka).
