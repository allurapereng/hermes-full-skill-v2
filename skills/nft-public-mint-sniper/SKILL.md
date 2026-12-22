---
name: nft-public-mint-sniper
description: 'Snipe NFT public mint di OpenSea SeaDrop. No OpenSea.'
version: 3.1.0
author: Hermes Agent
license: private
tags: [nft, seadrop, opensea, mint, evm, ethers, sniper]
triggers:
  - "snipe public mint NFT / SeaDrop"
  - "mintPublic calldata tanpa API key"
  - "pre-sign dan blast mint ke banyak RPC"
dependencies: [nodejs, ethers, npm]
metadata:
  hermes:
    category: crypto
    tags: [nft, seadrop, opensea, mint, evm, ethers, sniper]
    requires_toolsets: [terminal]
    related_skills: [contract-target-discovery, vesting-drip-hunter, flash-loan-arb]
---
# NFT Public Mint Sniper

## When to Use

- Snipe NFT **public** mint di OpenSea SeaDrop (Ethereum, Base, Robinhood Chain).
- Butuh membangun calldata `mintPublic()` dari kontrak on-chain tanpa login OpenSea/API key.
- Mau pre-sign banyak wallet lalu blast paralel ke beberapa RPC saat stage dibuka.

Bukan untuk: allowlist/`mintSigned` (butuh signature OpenSea per wallet, tidak didukung), mint ERC-1155
SeaDrop v2 (owner yang mint), atau arbitrase/flash loan (`flash-loan-arb`).

CLI tool buat sniping **public** NFT mint di OpenSea SeaDrop (Ethereum, Base, Robinhood Chain). Calldata dibangun dari on-chain SeaDrop contract - **tanpa login OpenSea, tanpa API key, tanpa rate limit**.

**Lokasi**: `/root/nft-public-mint/`
**Repo**: `https://github.com/morsyxbt/nft-public-mint`
**Tech stack**: TypeScript -> Node.js, ethers.js v6, readline wizard

---

## Cara Pakai

```bash
cd /root/nft-public-mint
npm start
```

Wizard 10 langkah interaktif:
1. **Private keys** - paste satu per baris, hidden, konfirmasi via address
2. **Chain** - Ethereum / Base / Robinhood
3. **Quantity** - NFT per wallet
4. **NFT link** - OpenSea URL, slug, atau address 0x
5. **RPC** - full URL atau Alchemy key (otomatis di-expand)
6. **Gas** - max fee (ceiling) + priority fee (tip), base fee live ditampilkan
7. **Timing** - wait for stage / fire now / custom time (IST)
8. **Balance check** - tiap wallet dicek affordability
9. **Confirm** - summary + `Fire?`
10. **Blast** - pre-signed TXs dikirim paralel ke semua RPC

---

## Arsitektur (14 file source)

| File | Fungsi |
|---|---|
| `src/index.ts` | Entry point, `--help` |
| `src/wizard.ts` | 10-step wizard interaktif (520 lines) |
| `src/seadrop-public.ts` | Baca SeaDrop contract on-chain, bangun calldata `mintPublic()` |
| `src/local-mint.ts` | Pre-sign semua TX, blast di T-0, receipt monitoring |
| `src/chains.ts` | Registry chain (Ethereum/Base/Robinhood), explorer links |
| `src/rpc-resolver.ts` | Resolve RPC dari .env/wizard/public, probe chainId, planRpcs |
| `src/rpc-blast.ts` | `prepareBlast()`, `blastToAll()`, `waitForReceipt()` |
| `src/nft-link.ts` | Parse OpenSea URL, slug, atau raw address |
| `src/slug-resolver.ts` | OpenSea API v2: slug -> contract address |
| `src/prompt.ts` | readline prompt (hidden, choice, number, yes/no) |
| `src/timer.ts` | Countdown spinner + spin-wait sub-ms precision |
| `src/connection-warmer.ts` | Pre-warm TCP/TLS ke semua RPC |
| `src/time-format.ts` | Format IST timezone |

---

## SeaDrop Contract (public mint only)

- **Address**: `0x00005EA00Ac477B1030CE78506496e8C2dE24bf5` (singleton, v1 - sama di Ethereum & Base)
- **Method**: `mintPublic(address nftContract, address feeRecipient, address minterIfNotPayer, uint256 quantity)`
- **minterIfNotPayer**: `address(0)` - calldata identik untuk semua wallet
- **Fee recipient**: dari `getAllowedFeeRecipients()`, fallback ke OpenSea default `0x0000a26b00c1F0DF003000390027140000fAa719`
- **Allowlist/FCFS (`mintSigned`)**: TIDAK DIDUKUNG - butuh signature OpenSea per wallet

> **Alamat alternatif (dokumentasi SeaDrop `Deployments.md`, 2026-12-21):** di GUNZ, Somnia, dan MegaETH
> singleton-nya `0x00005ea12886e54be34e2cc57d095c25e492f8ca`, **bukan** alamat di atas. OpenSea masih
> memakai **SeaDrop v1** untuk drop ERC-721 baru; v2 dipakai untuk koleksi ERC-1155 (owner yang mint);
> v3 masih dalam pengembangan. Jadi: sebelum blast, `eth_getCode` alamat SeaDrop **di chain target** -
> kosong berarti chain itu tidak punya deployment yang diasumsikan tool.

### On-chain reads:
```
getPublicDrop(nftContract) -> (mintPrice, startTime, endTime, maxTotalMintableByWallet, feeBps, restrictFeeRecipients)
getAllowedFeeRecipients(nftContract) -> address[]
```
Struct `PublicDrop` (SeaDropStructs.sol): `uint80 mintPrice`, `uint48 startTime`, `uint48 endTime`,
`uint16 maxTotalMintableByWallet`, `uint16 feeBps` (dari 10_000), `bool restrictFeeRecipients`.
`restrictFeeRecipients == true` -> fee recipient wajib dari `getAllowedFeeRecipients()`, kalau tidak
mint akan revert; `false` -> alamat apa pun boleh.

---

## Chain Support

| Chain | Chain ID | Explorer | Alchemy Host |
|---|---|---|---|
| Ethereum | 1 | etherscan.io | eth-mainnet.g.alchemy.com |
| Base | 8453 | basescan.org | base-mainnet.g.alchemy.com |
| Robinhood | 4663 | robinhoodchain.blockscout.com | robinhood-mainnet.g.alchemy.com |

Robinhood Chain = Arbitrum L2 di atas Ethereum, gas token ETH, chain ID **4663** (testnet 46630),
RPC `https://robinhood-mainnet.g.alchemy.com/v2/{KEY}` (dokumentasi `docs.robinhood.com/chain/connecting`).
Tambah chain: append entry ke `src/chains.ts` - gak perlu ubah file lain. Setelah menambah chain,
verifikasi `eth_chainId` cocok dan SeaDrop `getCode` tidak kosong.

---

## RPC Resolution Priority

1. `RPC_URL_<CHAIN>` di `.env` (per-chain, comma-separated)
2. `RPC_URL` + `EXTRA_RPC_URLS` (hanya kalau `CHAIN` di `.env` cocok)
3. Manual input wizard (override semua)
4. Public endpoints dari `chains.ts` (fallback)

`planRpcs()` probe tiap endpoint dengan `eth_chainId`:
- Chain ID cocok -> query-capable (index 0)
- Chain ID null -> send-only (tetap dipakai blast)
- Chain ID beda -> dropped

---

## Gas Safety

| Cek | Detail |
|---|---|
| Max fee < base fee | Ditolak - gak bisa di-enter |
| Priority fee > max fee | Ditolak - invalid EIP-1559 |
| Wallet < `gasLimit x maxFee + mintPrice` | Warning + saran ceiling max |
| Seadrop gas | ~135,000 gas untuk qty 1 |

Formula: `required = gasLimit x maxFeePerGas + mintPrice x quantity`
Node reserve upfront - kalau gak cukup, TX gak akan diterima.

---

## Pre-Sign + Blast Flow

1. `warmConnections()` - pre-establish TCP/TLS ke semua RPC
2. `getTransactionCount("pending")` - nonce terbaru
3. `signTransaction()` - semua wallet sign SEBELUM stage buka
4. `prepareBlast()` - serialized TX + hash (keccak256)
5. `waitForMintTime()` - countdown spinner + spin-wait 100ms
6. `blastToAll()` - `fetch()` paralel ke semua RPC, sub-ms dispatch
7. `waitForReceipt()` - poll `eth_getTransactionReceipt` tiap 500ms, timeout 60s

---

## .env Configuration

```bash
# RPC per-chain (RECOMMENDED)
RPC_URL_ETHEREUM=https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY
RPC_URL_BASE=https://base-mainnet.g.alchemy.com/v2/YOUR_KEY
RPC_URL_ROBINHOOD=https://robinhood-mainnet.g.alchemy.com/v2/YOUR_KEY

# Default chain
CHAIN=base

# Gas defaults (gwei)
MAX_FEE_PER_GAS=2
MAX_PRIORITY_FEE=0.05
GAS_LIMIT=250000

# OpenSea API key (optional - cuma buat slug->address lookup)
OPENSEA_API_KEY=
```

---

## Keamanan

- Private key di-paste saat runtime, di memory doang, **gak pernah ditulis ke disk**
- `.env`, `wallets/`, `*.key` di-gitignore
- TX ditandatangani lokal - gak ada yang dikirim kecuali signed TX ke RPC
- `maskRpc()` menyembunyikan API key di output
- Gunakan hot wallet terpisah

---

## Tips untuk Contested Mint

1. **Private RPC (Alchemy/QuickNode) WAJIB** - public node terlalu lambat
2. **Pre-sign sebelum stage** - pilih "Wait for the stage" di wizard
3. **Gas ceiling 2-3x base fee** - kasih ruang buat spike
4. **Jangan matikan monitor sleep** - timer freeze kalau sleep
5. **Jangan tutup terminal** - proses mati kalau window ditutup
6. **Robinhood Chain**: sequencer `https://sequencer.mainnet.chain.robinhood.com` = send-only (cepat buat blast, gak bisa baca)

---

## Build & Update

```bash
cd /root/nft-public-mint
git pull                    # update repo
npm install                 # install dependencies baru
npm run build               # compile TypeScript -> dist/
npm start                   # jalanin wizard
```

`npm run dev` buat development (ts-node, tanpa compile).

---

## Limitations

- **Hanya PUBLIC mint** - `mintPublic()` di SeaDrop
- Allowlist/FCFS (`mintSigned()`) TIDAK didukung
- Koleksi yang simpan drop config di token contract sendiri (bukan SeaDrop singleton) gak kebaca - tool akan return `null`
- Slug lookup butuh koneksi ke OpenSea API (optional, bisa fallback ke address 0x langsung)

## Verifikasi

```bash
# 1) SeaDrop ada di chain target?
cast code 0x00005EA00Ac477B1030CE78506496e8C2dE24bf5 --rpc-url $RPC_URL
# 2) Drop benar-benar public dan kapan buka?
cast call 0x00005EA00Ac477B1030CE78506496e8C2dE24bf5 "getPublicDrop(address)((uint80,uint48,uint48,uint16,uint16,bool))" <NFT> --rpc-url $RPC_URL
```
- `getCode` kosong -> STOP, chain itu belum/tidak punya SeaDrop di alamat yang diasumsikan.
- `startTime`/`endTime` 0 atau `mintPrice` 0 -> konfigurasi drop belum diset; jangan blast.
- Dry-run 1 wallet qty 1 di testnet/chain murah sebelum blast semua wallet; receipt `status 1` + log `Transfer` ke wallet = bukti.
- Kontrol negatif: tx dengan `feeRecipient` yang tidak diizinkan saat `restrictFeeRecipients=true` harus revert - kalau tidak, alamat SeaDrop salah.

## Sumber diperiksa

- `https://raw.githubusercontent.com/ProjectOpenSea/seadrop/main/docs/Deployments.md` - alamat singleton v1, alamat alternatif GUNZ/Somnia/MegaETH, status v1/v2/v3 (dibuka 2026-12-21).
- `https://raw.githubusercontent.com/ProjectOpenSea/seadrop/main/src/lib/SeaDropStructs.sol` - field `PublicDrop` + semantik `feeBps`/`restrictFeeRecipients` (dibuka 2026-12-21).
- `https://docs.robinhood.com/chain/connecting/` - chain ID 4663, explorer, RPC Alchemy, gas ETH (dibuka 2026-12-21).
- `https://docs.opensea.io/reference/seadrop` - rujukan SeaDrop OpenSea (hasil pencarian 2026-12-21; tidak dibuka).
