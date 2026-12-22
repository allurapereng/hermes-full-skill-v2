---
name: aave-v3-liquidation-bot
description: "Likuidasi Aave V3 tanpa modal lewat flash loan."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [defi, aave, liquidation, flash-loan, keeper]
triggers: ["likuidasi Aave V3", "liquidation bot", "health factor < 1", "flash loan liquidation"]
dependencies: [foundry, anvil, archive-rpc, kyberswap-aggregator]
metadata:
  hermes:
    category: defi
    requires_toolsets: [terminal]
---

# Aave V3 liquidation bot (zero capital)

## When to use

- Ada posisi Aave V3 dengan HF < 1 dan jaminan layak (bukan debu < $1) yang bisa dieksekusi.
- Menyusun keeper likuidasi berbiaya gas saja dengan flash loan dalam satu tx.
- Menguji profitabilitas likuidasi di fork sebelum menembak mainnet.
- Operator bertanya "kenapa tidak ada yang dilikuidasi" saat pasar sepi.

Bukan untuk: audit kode inti Aave (`solidity-audit-toolchain`), swap atau bridge biasa (`crypto-ops`), atau memindai celah kontrak (`onchain-security-toolkit`).

## Langkah kerja

1. Cari posisi: ambil log `Borrow` lewat RPC arsip, batch `getUserAccountData` dengan multicall3, simpan yang HF < 1.
2. Saring debu: `coll_base < 1e9` (≈ $1) → lewati sebelum membakar gas.
3. Pilih aset: `flashLoanSimple` Aave Pool (likuiditas dalam) atau Balancer V2 (gratis, tapi terbatas).
4. Susun tx: `flashLoanSimple → liquidationCall → swap kolateral→debt → repay → sisa = profit`.
5. Simulasi `eth_call` pada `run()` dan cek `minProfit` sebelum kirim.
6. Simpan loop di pm2 dengan satu stop-file; aktifkan penembakan hanya setelah `ps` menunjukkan tepat satu loop.
7. Catat hasil tiap percobaan (hash, gas, profit) untuk kalibrasi.

## Fakta kontrak yang menentukan

- `liquidationCall(coll,debt,user,debtToCover,false)` tanpa auth guard; gerbangnya hanya `HealthFactorNotBelowThreshold()` (`0x930bb771`). Verifikasi target dengan `getUserAccountData` sebelum menembak.
- `flashLoanSimple` callback: `executeOperation(address,uint256,uint256,address,bytes)`. `flashLoan` multi-aset: `executeOperation(address[],uint256[],uint256[],address,bytes)`. Salah pasang signature = jalur brick tanpa error.
- **`MustNotLeaveDust()` (`0xb629b0e4`)**: Aave menolak likuidasi yang menyisakan utang kecil non-nol. Utang bertambah tiap blok, jadi `debtToCover` hasil baca off-chain menjadi "dust" satu blok kemudian — gejala klasik "simulasi lolos, tx nyata revert". Untuk likuidasi penuh minta `debtToCover = debt * 1.005`; Aave memotongnya ke utang riil.
- Sejak Aave V3.7, perhitungan di `_calculateAvailableCollateralToLiquidate` memakai floor/ceil deterministik (`percentMulFloor`, `percentDivFloor`) sehingga liquidator tidak bisa memilih `debtToCover` untuk menang dari pembulatan. Jangan andalkan trik pembulatan versi lama.
- **V3.3 mengubah close factor**: 50% berlaku untuk **seluruh posisi**, bukan per reserve. Posisi dengan utang di 3 reserve (GHO/USDC/DAI masing-masing $3k, kolateral $9k ETH) boleh melikuidasi satu reserve penuh $3k dalam sekali tx. Jangan lagi menghitung plafon 50% per reserve.
- **V3.3 menambah 100% close factor** bila total principal/utang user di reserve itu di bawah `MIN_BASE_MAX_CLOSE_FACTOR_THRESHOLD` — jadi posisi kecil bisa dihabiskan, dan sisa debu jauh berkurang. Cek nilai ambang on-chain; jangan asumsikan angka.
- **Bad debt V3.3**: setelah likuidasi, bila kolateral nol dan utang masih ada, sisa utang di-**burn** dan dicatat sebagai `deficit` reserve. Pool punya `getReserveDeficit(reserve)`; `eliminateReserveDeficit` hanya untuk `Umbrella` (permissioned). Dampak bot: likuidasi yang "menyisakan" utang tidak lagi menumpuk sebagai utang berbunga — dan target yang seluruhnya debu sehabis likuidasi tidak meninggalkan sisa untuk diperebutkan.
- Fee flash loan Aave V3 default **0.05%** (`FLASHLOAN_PREMIUM_TOTAL`, bisa diubah governance). `flashLoanSimple` **tidak pernah** dibebaskan; pengecualian hanya untuk `flashLoan()` multi-aset oleh `flashBorrowers` yang di-whitelist ACLManager. Hitung fee ini di `minProfit`, jangan anggap nol.
- Balancer V2 `flashLoan` gratis tetapi Base Vault tipis untuk sebagian token (mis. ~23 WETH) → `BAL#528` saat over-borrow.

## Swap leg

- Pakai agregator, bukan Uniswap V3 single-hop: fee tier tipis → price impact dan `min_out` rendah. KyberSwap `https://aggregator-api.kyberswap.com/<chain>/api/v1/routes` lalu `/route/build` tanpa key; panggil `data` pada `routerAddress` yang dikembalikan.
- Pada fork anvil ber-time-warp, calldata agregator membawa deadline dari jam dinding → sudah kedaluwarsa. Timpa `routeSummary.deadline` dan parameter `deadline` jauh ke depan.

## Monitor loop

- Enumerasi borrower dari log `Borrow` via RPC arsip; batch `getUserAccountData` dengan multicall3; cache akun yang sudah lunas.
- Mayoritas HF < 1 adalah debu. Populasi yang 100% debu berarti **jangan tembak sama sekali**; simpan watch list posisi HF 1.00–1.07.
- Saat populasi HF < 1 semuanya debu, tetap buktikan pipanya hidup: jalankan skrip TANPA tanda kirim ke alamat HF < 1 dengan jaminan terbesar, kutip alasan penolakannya (mis. `HF >= 1 : tidak bisa dilikuidasi`). Dry-run ini memisahkan "siap menunggu sasaran" dari "rusak" tanpa membakar gas.
- Satu monitor per eksekutor. Dua loop pada kontrak yang sama berebut dan bisa dobel gas untuk likuidasi yang sama.

## Deploy: verifikasi sebelum percaya

- Deploy sukses di chain bukan eksekutor yang bekerja. Setelah deploy: (a) `eth_getCode` tidak kosong dan `owner()` = wallet Anda, (b) uji varian yang diaktifkan (mis. `src=1` flash loan) di fork — varian dengan signature callback salah tetap compile, deploy, lalu brick.
- Kalibrasi profit dari fee protokol, bukan bonus headline: `liquidationProtocolFee` (10% pada leg bonus) mengubah bonus nominal 6% menjadi ~5.4% terealisasi. Angka fork-run satu-satunya yang layak dikutip; prediksi dari delta health factor terlalu tinggi.
- Buktikan gerbang dua arah: `liquidationCall` dari alamat acak harus revert `HealthFactorNotBelowThreshold`; `run()` dari alamat acak harus revert `NotOwner()`.

## Contoh

```bash
# cek posisi
cast call $POOL "getUserAccountData(address)(uint256,uint256,uint256,uint256,uint256,uint256,uint40,uint40)" $USER --rpc-url $RPC
# simulasi tanpa kirim
cast call $EXECUTOR "run(address,address,address,uint256)" $COLL $DEBT $USER $DEBT --rpc-url $RPC
# fork test
forge test --match-test testLiquidate --fork-url $FORK_RPC -vvv
```

## Edge case

- HF < 1 tetapi kolateral < $1 → lewati; tidak ada profit setelah gas.
- HF melewati 1 di blok yang sama → `eth_call` di blok terbaru bisa beda dari saat tx masuk; sisipkan margin.
- Kolateral tidak likuid / tidak ada pasar swap → profit terkunci; hitung slippage agregator sebelum menembak.
- Fork time-warp → deadline agregator kedaluwarsa (lihat Swap leg).
- RPC publik membatasi `eth_getLogs` → pecah rentang blok.

## Guardrail

- Hanya dana dan tx milik operator; jangan pernah menaruh private key di log, chat, atau repo.
- Selalu `eth_call` dulu; jangan aktifkan pengiriman sebelum `minProfit` lulus.
- Jangan berjanji "pasti untung": sebut gas, fee protokol, slippage, dan kemungkinan revert.
- Jangan mengubah kode protokol atau memakai ulang tx orang lain.

## Kriteria selesai

- [ ] Fork-run mengembalikan profit bersih > 0 dan dicatat angkanya (gas + fee + slippage).
- [ ] `liquidationCall` dari alamat acak revert `HealthFactorNotBelowThreshold`; `run()` dari alamat acak revert `NotOwner()`.
- [ ] Satu loop terverifikasi di `ps`; stop-file terbukti menghentikan proses.
- [ ] Dry-run pada target HF < 1 mengutip alasan penolakan atau menyebut jumlah target layak.

## Sumber

- `https://raw.githubusercontent.com/aave-dao/aave-v3-origin/main/docs/3.3/Aave-v3.3-features.md` — close factor per posisi, 100% close factor di bawah ambang, bad debt/deficit, `getReserveDeficit`, `eliminateReserveDeficit`.
- `https://aave.com/docs/aave-v3/guides/flash-loans.md` — fee 0.05% default, `flashLoanSimple` tak pernah dibebaskan, `flashBorrowers` whitelist.
- `https://aave.com/blog/aave-v4-liquidations` — arah V4 liquidation engine (konteks horizon; jangan dicampur dengan V3).
