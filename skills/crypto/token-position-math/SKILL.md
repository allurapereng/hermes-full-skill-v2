---
name: token-position-math
description: "Hitung nilai posisi token di MC target dan IDR."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [crypto, position-sizing, market-cap, idr, arithmetic]
triggers: ["nilai posisi kalau mc naik", "berapa mc untuk 100x", "convert usd ke idr", "hitung market cap"]
dependencies: [python3, web_search]
metadata:
  hermes:
    category: crypto
    requires_toolsets: [terminal, web]
---

# Token Position Math — proyeksi MC & konversi fiat

Mengubah posisi yang ditempel (atau contract address) jadi angka yang bisa dipakai: *"berapa nilainya kalau MC ke $X"*, *"MC berapa untuk Nx"*, *"$X berapa rupiah"*.

Scope: **aritmetika posisi + market cap**, plus konversi fiat. Vonis keamanan kontrak milik `hx-m-gmgn-trading`/`solana-token-safety-check`; struktur holder milik analisa holder. Skill ini menjawab *"jadi berapa uangnya"*.

## When to use

- "brp nilai bersihnya kalau MC nya naik jadi $X".
- "kl naik Nx butuh brp MC nya" / "kalau 200x, market cap nya berapa".
- "$X brp rupiah" / "convert to IDR" / "jadi berapa juta".
- Ada kartu tracker token (MC, liquidity, tax, position, entry MC) lalu pertanyaan "what if".

Bukan untuk: menilai keamanan kontrak (`hx-m-gmgn-trading`), memilih entry/exit (`futures-exec-gate`), atau menghitung PnL trade berjangka dengan fee/funding (`futures-trading-playbook`).

## Langkah kerja

1. **Kunci aset dulu** (Step 0 di bawah). Jangan mulai menghitung sebelum chain dan symbol benar.
2. Ambil `supply` dan cek tidak berubah; kalau berubah, nyatakan proyeksi tidak berlaku.
3. Hitung multiplier, nilai baru, pajak jual, profit — pakai `execute_code`/Python, bukan mental.
4. Ambil kurs IDR live (`web_search("USD to IDR exchange rate today")`), sebut kurs + band + waktu.
5. Tulis dalam bentuk output tetap (Step 2) dan sertakan caveat (Step 3).

## Step 0 — Sebelum matematika, kunci aset

Dua jebakan yang sering terjadi:

1. **CA EVM `0x…` tidak menyebut chain-nya.** Bentuk 20 byte sama di eth / bsc / base / arbitrum / hyperevm / robinhood / arc / stable. Sapu, jangan asumsikan `eth`:
   ```bash
   A=0x...; for c in eth bsc base arbitrum hyperevm robinhood arc stable; do
     echo "=== $c ==="; timeout 45 gmgn-cli token info --chain $c --address $A --raw 2>&1 | head -c 400; echo; done
   ```
   Chain pertama yang berisi token = tempat ia hidup; mint launchpad satu-chain (Robinhood/Pons dsb.) hanya ada di SATU chain. CA base58 = Solana — lewati sapuan.
2. **CA yang ditempel bisa bukan token yang sedang dibahas.** Setelah resolve, bandingkan symbol + MC + kontrak dengan konteks chat dan **buka dengan selisihnya** bila beda: *"this CA is STREAM on robinhood, MC $8.9K — NOT the $Pepe you were asking about."*

## Core formulas

```python
multiplier = mc_target / mc_now
value_new  = value_now * multiplier        # token count constant
mc_target  = mc_now * N                    # Nx diukur atas NILAI SEKARANG
mc_target  = mc_entry * N                  # Nx diukur atas MODAL (entry MC)
after_tax  = value_new * (1 - sell_tax)    # pool/sell tax, mis. 0.0199 untuk 1.99%
profit     = value_new - capital
```

Market cap sendiri = `harga × circulating supply` (definisi CoinMarketCap; `support.coinmarketcap.com/hc/en-us/articles/360016193191`). Pakai circulating supply, bukan total/max supply. FDV = harga × total/max supply — jangan pernah dipakai untuk proyeksi "Nx" posisi.

**Cek supply sebelum memproyeksikan** (kesalahan termahal: memakai total supply):

```bash
curl -s "https://api.coingecko.com/api/v3/coins/<id>?localization=false" | jq '.market_data.circulating_supply, .market_data.total_supply, .market_data.market_cap, .has_supply_breakdown'
# rincian: GET /coins/{id}/supply-breakdown → supply_data.{circulating_supply, total_supply, non_circulating_supply}
```

- `has_supply_breakdown=false` → angka circulating di `/coins/{id}` adalah estimasi; sebut itu di caveat.
- `non_circulating_wallets[].anomaly=true` → saldo wallet tidak andal, Circulating Supply API memakai saldo terakhir yang bagus sampai ditinjau manual. Jangan pakai angka itu sebagai kebenaran tunggal.

Selalu sebut asumsinya satu baris: **nilai berskala linear terhadap market cap pada jumlah token tetap.** Ini reprice di atas kertas, bukan fill.

## Step 1 — Fiat (IDR)

- **Jangan mengarang kurs.** Ambil live: `web_search("USD to IDR exchange rate today")`.
- Kutip kurs yang dipakai *dan* band terakhir (mis. "kurs ~18.300–18.500; saya pakai 18.420"). Bukti 21 Des 2026: Wise mid-market `$1 = 18.420 IDR`.
- Konversi minimal dua angka — exit realistis dan angka kertas.
- Bulatkan ke jutaan ("Rp 12,3 juta"). Jangan dump enam desimal.

## Step 2 — Bentuk output (preferensi user — jaga identik tiap kali)

1. Headline tebal berisi jawaban **dan** multiplier.
2. Tabel ringkas `Sekarang | @ target` dengan baris: Kapitalisasi, Multiplier, Nilai bersih, Setelah pajak jual, vs modal awal.
3. Baris `Rumus:` eksplisit dalam notasi user (`Nilai baru = Nilai sekarang × (MC target ÷ MC sekarang)`), bukan prosa.
4. Blok caveat.
5. TL;DR satu baris yang diakhiri kelipatan modal ("profit ~$79 ≈ 18x modal").

Bahasa: Indonesia, sapaan "Bos". Angka di depan, tanpa basa-basi.

## Step 3 — Caveat (wajib, jangan dilewati)

- **Nilai kertas ≠ realisasi.** "Nilai bersih" tracker = mark-to-market, bukan fill.
- **Likuiditas yang mengikat.** Hitung exit ÷ kedalaman pool. Di atas ~2–5% pool, slippage memotong hasil — beri band potongan, jangan hanya kutip bruto.
- Kalau MC naik **organik**, likuiditas biasanya naik bareng → slippage berhenti mengikat. Katakan itu alih-alih menakut-nakuti dengan angka pool statis.
- Kenakan sell tax ke bruto dan tampilkan net.
- Konversi IDR menambah spread exchange + biaya transfer.

## Contoh (Pepe/PeiPei, Robinhood, CA `0x9bc7957d…`)

Posisi 84,15K $Pepe · net $4,03 · entry MC $54.399 · modal ±$4,58 · pool $10.130 · sell tax 1,99%.

| Tanya | Hasil |
|---|---|
| MC → $1.000.000 | 20,67x → $83,30 → $81,65 setelah pajak → **+18,2x modal** |
| 200x nilai sekarang | MC $9.676.400 → $806 → ~$790 → **~175x modal** |
| 200x modal | MC ~$11,0M (basis beda) |
| $700 → IDR | ≈ Rp 12,9 juta @ 18.420 (21 Des 2026); band $700–806 → Rp 12,9–14,8 juta |

Cek cepat: 700 × 18.420 = 12.894.000 → "Rp 12,9 juta". Hitung ulang dengan kurs yang diambil saat menjawab, jangan menyalin angka ini.

## Edge case

- Supply berubah (mint/burn/rebuy) → proyeksi linear tidak berlaku; katakan.
- Token dengan tax beli dan tax jual berbeda → kenakan keduanya di round-trip, bukan hanya jual.
- Likuiditas < 2% dari posisi → angka kertas tidak bisa direalisasi; tampilkan sebagai "teori", bukan target.
- CA satu chain (launchpad) yang di-sweep ke chain lain bisa memberi token bernama sama — cocokkan kontrak.
- Kurs bergerak >1% sejak diambil → sebut ulang atau minta konfirmasi.

## Guardrail

- Jangan pernah menyajikan kelipatan MC × nilai bersih sebagai cash-out tanpa haircut likuiditas.
- Jangan memilih salah satu dari dua basis "Nx" secara diam-diam — jawab basis nilai sekarang dulu, lalu cross-check entry MC.
- Jangan mengarang kurs, supply, atau harga pool.
- Jangan mengarahkan pertanyaan "berapa nilai bag" ke vonis keamanan kontrak.

## Kriteria selesai

- Chain, symbol, MC sekarang, supply, dan waktu sumber disebut.
- Tabel mengikuti bentuk Step 2 dengan `Rumus:` dan caveat; kurs IDR disertai sumber + jam.
- Semua angka dihitung dengan alat (Python), bukan dugaan.

## Verifikasi

- Jalankan ulang perhitungan 2×; hasil harus sama.
- Uji satu kasus sah dan satu kasus salah (CA chain lain) — keduanya harus memberi jawaban berbeda yang eksplisit.
- Klaim selesai hanya setelah keluaran alat diperiksa.

## Sumber

- `https://docs.coingecko.com/reference/coins-id-supply-breakdown` — `supply_data`, `non_circulating_wallets[].anomaly`, flag `has_supply_breakdown`.
- `https://support.coinmarketcap.com/hc/en-us/articles/360016193191` — definisi market cap = harga × circulating supply.
- `https://docs.coingecko.com/reference/coins-id` — field `market_data.circulating_supply` / `total_supply` untuk cross-check.
