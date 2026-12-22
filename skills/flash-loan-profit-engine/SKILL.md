---
name: flash-loan-profit-engine
description: 'Use when hunting flash-loan arb that must net profit.'
version: 1.3.0
author: Hermes Agent
license: MIT
category: defi
tags: [web3, flashloan, arbitrage, base, mev, profit]
triggers: [flash loan arb base, pinjaman balancer tanpa fee, hitung laba bersih arb, mesin arb tidak untung]
dependencies: [foundry, python3, rpc]
metadata:
  hermes:
    category: defi
    tags: [web3, flashloan, arbitrage, base, mev, profit]
    related_skills: [contract-target-discovery, vesting-drip-hunter, onchain-security-toolkit]
---
# Mesin laba flash loan (versi keras)

Skill ini lahir dari dua sumber yang saling menguatkan: **pengukuran lapangan kita sendiri** dan
**repo publik yang mempublikasikan kegagalannya**. Aturannya sederhana: kalau laba tidak terbukti
secara deterministik sesudah SEMUA biaya, jangan kirim transaksi.

## When to Use

- Menjalankan pencarian arbitrase dengan modal pinjaman (Balancer fee 0) di Base/L2 EVM.
- Menilai apakah sebuah "peluang" hasil scanner layak ditembak atau hanya ilusi persen.
- Merancang ulang mesin yang selama ini menembak tapi tidak pernah untung.

- Bukan untuk: arb lintas-chain/bridge atau sandwich MEV (kelas lain), dan bukan untuk menembak mainnet tanpa simulasi fork.

## Laporan uang (format yang diminta pemilik)

- Setiap laporan saldo berbentuk tabel: **masuk** (+), **keluar** per kategori (− dengan jumlah tx dan rata-rata),
  lalu **saldo kini** dan persentase terhadap kiriman. Hitung biaya dari receipt (`gasUsed × effectiveGasPrice`),
  bukan dari perkiraan; selisih yang tak terlacak ditulis apa adanya.
- Pisahkan **hadiah/potensi** dari **uang yang sudah masuk**. Selama belum ada tx yang menaikkan saldo, statusnya
  `RUGI <nominal biaya>` dan pemasukan `$0,00` — jangan menyebut nilai bounty sebagai pendapatan.
- Sebut jumlah percobaan yang menghasilkan nol sebagai bukti kerja, dan sebutkan kelas yang BELUM diuji.

## Pitfalls

- **Gap antar-venue pada token "orphan" = terkunci.** Dua pool beda pabrik (Sushi vs UniV2) dengan pasangan token sama bisa berbeda 2,42x (round-trip +134%) sementara tokennya tidak punya pool WETH/USDC di venue mana pun dan vault Balancer memegang 0 — mustahil dimasuki tanpa sudah memiliki token. Periksa jalur masuk (langkah 1) sebelum menyebutnya peluang.

- Menghitung profit dari **harga spot** bukan hasil quote → selalu terlalu optimis.
- Lupa L1 fee di Base → biaya tampak 10x lebih murah dari kenyataan.
- Eksekusi paralel di pool yang sama tanpa re-quote → frontrun sendiri.
- Berhenti pada pasangan populer karena "pasti ada peluang" — justru di situ kompetisi paling padat.
- Membandingkan saldo kontrak sebelum/sesudah sebagai bukti: kontrak pool berubah karena trader lain.
- `eth_call` yang tidak revert pada kontrak ber-`fallback` bukan bukti apa pun.
- Menembak karena "kasihan mesinnya diam": tanpa laba > 5× gas, setiap tx hanya mengurangi saldo gas.
- Menyimpulkan mesin sehat dari status PM2 atau dari jumlah putaran; yang sah hanya baris ledger berisi tx + delta saldo.
- Biaya di Base punya **tiga komponen**: L2 execution fee, L1 data fee, dan operator fee (bila parameter operator nonzero). Menghitung hanya gas L2 membuat laba tampak lebih besar dari kenyataan.
- `eth_call`/quote tanpa memperhitungkan L1 data fee bisa lolos di simulasi lalu merugi saat tx terkirim; untuk tx yang waktunya fleksibel, gas L1 lebih murah di luar jam sibuk.
- Deposit L1→L2 (tipe `0x7e`) bebas L1 data fee, jadi jangan memakai tx deposit sebagai pembanding biaya arb.

## Verifikasi

- Ledger wajib memuat: rute, ukuran, laba simulasi, biaya, tx, delta saldo kita, verdict.
- Satu mesin sehat bila membuktikan dua hal: (a) menolak peluang palsu dengan alasan, (b) mengeksekusi peluang nyata sampai saldo naik.
- Jalankan 3 putaran sebelum menyimpulkan mesin jalan: log harus menunjukkan scan → filtrasi → verdict.
- Kontrol negatif: peluang dengan laba simulasi < 5× gas wajib berstatus `TOLAK`; bila terkirim, gerbang biaya rusak.
- Biaya dihitung dari receipt (`gasUsed × effectiveGasPrice` + L1 fee Base), bukan dari perkiraan.

## Skrip

- `contract-target-discovery/scripts/fl_scan2.py` — pemindai luas (factory + ternary search + Quoter).
- `/root/ladang-dana/fl_auto.py` — loop otomatis: scan → simulasi → tembak → verifikasi (PM2 `fl-auto`).
- Kontrak eksekutor `FlashArb`: kerangka siap-pakai di `templates/FlashArb.sol` (pinjam Balancer → beli pool murah → jual pool mahal → repay → sisa ke wallet, `run()` mengembalikan laba).
- `/root/ladang-dana/fee_lapor.py` — akuntansi untung/rugi dari receipt (biaya gas nyata per label + pemasukan), mencetak tabel net + verdict `UNTUNG`/`RUGI`; pakai ini untuk menjawab "untung atau rugi", bukan hitungan kepala.
- Pemantau sinyal cepat: `mon.py` (jalankan di samping anvil fork) untuk melihat gap bergerak tanpa menembak.
- Kelas saudara yang sering lebih gemuk: `skim_buru.py` (surplus pool) dan skill `vesting-drip-hunter`.

## Rujukan lanjutan

- `references/likuidasi-berbonus-aave-v3-ber-modal-nol-yan.md`
- `references/fakta-yang-sudah-dibuktikan-jangan-diulang.md`
- `references/procedure.md`
- `references/otomatisasi-yang-tidak-boleh-mati.md`

## Sumber diperiksa

- `https://docs-v2.balancer.fi/reference/contracts/flash-loans.html` — Vault `0xBA12222222228d8Ba445958a75a0704d566BF2C8`, biaya flash loan saat ini 0 (dibuka 2026-12-21).
- `https://raw.githubusercontent.com/Uniswap/v3-periphery/main/contracts/lens/QuoterV2.sol` — sumber quoter V2 untuk simulasi harga (diambil 2026-12-21).
- `https://docs.base.org/specifications/transactions/network-fees` — tiga komponen biaya Base: L2 execution, L1 data, operator fee (dibuka 2026-12-21).
