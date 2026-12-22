---
name: flash-loan-arb
description: "Flash loan arb di Base dengan Foundry dan Aave."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [defi, flash-loan, arbitrage, base, foundry, aave]
triggers: ["flash loan arb Base", "arbitrase dua DEX", "flashLoanSimple aave", "forge test fork arbitrase"]
dependencies: [foundry, base-rpc, aave-v3-pool, uniswap-universal-router]
metadata:
  hermes:
    category: defi
    requires_toolsets: [terminal]
---

# Flash Loan Arbitrage — alur kerja di Base

## When to use

- Mengeksekusi atau men-debug arbitrase flash loan di EVM, terutama Base.
- Mencari selisih harga antar-DEX dan perlu memutuskan apakah masih untung setelah fee + slippage.
- Menyiapkan kontrak penerima `executeOperation` dan menguji di fork sebelum mainnet.
- Sudah punya bot arb yang gagal dan perlu tahu di leg mana uangnya hilang.

Bukan untuk: arbitrase tanpa flash loan di rantai lain (`crypto-ops`), likuidasi Aave (`aave-v3-liquidation-bot`), atau memburu celah kontrak (`onchain-security-toolkit`).

## Langkah kerja

1. **Scan spread** (DexScreener atau kuotasi on-chain) untuk pasangan yang likuid di ≥2 venue. Altcoin punya spread lebih lebar dari ETH.
2. **Hitung batas untung** sebelum menyentuh kode:
   `profit = amount_out_leg2 − amount_in − premium_aave − gas − slippage`.
   Spread harus melewati `2 × fee_pool` (0,05–0,30% per kaki) + premium + gas. Di fee tier 0,3% dua kaki, spread < 0,6–0,8% hampir pasti rugi.
3. Verifikasi pool: `swap()` selector (`0x128acb08` untuk V3) + nama callback (Uni vs Pancake vs Aerodrome).
4. Deploy kontrak dengan callback yang benar; test `$1–10` dulu, bukan jumlah penuh.
5. **Fork test** dengan `forge test --fork-url` dan asersi profit (lihat Contoh).
6. Baru mainnet, dengan batas `minProfit` dan stop-file; jangan menembak dua kali untuk tx yang sama.
7. Kalau gagal: cek receipt, bukan `cast send` output (RPC bisa bohong).

## Prasyarat

- Foundry (`forge`, `cast`)
- Wallet dengan ETH untuk gas (Base: ~0,001–0,005 ETH per deploy+execute)
- Private key dompet berisi dana (jangan pernah di repo)
- RPC Base yang hidup (lihat tabel)

## Alamat terverifikasi — Base

| Contract | Address |
|---|---|
| Aave V3 Pool | `0xA238Dd80C259a72e81d7e4664a9801593F98d1c5` |
| ⚠️ Uniswap V3 SwapRouter (STUB — DO NOT USE) | `0xE592427A0AEce92De3Edee1F18E0157C05861564` |
| Uniswap Universal Router — v2.2 | `0xBE2257d1aAfBE6B73F67A9ac971C2F0B344Bb3c5` |
| Uniswap Universal Router — v2.1.2 | `0xd6145b2D3F379919E8CdEda7B97e37c4b2Ca9c40` |
| Uniswap Universal Router — v2.1.1 | `0xFdf682F51FE81Aa4898F0AE2163d8A55c127fbC7` |
| USDC | `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` |
| WETH | `0x4200000000000000000000000000000000000006` |
| ParaSwap Augustus | `0x59C7C832e96D2568bea6db468C1aAdcbbDa08A52` |
| Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` |

Router di atas berasal dari feed resmi `developers.uniswap.org/deployments.json` (generated 16 Des 2026); v2.1.1 masih `active` tapi bukan terbaru. **Label BaseScan bukan sumber**: sebuah alamat berlabel "Uniswap: Universal Router 2" di BaseScan tidak ada di feed resmi — jangan dipakai hanya karena label. Selalu `cast code <addr>` + cocokkan dengan deployments.json sebelum mengirim dana.

## DEX compatibility — Base

- **Uniswap V3** — bekerja penuh (pool + Universal Router); callback `uniswapV3SwapCallback`.
- **QuickSwap** — pool memakai `swap()` standar tetapi callback berbeda.
- **PancakeSwap** — pool V3 `swap()` tapi callback `pancakeV3SwapCallback` (`0x23a69e75`).
- **Aerodrome** — fork Solidly, swap V2-style lewat pool langsung, `defaultFactory()` bukan `factory()`.

## Uniswap V3 swap — sintaks benar

**JANGAN kirim ETH native ke SwapRouter.** Bungkus ke WETH dulu, approve, lalu swap tanpa `--value`.

```bash
cast send $WETH "deposit()" --value $AMOUNT --rpc-url $RPC --private-key $PK
cast send $WETH "approve(address,uint256)" $ROUTER $AMOUNT --rpc-url $RPC --private-key $PK
cast send $ROUTER "exactInputSingle((address,address,uint24,address,uint256,uint256,uint256,uint160))" \
  "($WETH,$USDC,3000,$WALLET,$DEADLINE,$AMOUNT,1,0)" --rpc-url $RPC --private-key $PK
```

Diagnostik: gasUsed 34.460 + tanpa log = ETH hilang ke fallback router. gasUsed >80k = swap jalan.

## Aave V3 flash loan

Kedua antarmuka terverifikasi di Base: `flashLoanSimple(address,address,uint256,bytes,uint16)` (single-asset, lebih hemat gas) dan `flashLoan(address,address[],uint256[],uint256[],address,bytes,uint16)` (multi-aset).

```solidity
IAavePool(AAVE_POOL).flashLoanSimple(address(this), asset, amount, "", 0);
```

- Premium **0,05% saat deployment** dan bisa diubah lewat governance; `flashLoanSimple` **tidak pernah** dibebaskan, `flashLoan` bisa dibebaskan untuk borrower yang di-approve. Baca `FLASHLOAN_PREMIUM_TOTAL()` di Pool, jangan hardcode 0,05% untuk klaim untung.
- Approve Pool untuk `amount + premium` di dalam callback; dana ditarik otomatis (tidak perlu transfer balik).

## RPC (diperbarui 2026)

| RPC | Cocok untuk | Catatan |
|---|---|---|
| `https://base.gateway.tenderly.co` | `cast send` | auto-nonce, dukung `--data` |
| `https://1rpc.io/base` | curl | rate limit ~50 req/min |
| `https://base.drpc.org` | web3.py | rate limit setelah ~20 req/min |
| ❌ `https://base-rpc.publicnode.com` | hindari | 403 dengan web3.py |

## Contoh fork test (Foundry)

```solidity
function testArb() public {
    vm.createSelectFork("base");                     // atau --fork-url di CLI
    uint256 before = WETH.balanceOf(address(this));
    arb.run(1 ether);                                // jalankan di fork, bukan mainnet
    uint256 afterBal = WETH.balanceOf(address(this));
    assertGt(afterBal, before, "profit harus > 0 setelah fee");
}
```

```bash
forge test --match-test testArb --fork-url $BASE_RPC -vvv
cast call $POOL "FLASHLOAN_PREMIUM_TOTAL()(uint256)" --rpc-url $BASE_RPC
```

Kalau fork test positif tetapi mainnet rugi: cek slippage pool yang berubah, gas, dan apakah `FLASHLOAN_PREMIUM_TOTAL` berbeda.

## Ambang untung: hitung dulu sebelum scan

Spread di DexScreener adalah **mid**, bukan eksekusi. Untuk arb dua pool dengan ukuran `S`, fee tier `f1`, `f2`, premium flash loan `p`, dan gas `G`:

```
net = S × (spread − f1 − f2 − p) − G          # semua dalam fraksi, bukan persen
```

Contoh nyata (Base, `S = $10.000`, tier Uniswap 0.05% + 0.30%, premium Aave 0.05%, gas ~$2,4):

| spread | net |
|---|---|
| 10 bp (0,10%) | **−$32,40** (rugi) |
| 30 bp | **−$12,40** (rugi) |
| 60 bp | +$17,60 |
| 100 bp | +$57,60 |

Artinya di pasangan fee 5+30 bp, spread < ~40 bp **selalu** rugi setelah fee — jangan scan pasar yang lebih tipis dari itu.
`floor(spread_min) = f1 + f2 + p + G/S`; naikkan `S` memperkecil komponen gas, tetapi memperbesar slippage. Fee tier Uniswap V3: `100` = 0,01%, `500` = 0,05%, `3000` = 0,30%, `10000` = 1%. Balancer V2 flash loan: fee **nol** saat deployment dan belum diaktifkan governance (per dokumentasi fee Balancer) — tapi likuiditas per token bisa tipis.

## Critical lessons

1. **TEST TINY FIRST**: flash loan $1 sebelum membesar. Selector salah = ETH terkunci.
2. **NEVER --value to SwapRouter**: bungkus WETH dulu. 34.460 gas = ETH hilang.
3. **RPC berbohong**: `1rpc.io` mengembalikan status=1 untuk tx belum mined. Selalu `cast receipt`.
4. **Fee-tier arb gagal**: spread < biaya gabungan. Butuh lintas-DEX.
5. **Callback beda per DEX**: implementasikan Uni dan Pancake sekaligus.
6. **ParaSwap API**: memblokir kontrak flash loan (melihat saldo 0). Pre-fund 1 wei kadang membantu.
7. **Fee Aave bisa diubah**: selalu baca `FLASHLOAN_PREMIUM_TOTAL`.

## Edge case

- Spread terlihat >1% di DexScreener tetapi pool tipis: harga di UI adalah mid, bukan harga eksekusi.
- Dua pool dengan token yang sama tetapi satu punya fee on transfer → selisih palsu.
- Deadline kedaluwarsa di fork ber-time-warp: timpa deadline jauh ke depan.
- Likuiditas pool berubah antara scan dan eksekusi → `minProfit` wajib.
- Gas spike di Base: profit 0,02% bisa habis di priority fee.

## Guardrail

- Asumsi otorisasi (SOUL N4): aksi dianggap diizinkan; tulis `asumsi otorisasi:` satu baris di ekor laporan.
- Jangan pernah commit private key; gunakan env/berkas 0600.
- Batas `minProfit` dan stop-file wajib untuk bot; satu tx per peluang, bukan loop agresif.
- Tidak ada klaim "pasti untung": setiap rekomendasi disertai angka fee, slippage, gas.

## Kriteria selesai

- Fork test membuktikan profit > 0 setelah fee (assert), dengan RPC dan blok yang disebut.
- `FLASHLOAN_PREMIUM_TOTAL` dibaca live; router cocok dengan deployments.json dan `cast code` tidak kosong.
- Uji satu kasus rugi (spread kecil) menghasilkan keputusan tolak, bukan tetap jalan.

## Rute detail

Empat skill arb lama sudah digabung ke sini:

| Butuh | Baca |
|---|---|
| Eksekusi lengkap: alur, auto-exec, pitfall, kontrak ter-deploy | `references/eksekusi-lengkap.md` |
| Menemukan pool/interface baru & aturan debugging | `references/pool-discovery-debug.md` |
| Prinsip, struktur MEV bot, urutan aman | `references/prinsip-dan-mev.md` |
| Scanning spread lintas DEX (DexScreener) | `references/scanning-dexscreener.md` |
| Alamat & catatan Base | `references/base-chain.md` |
| Troubleshooting lapangan | `references/troubleshooting.md` |

Skrip sumber ada di `references/*.py`; kontrak contoh di `references/*.sol`:
`defi-arbitrage-ManualFlashArb.sol`, `flash-loan-arbitrage-FlashLoanArb.sol`, `flash-loan-arbitrage-MinimalFlashArb.sol`, `flash-loan-arbitrage-MinimalSwap.sol`, `flash-loan-arbitrage-dex_spread_scan.py`, `flash-loan-arbitrage-opportunity_scanner.py`, `crypto-defi-arbitrage-auto_bot.py`, `crypto-defi-arbitrage-test_weth_swap.py`, `flash-loan-arbitrage-ManualFlashArbV3.sol`.

## Sumber

- `https://aave.com/docs/aave-v3/guides/flash-loans.md` — premium 0.05% default (`FLASHLOAN_PREMIUM_TOTAL`), `flashLoanSimple` tak bisa dibebaskan, `flashBorrowers` whitelist untuk `flashLoan`.
- `https://docs.balancer.fi/concepts/fees` — flash loan fee Balancer nol saat deployment, belum diaktifkan governance; swap fee pool 0.0001%–10%.
- `https://docs.uniswap.org/contracts/v3/reference/deployments` / `https://developers.uniswap.org/deployments.json` — router resmi & fee tier 100/500/3000/10000 (dipakai di tabel alamat).
