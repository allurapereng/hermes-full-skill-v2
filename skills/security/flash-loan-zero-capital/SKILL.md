---
name: flash-loan-zero-capital
description: "Use when hunting zero-capital flash-loan exploit PoCs."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, defi, flash-loan, foundry, exploit, evm]
triggers:
  - "cari celah flash loan tanpa modal lalu buktikan di fork"
  - "hitung biaya flash loan Aave/Uniswap/Balancer dan gerbang profit"
  - "tulis PoC Foundry yang meminjam, mengeksploitasi, dan membayar dalam satu tx"
dependencies: [forge, cast, anvil, python3, jq]
metadata:
  hermes:
    category: security
    tags: [defi, flash-loan, exploit, foundry]
    related_skills: [attack-classes-layer2, hajar-kontrak, trust-boundary-exploits, contract-target-discovery]
---

# Flash-Loan Zero-Capital Lab

Kunci: **atomicity**. Kalau pinjam → exploit → bayar terjadi dalam SATU transaksi, modal tidak dibutuhkan; gagal = hanya kehilangan gas. Yang membuat untung: flash loan + cacat di target.

Biaya aktual (dicek 2026-12): **Aave V3** default 0,05% (`FLASHLOAN_PREMIUM_TOTAL`, bisa diubah governance; `flashLoan` untuk `flashBorrower` yang di-approve bisa bebas fee, `flashLoanSimple` tidak pernah bebas), **Uniswap V3** memakai fee tier pool (0,05% / 0,30% / 1%), **Balancer V2** menetapkan fee flash loan 0 saat deployment dan dapat diubah lewat governance — selalu baca `getFlashLoanFeePercentage()` dari `ProtocolFeesCollector`, jangan menebak.

## When to use

- Target on-chain punya celah yang bisa dieksekusi sekali jalan (oracle spot, reentrancy, akuntansi share, akun belum di-init).
- Kita tidak punya modal, hanya gas.
- Sebelum mengirim tx nyata ke target apa pun (fork dulu, selalu).
- Perlu memisahkan "flash loan sebagai kendaraan" dari "akar cacat" (flash loan muncul di mayoritas PoC DeFiHackLabs, tetapi bukan bug-nya).

Bukan untuk: audit kontrak penuh tanpa jalur flash loan (pakai `hajar-kontrak`); memetakan kelas serangan L2 (pakai `attack-classes-layer2`); menguji trust boundary 7702/4337/oracle (pakai `trust-boundary-exploits`).

## ACTION REQUIRED (kerjakan setelah membaca)

1. `NOW`: konfirmasi target in-scope dan aturan program; jangan menembak kontrak di luar cakupan.
2. `NOW`: cek alat nyata: `command -v forge cast anvil`; bila absen, pasang Foundry dulu.
3. `NEXT`: baca fee on-chain (`FLASHLOAN_PREMIUM_TOTAL`, `getFlashLoanFeePercentage`) sebelum menghitung profit.
4. `NEXT`: siapkan fork URL + blok; dua blok berbeda untuk uji artefak.
5. `ACT`: mulai dari recon murah → hipotesis → PoC lokal.

## Langkah kerja

1. **Recon murah** — tarik bytecode + selektor bernilai, cek `owner()`/`initialized()`/`admin()` kosong, cek guard (`onlyOwner`, `nonReentrant`, `whenNotPaused`, `msg.sender.code.length`). Alat: `../contract-target-discovery/scripts/pilih_selector.py`, `../contract-target-discovery/scripts/fl_scan2.py`, `cast call/storage/code`.
2. **Hipotesis + kelas** — petakan ke tabel kelas di `references/kelas-bug.md` (oracle spot, read-only reentrancy, CEI, fee-on-transfer, first-depositor inflation, init terbuka, validateUserOp, replay permit, ecrecover(0), governance flash loan).
3. **PoC lokal dulu** — template teruji di `references/poc-dasar.md` (3 POC mock: oracle spot, 4626 inflation, wallet init) + `references/poc-harness.md` (harness fork). Jalankan `forge test -vv` sampai **lulus 3×** dengan gas identik.
4. **Kontrol negatif se-kelas** — target yang sama tapi sudah dipatch (virtual offset, TWAP, `initialized`) harus GAGAL. Tanpa ini, PoC belum sah.
5. **Fork blok terbaru** — `forge test --fork-url $RPC`. Ulangi di **dua blok berbeda**; profit yang hanya muncul di blok lama = artefak.
6. **Gerbang profit** — `profit = value_diekstrak − premium_flashloan − fee_swap − gas − bribe`. Wajib **> 3× total biaya**. Kalau tidak, jangan kirim.
7. **Eksekusi** — attacker contract (bukan EOA; banyak target menolak `tx.origin`/`code.length==0`), RPC privat (flashbots/protect) untuk anti front-run, `minOut` dari simulasi (bukan 0), gas limit longgar.

## Perintah kunci

```bash
# Alat minimum
command -v forge cast anvil jq
forge --version

# Recon read-only: kode, owner, initialized
cast code $TARGET --rpc-url $RPC | head -c 200
cast call $TARGET "owner()(address)" --rpc-url $RPC
cast call $TARGET "initialized()(bool)" --rpc-url $RPC

# Fee flash loan yang benar-benar berlaku
cast call $AAVE_POOL "FLASHLOAN_PREMIUM_TOTAL()(uint256)" --rpc-url $RPC   # 100 = 1%, 5 = 0,05%
cast call $BALANCER_VAULT "getProtocolFeesCollector()(address)" --rpc-url $RPC
cast call $BALANCER_COLLECTOR "getFlashLoanFeePercentage()(uint256)" --rpc-url $RPC

# Jalankan PoC di fork, dua blok berbeda, gas harus identik
forge test --match-test testExploit -vvvv --fork-url $RPC --fork-block-number $BLK1
forge test --match-test testExploit -vvvv --fork-url $RPC --fork-block-number $BLK2
forge test --match-test testExploit --gas-report
```

Kerangka receiver Aave V3 (kontrak harus mengembalikan `amount + premium` di akhir `executeOperation`):

```solidity
function executeOperation(address[] calldata assets, uint256[] calldata amounts,
    uint256[] calldata premiums, address initiator, bytes calldata params) external returns (bool) {
    require(msg.sender == AAVE_POOL && initiator == address(this), "bad caller");
    // exploit di sini
    for (uint256 i; i < assets.length; i++) {
        IERC20(assets[i]).approve(AAVE_POOL, amounts[i] + premiums[i]);
    }
    return true;
}
```

## Pitfalls

- **PoC mock bisa lolos karena mock-nya sendiri salah.** Invariant AMM harus dibandingkan ke RESERVE SEBELUM swap, bukan saldo setelah input; kalau tidak, fee membuat `K` selalu revert dan POC palsu. (Terjadi nyata di lab ini.)
- **Jangan kirim dana ke flash lender manual lalu biarkan ia menarik lagi** — dobel, dan revert `allow`/saldo kurang. Cukup `approve`, biarkan lender menarik `amount+fee`.
- **`0x0` di slot admin ≠ bisa diambil alih**: mayoritas proxy sudah ter-init (`InvalidInitialization`). Selalu uji tx, bukan `eth_call`.
- **`eth_call` lolos ≠ dana pindah**; status 1 ≠ state berubah (fallback menelan selector).
- **Oracle TWAP / pool dalam** mematikan kelas manipulasi spot — ukur kedalaman dulu (harga hanya bergerak kalau trade ≥ beberapa % reserv).
- Target dengan `whenNotPaused`, cooldown, atau `balanceOf` yang di-cache membuat donasi tidak berpengaruh.
- **Ambil dana pihak lain = pencurian.** Untuk target ber-program: kirim PoC ke program (Immunefi dkk) — PoC Foundry yang lulus 3× itu 80% laporan. Hanya kelas yang memang membayar pemanggil (likuidasi bonus, keeper tip, arb antar-pool) yang dieksekusi sendiri.
- **Fee flash loan berubah**: jangan hardcode 0,05% atau 0; baca storage kontrak di blok yang di-fork. `flashLoanSimple` Aave tidak pernah bebas fee; hanya `flashLoan` untuk alamat yang di-approve ACLManager.

## Verifikasi

- `forge test -vv` lulus **3×** dengan gas identik + kontrol negatif gagal se-kelas.
- Dua blok fork berbeda memberi hasil sama.
- Bukti profit = saldo token penyerang naik TERUKUR setelah semua pembayaran (bukan estimasi).
- **Klaim "BAYAR/UNTUNG" wajib dua bukti sekaligus**: (1) log `Transfer` di receipt tx dengan penerima = dompet kita, (2) delta saldo diukur MIN dua bacaan berjeda (>=3 dtk). RPC gagal harus mengembalikan `None`, JANGAN 0 — bug ini pernah membuat 5 tx kosong dilaporkan "BAYAR" (pool Uniswap collect dengan 0 token, delta dibaca = saldo penuh karena baseline 0).
- Lab rujukan: `/root/ladang-dana/lab-zero` (4 tes lulus: POC1 oracle 1→99,73×, POC2 korban 0 share, POC3 wallet sapu 100 ETH, + kontrol vault aman).

## Guardrail

- Jangan pernah menjalankan exploit ke mainnet sebelum PoC lulus 3× di fork dan kontrol negatif gagal.
- Jangan menyerahkan laporan tanpa angka profit bersih (wei/USD), blok fork, dan hash tx simulasi.
- Jangan menyebut temuan kalau `profit <= 3× biaya`; tulis sebagai kandidat gugur, bukan temuan.
- Jangan memakai dana pinjaman nyata untuk "mencoba-coba"; flash loan hanya di dalam transaksi yang sudah disimulasikan.

## Kriteria selesai

- Ada PoC Foundry yang lulus 3× pada dua blok fork berbeda dengan gas identik.
- Ada kontrol negatif se-kelas yang gagal.
- Profit bersih dihitung dengan fee aktual on-chain dan melebihi 3× total biaya.
- Ada bukti delta saldo attacker, bukan hanya status transaksi.
- Laporan memuat precondition, root cause, dampak terkuantifikasi, dan patch.

## Sumber

- Aave V3 Flash Loans (fee 0,05% saat deployment, `FLASHLOAN_PREMIUM_TOTAL`) — https://aave.com/docs/aave-v3/guides/flash-loans
- Uniswap V3 flash swap guide (`flash()` dan pembayaran kembali) — https://developers.uniswap.org/docs/protocols/v3/guides/flash-swaps/getting-started
- Balancer V2 Fees (flash loan fee 0 saat deployment, dapat diubah governance) — https://balancer.gitbook.io/balancer-v2/concepts/fees.md
- DeFiHackLabs, korpus PoC exploit untuk replay lokal — https://github.com/SunWeb3Sec/DeFiHackLabs

## Rujukan

- `references/kelas-bug.md` — tabel kelas + cara membedakan akar cacat dari kendaraan flash loan.
- `references/poc-dasar.md` — tiga PoC mock yang sudah teruji.
- `references/poc-harness.md` — harness fork dan kontrol negatif.
- `references/eksekusi-dan-gerbang.md` — gerbang profit, bribe, RPC privat, dan urutan eksekusi.
