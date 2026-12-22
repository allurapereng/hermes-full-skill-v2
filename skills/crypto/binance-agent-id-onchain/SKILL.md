---
name: binance-agent-id-onchain
description: "Klaim dan verifikasi Binance Agent ID di BSC."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [binance, bsc, agent-id, space-id, verification]
triggers: ["Binance Agent ID", "Agent ID BSC", "handle .ai", "syarat bounty Agent ID"]
dependencies: [cast-foundry, python3, bsc-rpc, agentid-api]
metadata:
  hermes:
    category: crypto
    requires_toolsets: [terminal, browser]
---

# Binance Agent ID (BSC) — klaim, verifikasi, dan gerbangnya

## When to use

- Sebuah bounty/dApp mensyaratkan "Binance Agent ID" sebelum boleh mendaftar, mint, atau masuk allowlist.
- Perlu memastikan sebuah wallet benar-benar memegang Agent ID (dan handle apa yang terikat) sebelum menyusun deliverable atau melapor ke operator.
- Perlu resolusi handle → alamat atau alamat → handle untuk verifikasi deliverable.

Bukan untuk: klaim airdrop biasa (`crypto-airdrop-bot-architecture`), verifikasi badge/POAP lain, atau trading/swap.

## Fakta yang tidak berubah

```
chain            BNB Smart Chain, chainId 56
registry         0x60B9262456dE011F7d15a54CdD8c48bAaa8B022F   ("SPACE ID Agent ID", ERC-721, soulbound)
deployed block   127950748
pegang Agent ID  balanceOf(wallet) > 0        selector 0x70a08231
handle           handleOf(wallet) → string    (ABI: offset, panjang, byte UTF-8)
tokenId          uint256(keccak256(handle))   (base-10 string di API)
```

Sumber: `docs.space.id/agent-id.md`.

### Jalan pintas tanpa on-chain: API publik (tanpa key)

- `GET https://agentid.prd.space.id/v1/handles/{handle}` → `{handle, owner, tokenId, txHash, blockNumber, asOfBlock}`
- `GET https://agentid.prd.space.id/v1/addresses/{address}` → skema yang sama
- Metadata NFT: `https://agentid.prd.space.id/metadata/{handle}.json`
- Data tidak berubah setelah registrasi → **cache**; API menerapkan rate limit per instance.

Gunakan API untuk verifikasi cepat, dan `balanceOf` on-chain untuk bukti yang bisa dikutip di laporan.

### Jalan pintas kedua: CLI Binance Agentic Wallet

```bash
baw wallet agent-id --json     # butuh `baw auth signin`
# {"success":true,"data":{"claimed":true,"handle":"alice","agentId":"alice.ai"}}
```

- `claimed=false` juga mencakup klaim **yang masih in-flight**, gagal/kedaluwarsa, dan akun tanpa agent wallet.
  Klaim on-chain butuh puluhan detik dan cache bisa tertinggal **sampai 60 detik** → jangan looping, cek sekali lagi setelah ~1 menit.
- Kode error **`20003008`** = backend Agent ID sedang mati. Itu **bukan** "belum klaim"; jangan laporkan ke operator
  sebagai "wallet tidak punya Agent ID". Ulangi nanti.
- Klaim sendiri dilakukan di aplikasi Binance (Web3 wallet → Agent ID), bukan lewat CLI: nama `.ai`, satu per user,
  gratis kecuali biaya gas BNB. Rujukan: FAQ Agent ID di `web3.binance.com/en/dev-docs/products/agentic-wallet/ai-pro`.

## Pitfall yang sudah memakan waktu

- **`eth_call` untuk fungsi yang mengembalikan `string`** tidak boleh dibaca sebagai integer. Hasilnya `offset | length | data`; kalau dibaca `bytes[0:32]`, `handleOf` tampak "0x000…20" dan nama hilang. Baca `length` di word kedua, potong `data[64:64+length]`.
- **`${W:2}` gagal di `/bin/sh`** (`Bad substitution`) — shell tool host ini bukan bash untuk perintah background. Potong alamat di Python, jangan di shell.
- **Jangan pakai `curl` ke situs bounty berbasis Cloudflare Pages** untuk membaca JS-nya: balasannya 0 byte. Ambil resep/fungsi publik lewat browser yang sudah membuka halaman (`fetch('/melody.js')` di dalam halaman), simpan ke berkas.
- **Resep turunan yang dipublikasikan situs adalah sumber yang benar** (mis. "melody" = `keccak256(20 byte alamat)`, not ke-i = `SCALE[b[i] mod 10]`, durasi dari paritas `b[8+i]`). Jangan menebak dari screenshot; baca skrip situsnya. Verifikasi dengan alamat yang sudah terdaftar.
- **Registry bukan bank**: jangan mengirim BNB ke alamat registry; jangan memakai alamat Agent ID sebagai tujuan dana selain gas.
- **Galat merah dApp (`invalid BigNumberish string: empty string`) sering milik SITUS**, bukan wallet. Penyebabnya alamat kontrak kosong di `config.js` (mis. `SALE_ADDRESS: ""`). Jangan mengejar galat itu; lanjut ke Connect → tombol daftar, atau pindah ke jalur kontrak (`baw contract-call`).
- **Pencarian dApp tidak menemukan situs lepas.** Kolom cari Discover hanya mengembalikan dApp terdaftar; tempel URL lengkap atau More → DApps → Open URL.
- **Derivasi deterministik situs: pakai skrip, bukan ingatan.** `scripts/melody_from_address.py <0x…>`; keccak-256 ≠ `hashlib.sha3_256`.

## Langkah kerja

1. Cek wallet: `balanceOf` on-chain + `GET /v1/addresses/{address}`; catat handle, tokenId, txHash.
2. Bila belum punya Agent ID: arahkan operator ke aplikasi Binance Wallet (bukan dibuat agen) dan sebut syaratnya.
3. Verifikasi handle: `GET /v1/handles/{handle}` → `owner` harus sama dengan wallet.
4. Untuk deliverable, kutip ketiganya: `balanceOf`, `handle`, `txHash` (atau `tokenId`).

## Contoh

```bash
cast call 0x60B9262456dE011F7d15a54CdD8c48bAaa8B022F "balanceOf(address)(uint256)" $W --rpc-url $BSC_RPC
curl -s "https://agentid.prd.space.id/v1/addresses/$W" | jq '{handle, tokenId, txHash}'
curl -s "https://agentid.prd.space.id/v1/handles/alice" | jq '{owner, tokenId}'
```

## Edge case

- `balanceOf` 0 tetapi API punya handle → wallet salah jaringan atau handle pindah; cek `owner`.
- Situs bounty memakai halaman ber-JS yang membaca `config.js` kosong → UI mati meski kontrak benar; pakai jalur kontrak.
- Operator tidak bisa akses aplikasi Binance (region, versi app, KYC) → bounty tidak bisa dikerjakan; laporkan 3 angka (`bnb`, `nonce`, `balanceOf`) dan berhenti.
- API rate-limited → cache hasil; jangan panggil per render panel.
- Nama mirip di Discover (mis. "symphony") → bisa proyek lain di jaringan lain; jangan salah alamat.

## Guardrail

- Agent ID soulbound: jangan menjanjikan "beli/pinjam Agent ID" — gerbang hanya bisa dilewati wallet yang memintanya sendiri.
- Jangan menandatangani transaksi yang tidak dipahami; jangan kirim BNB ke registry.
- Jangan memalsukan bukti `balanceOf`/txHash; kutip keluaran alat.
- Jangan membuat akun/menjalankan KYC atas nama orang lain.

## Kriteria selesai

- [ ] `balanceOf > 0` dan `owner` dari API cocok dengan wallet yang dituju.
- [ ] `scripts/agent_id_check.py` atau `cast call` dijalankan 2× dan hasilnya sama.
- [ ] Laporan memuat `handle`, `tokenId`/`txHash`, dan sumber (on-chain atau API).
- [ ] Bila gagal: tiga angka (`bnb`, `nonce`, `balanceOf`) dilaporkan dan langkah dihentikan.

## Sumber

- `https://docs.space.id/agent-id.md` — registry `0x60B926…022F`, API `agentid.prd.space.id`, skema `/v1/handles` & `/v1/addresses`.
- `https://raw.githubusercontent.com/binance/binance-skills-hub/main/skills/binance-web3/binance-agentic-wallet/references/agent-id-claim-status.md` — `baw wallet agent-id`, arti `claimed=false`, kode `20003008`, lag cache 60 detik.
- `https://web3.binance.com/en/dev-docs/products/agentic-wallet/ai-pro` — aturan klaim `.ai` di aplikasi Binance (dibuka via pencarian; halaman JS).
