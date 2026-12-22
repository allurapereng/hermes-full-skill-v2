---
name: hx-poc-flashloan-manipulasi-nav
description: 'Use when NAV vault pakai harga DEX yang bisa digeser.'
version: 1.1.0
author: kurasi-hermes
license: GPL-SHAREALIKE
category: security
tags: [defi, flashloan, oracle-manipulation, erc4626, vault, foundry]
triggers: [vault pakai harga DEX, NAV bisa digeser, bukti flashloan]
dependencies: [forge, cast, anvil, jq]
metadata:
  hermes:
    category: security
    tags: [defi, flashloan, oracle-manipulation, erc4626, vault, foundry]
    related_skills: [hx-anvil-fork-uji, flash-loan-profit-engine]
---

# Flashloan → geser harga DEX → deposit/redeem vault di NAV palsu

Kelas bug: vault menghitung nilai aset dari **harga spot pool DEX** (bukan TWAP/oracle), sehingga penyerang
meminjam besar (flashloan), menggeser harga pool, lalu deposit atau redeem di harga palsu, mengembalikan
pinjaman, dan membawa selisihnya.

Harga share ERC-4626 adalah `totalAssets()/totalSupply()`; deposit dan redeem dibulatkan ke bawah (menguntungkan
vault), jadi selisih yang diklaim harus diukur dalam wei, bukan persen kira-kira.

Lingkungan: **fork mainnet** blok tetap. Butuh dana? Tidak — modal dari flashloan Morpho. Tahun insiden: 2025.

## When to use

- Vault/pool menghitung `totalAssets` atau harga share lewat `getReserves`/pool spot.
- Ada jalur flashloan tersedia (Morpho, Aave, Balancer) di rantai yang sama.
- Perlu bukti selisih saldo, bukan sekadar pembacaan kode.

Bukan untuk: oracle Chainlink/TWAP, atau bug share-accounting tanpa DEX.

## Prasyarat

- LABBANK ter-clone (`~/.hermes/labs/defihacklabs`), berkas: `src/test/2025-11/DRLVaultV3_exp.sol`.
- `forge --version` (Foundry), RPC arsip (`cast code <alamat> --block <blok> --rpc-url $RPC` harus mengembalikan bytecode).
- Blok fork = blok serangan − 1 (contoh: 23.769.387 − 1).

## Prosedur

1. Pastikan RPC benar-benar arsip (non-arsip membalas kosong tanpa galat):
```bash
cast code 0xVAULT --block 23769386 --rpc-url "$RPC" | head -c 20
```
2. Jalankan PoC apa adanya dengan env RPC arsip:
```bash
cd ~/.hermes/labs/defihacklabs
MAINNET_RPC_URL="$RPC" forge test --contracts ./src/test/2025-11/DRLVaultV3_exp.sol -vv
```
3. Baca urutan serangan: `flashLoan` → swap di router → `deposit`/`redeem` vault → swap balik → bayar pinjaman.
```bash
sed -n '70,150p' src/test/2025-11/DRLVaultV3_exp.sol
```
4. Ukur harga pool sebelum/sesudah swap pertama (log PoC menampilkan `WETH Price` dan saldo vault), dan bandingkan
   harga share vault di blok yang sama sebelum serangan:
```bash
cast call 0xVAULT "convertToAssets(uint256)(uint256)" 1000000000000000000 --block 23769386 --rpc-url "$RPC"
```
5. Ambil bukti akhir: selisih saldo ETH/WETH penyerang sebelum vs sesudah, dan saldo vault yang terkuras.
6. Untuk memastikan bukan kebetulan: naikkan blok fork beberapa ratus blok dan jalankan lagi.

## Kriteria bukti

- `forge test` menghasilkan `[PASS]` dan `Suite result: ok`.
- Log menunjukkan harga pool bergeser (mis. `WETH Price after swap` berbeda jauh dari sebelum).
- Saldo vault turun dan saldo penyerang naik pada aset yang sama.
- Setelah pembayaran flashloan, penyerang masih memegang kelebihan (bukan nol).

## Jebakan

- RPC non-arsip: `cast code` kosong, PoC gagal di `setUp` tanpa pesan jelas.
- Blok fork harus **satu sebelum** transaksi serangan; blok serangan sendiri sudah memuat state pasca.
- Flashloan Morpho mengembalikan callback; urutan bayar harus di akhir `onMorphoFlashLoan`.
- Fee flashloan (bila ada) harus diperhitungkan — profit bersih = saldo akhir − modal awal − fee.
- `forge test` butuh `--evm-version` default repo; jangan diganti, bisa mengubah hasil di beberapa kontrak.

## Guardrail

- Hanya di fork lokal dari RPC arsip; tidak ada transaksi ke mainnet dan tidak ada private key produksi.
- PoC memakai dana flashloan yang dikembalikan di transaksi yang sama; bila tidak bisa dikembalikan, itu temuan keuangan, bukan bukti.
- Tidak menyerang vault live yang bukan milik lab/bug-bounty; blok fork dan alamat dicatat untuk reproduksi.
- Setelah uji, matikan anvil dan buang berkas env yang memuat RPC berbayar.

## Verifikasi

- Jalankan dua kali; keduanya harus PASS dengan angka identik (blok tetap = deterministik).
- Uji kasus salah: fork 300 blok lebih awal → selisih menyusut atau gagal (bug belum ada).
- Bandingkan `cast call` saldo vault sebelum fork vs log `Before Swap`.
- Simpan 3 baris bukti (PASS, angka harga sebelum/sesudah, selisih saldo) di laporan.

## Rujukan

- `references/drlvault-2025.md` — alamat, blok, urutan serangan.
- `references/dorks.md` — pencarian vault ber-NAV spot (≤25 baris).
- `provenance.md` — sumber PoC (DeFiHackLabs), lisensi Apache-2.0.

## Sumber diperiksa

- `https://openzeppelin.com/news/erc-4626-tokens-in-defi-exchange-rate-manipulation-risks` — risiko manipulasi exchange rate ERC-4626 saat dipakai protokol lain (dibuka 2026-12-21).
- `https://docs.openzeppelin.com/contracts/5.x/erc4626` — definisi exchange rate vault dan pembulatan deposit yang menguntungkan vault (dibuka 2026-12-21).
- `https://github.com/aave/aave-v3-core/blob/master/contracts/flashloan/base/FlashLoanSimpleReceiverBase.sol` — kerangka penerima `flashLoanSimple` Aave V3 (pool + addresses provider) (dibuka 2026-12-21).
