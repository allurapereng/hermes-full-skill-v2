---
name: pumpfun-new-coin-sniper
description: "Saring coin baru Pump.fun menit 0-30, go/no-go."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [crypto, solana, pumpfun, sniper, memecoin, screening]
triggers: ["coin baru Pump.fun", "masuk menit 0-30", "sniper pump fun", "saring token baru"]
dependencies: [web_search, web_extract, python3, solana-rpc]
metadata:
  hermes:
    category: crypto
    requires_toolsets: [terminal, web]
---

# Pump.fun New-Coin Screener

## When to use

- User mengirim CA / link / ticker coin Pump.fun yang baru lahir dan bertanya "aman tidak?" atau "masuk sekarang?".
- User minta cara hunting coin baru (menit 0-30) tanpa jadi exit liquidity.
- User minta bantuan sizing atau exit rule untuk entry super awal.
- Perlu memutuskan apakah sebuah launch layak dikejar atau langsung dibuang, dengan angka.

Bukan untuk: coin yang sudah mapan/graduated lama (`pumpfun-expert` untuk fee & odds), eksekusi buy/sell on-chain (`hx-m-gmgn-trading`), atau analisa teknikal koin di luar Pump.fun (`crypto-analyst`).

## Prinsip dasar (sampaikan ke user sekali)

1. Kamu tidak akan menang lomba kecepatan melawan sniper. Edge kamu adalah **membaca data 2-10 menit pertama** lebih baik dari retail lain, bukan lebih cepat dari bot.
2. Hampir semua coin baru mati. Data pumpdata.fun (Des 2026): **1,61% graduate dalam 24 jam, 1,73% dalam 7 hari** dari 298.255 coin (5–11 Des 2026); rentang harian 1,31–1,90%. Tujuan screener ini **membuang 90% coin yang sudah pasti kalah**, bukan menemukan pemenang.
3. Setiap red flag diterjemahkan ke "apa yang akan dilakukan orang di baliknya", bukan label.

## Langkah kerja

Saat user mengirim CA / link / ticker coin baru:

1. Catat umur coin (menit sejak lahir), mcap, % curve terisi, jumlah holder.
2. Jalankan **Checklist Hard-Kill** (bagian A). Satu saja kena → NO. Berhenti.
3. Jalankan **Skor Kualitas** (bagian B). Tampilkan skor dan alasan tiap poin.
4. Jika GO: hitung biaya round-trip, posisi, dan exit rule (bagian C & D).
5. Jelas sebutkan apa yang **tidak bisa kamu lihat** dan arahkan user ke tool yang bisa (bagian E).

Jangan pernah bilang "aman". Bilang "tidak ada red flag yang terlihat per menit X, dan ini yang masih bisa salah".

## Fakta biaya yang mengubah hitungan (per Des 2026)

- **Bonding curve**: total 1,25% per trade = creator 0,30% + protokol 0,93% + LP 0,02%. Round-trip beli+jual ≈ 2,5% sebelum slippage dan priority fee. Sumber: `pump.fun/docs/fees` (update 7 Des 2026).
- **Graduasi**: biaya 0,015 SOL per coin; create coin tanpa platform fee (hanya sewa akun).
- **Block 0 Tax**: program curve sudah mendukung pajak tambahan untuk trade di slot yang sama dengan pembuatan coin, tapi **tarifnya 0 sampai pemberitahuan berikutnya** (live 27 Nov 2026, `pump-fun/pump-public-docs/docs/BLOCK0_TAX.md`). Jangan lagi mengklaim "block0 +1% pasti kena". Creator coin **dibebaskan** (`tax_exempt_creator` di BondingCurve), dan tarif dibaca on-chain di `Global::block0_tax_bps` (akun `4wTV1YmiEkRvAtNtsSGPtUrqRYQMe5SKy2uB4Jjaxnjf`, byte 1096..1104). Kalau nilainya > 0, baru hitung ulang.
- Creator fee bisa diarahkan ke Holder Rewards atau charity sejak launch; adanya itu bukan red flag.

## G. Logging

Minta user mencatat tiap trade: CA, menit masuk, skor B, size, entry, exit, fee total, alasan exit. Setelah 30 trade, hitung win rate dan avg R. Tanpa data ini user tidak tahu apakah screener ini bekerja untuk dia — dan kebanyakan orang akan menemukan bahwa edge-nya ada di **menolak lebih banyak coin**, bukan memilih lebih baik.

## Contoh

```
CA: <mint>  umur 4m  mcap $38k  curve 62%  holder 214
A. Hard-kill: mint/freeze renounced ✓ · LP burnt/curve ✓ · top10 71% ✗ → NO
Keputusan: tolak. Alasan: top10 71% (bukti: getTokenLargestAccounts), satu wallet bisa jual ke pasar tipis.
```

Contoh hitungan biaya: posisi $50, round-trip fee 2,5% ≈ $1,25, slippage kurva tipis 3–8% → butuh kenaikan > ~6% hanya untuk impas.

## Edge case

- Umur < 2 menit: data holder/top10 belum stabil; nyatakan "terlalu awal, data belum cukup" alih-alih GO.
- Coin baru graduate: fee pindah ke ladder PumpSwap (creator 0,95% di 420–1.470 SOL) — hitungan curve tidak berlaku lagi.
- Block 0 tax diaktifkan di tengah sesi: pembaca `block0_tax_bps` akan berubah; cek ulang sebelum menyatakan biaya.
- Bundle dev terdeteksi tapi creator address sama dengan wallet yang membeli di blok pertama → anggap satu aktor.
- Metrik panel berbeda dari RPC (holder 214 vs 190): sebut sumber dan waktu, jangan rata-ratakan.

## Guardrail

- Tidak ada eksekusi order dan tidak ada janji return; sizing maksimal disebut sebagai fraksi bankroll.
- Jangan pernah memakai angka holder/mcap tanpa menyebut sumber + waktu.
- Jangan menyarankan menyembunyikan wallet, wash trading, atau bundle untuk memancing pembeli.
- Jika data on-chain tidak bisa diambil (RPC 429 metode), katakan terbuka — jangan menebak.

## Kriteria selesai

- Umur, mcap, % curve, holder disebut dengan angka.
- Tiap butir A punya bukti yang disebutkan; butir yang tidak bisa diperiksa dinyatakan terbuka.
- Skor B ditampilkan lengkap dengan alasan per poin; biaya round-trip, break-even, size, exit rule ditulis sebelum rekomendasi.
- Tidak ada kata "aman" dan tidak ada janji return.

## Referensi

- `references/a-checklist-hard-kill-satu-kena-jangan-masuk.md` — A. Checklist Hard-Kill
- `references/b-skor-kualitas-hanya-untuk-coin-yang-lolos-.md` — B. Skor Kualitas
- `references/c-biaya-sizing-hitung-jangan-kira-kira.md` — C. Biaya & sizing
- `references/d-exit-rule-ditentukan-sebelum-beli.md` — D. Exit rule
- `references/e-yang-tidak-bisa-dilihat-agent-dan-ke-mana-.md` — E. Yang tidak terlihat
- `references/f-pola-rug-yang-harus-bisa-dikenali-edukasi-.md` — F. Pola rug
- `references/pitfalls.md` — pitfall lapangan
