---
name: base-chain-swaps
description: "Use when swap tokens on Base via ParaSwap API."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Base Chain Swaps — DeFi Token Operations

## Pemicu

- Swap token di Base (chainId 8453) lewat ParaSwap, dengan web3.py atau cast.
- Menyusun atau men-debug kontrak flash loan + arbitrase di Base.
- Transaksi "success" tapi saldo tidak berubah, atau gas < 50k.

**Bukan untuk:** swap di chain selain Base; bridge lintas chain; bot futures (`futures-binance-okx`).

## When to Use
Swap tokens on Base via ParaSwap API.

Use this skill when swapping tokens on **Base chain (chainId 8453)**.


## Key Addresses (Base Chain)

| Contract | Address |
|----------|---------|
| ParaSwap TokenTransferProxy | `0x93aAAe79a53759cD164340E4C8766E4Db5331cD7` |
| WETH | `0x4200000000000000000000000000000000000006` |
| USDC | `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` |
| AERO | `0x940181a94A35A4569E4529A3CDfB74e38FD98631` |
| Aave V3 Pool | `0xA238Dd80C259a72e81d7e4664a9801593F98d1c5` |

## Rules

1. **Always test with tiny amount first** (0.0001 ETH or $0.01 worth)
2. **Never trust status=success alone** — check gasUsed + logs
3. **Always approve TokenTransferProxy** before swap — ParaSwap needs it
4. **ParaSwap handles all DEX routing** — no need to find individual DEX routers
5. **If gas <50k, swap didn't execute** — fix encoding/approval
6. **web3.py v7 ABI requires `{"name":"...","type":"..."}` format** — see `references/web3-abi-notes.md`
7. **Universal Router requires Permit2 approval** (`0x000000000022D473030F116dDEE9F6B43aC78BA3`), not direct router approval
8. **Cast output parsing: `cast balance` returns DECIMAL string** — do NOT use `int(x, 16)` on cast output; use `int(x)` (decimal). See `references/cast-parsing.md`
9. **Gas price on Base**: minimum ~0.006 gwei but transactions at <1 gwei are often stuck for minutes or hours. Use 2 gwei for reliable confirmation. 300k gas at 2 gwei costs ~0.0006 ETH (~$1.10).
10. **RPC choice matters** — tested RPCs on Base chain:

| RPC | Result | Notes |
|-----|--------|-------|
| `https://1rpc.io/base` | ✅ Reliable | Best for curl + Python. Rate limits at ~50 req/min. |
| `https://base.gateway.tenderly.co` | ✅ Reliable for cast | Works with `cast send`. No `eth_call` support. |
| `https://base.drpc.org` | ✅ Works | Rate-limits after ~20 req/min. |
| `https://mainnet.base.org` | ✅ Works | Official Base RPC. Slower but reliable. |
| `https://base-rpc.publicnode.com` | ⚠️ Timed out | 403 errors with web3.py client library. |
| `https://base.meowrpc.com` | ⚠️ Limited | Doesn't support `eth_call`. Use for `cast send` only. |

**Recommendation**: Use `1rpc.io/base` for curl-based queries, `base.gateway.tenderly.co` for cast send.

11. **ParaSwap API flash loan limitation**: The `/transactions/{chain}` endpoint checks the `userAddress` balance at quote time. For flash loans where the contract receives tokens DURING execution (not before), the API will return 400 "Not enough [token] balance" even though the contract will have the tokens during callback. Workaround: fund the contract with a tiny amount first, or use direct pool interactions instead.

12. **Successful swap gas profile**: A real swap via ParaSwap Augustus router consumes 150k-250k gas and emits 4-7 log events. Any transaction with gas <100k or logs <3 did NOT execute a swap — fix the encoding, approval, or RPC before retrying.

## Uniswap V3 Pools on Base

Factory: `0x33128a8fC17869897dcE68Ed026d694621f6FDfD`  
Owner: `0xaBEA76658b205696d49B5F91b2a03536cB8A3bE1`

| Pool | Fee | Address |
|------|-----|---------|
| WETH/USDC | 0.01% | `0xb4cb800910b228ed3d0834cf79d697127bbb00e5` |
| WETH/USDC | 0.05% | `0xd0b53d9277642d899df5c87a3966a349a798f224` |
| WETH/USDC | 0.30% | `0x6c561b446416e1a00e8e93e221854d6ea4171372` |
| WETH/USDC | 1.00% | `0x0b1c2dcbbfa744ebd3fc17ff1a96a1e1eb4b2d69` |
| WETH/AERO | 0.30% | `0x3d5d143381916280ff91407febeb52f2b60f33cf` |
| WETH/cbETH | 0.30% | `0x7b9636266734270de5be02544c04e27046903ff8` |

## Key Links

- `references/web3-abi-notes.md` — web3.py v7 ABI format workarounds
- `references/uni-router-encoding.md` — Universal Router execute() encoding with 3 reference transactions
- `templates/FlashLoanArbParaSwap.sol` — Aave flash loan + ParaSwap arbitrage contract (compile with forge, deploy with cast)

## Flash Loan Arbitrage via ParaSwap

The `templates/FlashLoanArbParaSwap.sol` contract enables **flash loan arbitrage on Base** without needing to manually encode complex DEX interfaces:

1. Deploy contract (one-time, ~$1-2 gas)
2. Get quotes + tx data from ParaSwap API for both swap directions
3. Call `execute(amount, swap1Target, swap1Data, swap2Target, swap2Data)`
4. Contract: flash loan → swap USDC→WETH (via ParaSwap) → swap WETH→USDC → repay → profit

**Profitability**: At $1k, ~$1-2 profit per execution. At $10k+, slippage eats the spread. Best for small-scale high-frequency (every 10-30 min when spread >0.3%).

## Detail references
- `references/debug-log.md` — berkas pendukung skill ini
- `references/permit2-encoding.md` — berkas pendukung skill ini

## Alur kerja

1. Pastikan RPC: `cast chain-id --rpc-url https://mainnet.base.org` → 8453.
2. Approve `TokenTransferProxy` (`0x93aAAe79a53759cD164340E4C8766E4Db5331cD7`), atau Permit2 untuk Universal Router.
3. Ambil quote `GET https://apiv5.paraswap.io/prices?...&network=8453`, lalu `POST https://apiv5.paraswap.io/transactions/8453`.
4. Uji nominal kecil dulu (0.0001 ETH atau $0.01).
5. Kirim tx, periksa receipt: `status`, `gasUsed`, jumlah `logs`.
6. Baca saldo sebelum/sesudah; ulangi untuk memastikan stabil.

## Perintah nyata

```bash
cast chain-id --rpc-url https://mainnet.base.org
cast balance <wallet> --rpc-url https://mainnet.base.org
cast call 0x4200000000000000000000000000000000000006 "balanceOf(address)(uint256)" <wallet> --rpc-url https://mainnet.base.org
cast receipt <txhash> --rpc-url https://base.gateway.tenderly.co | grep -E "status|gasUsed"
curl -s "https://apiv5.paraswap.io/prices?srcToken=0xEeeeeEeeeEeEeeEeEeEeeEEEeeeeEeeeeeeeEEeE&destToken=0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913&amount=1000000000000000&srcDecimals=18&destDecimals=6&side=SELL&network=8453" \
  | jq -r '.priceRoute.destAmount'
```

## Jebakan

- `1rpc.io/base` bisa kena batas pakai (diamati: error -32001 "usage limit") → fallback `mainnet.base.org`; `base.drpc.org` kadang balas "server: cloudflare".
- `cast balance` mengeluarkan desimal → `int(x)`, jangan `int(x,16)`.
- web3.py v7 butuh ABI format `{"name":...,"type":...}` (lihat `references/web3-abi-notes.md`).
- Swap sukses via Augustus memakai gas 150k–250k dan 4–7 log; gas <100k atau log <3 = tidak swap.
- ParaSwap `/transactions/{chain}` mengecek saldo saat quote → flash loan bisa ditolak 400; isi kontrak sedikit dulu atau pakai pool langsung.
- Permit2 untuk Universal Router, bukan approve router langsung.
- Gas <1 gwei sering nyangkut; pakai ~2 gwei.
- `status=success` saja bukan bukti; cek `gasUsed` + `logs`.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/router-truth-table.md` — Router Truth Table
- `references/workflow.md` — Workflow

## Sumber

- https://developers.paraswap.network/ — API v5: /prices, /transactions/{network}, error 400
- https://docs.base.org/ — parameter jaringan Base (chainId 8453) dan RPC
- https://docs.uniswap.org/contracts/v3/overview — alamat pool/Factory dan semantik fee tier
- https://docs.aave.com/developers/ — flash loan untuk kontrak arbitrase
