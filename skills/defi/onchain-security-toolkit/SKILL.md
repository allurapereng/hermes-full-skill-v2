---
name: onchain-security-toolkit
description: "Probe kontrak live lewat RPC untuk audit on-chain."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [defi, security, rpc, bytecode, proxy, evm]
triggers: ["audit kontrak terdeploy", "cek proxy slot eip1967", "disassembly bytecode", "state override eth_call", "verifikasi sumber sourcify"]
dependencies: [python3, web3, node, ethers, cast]
metadata:
  hermes:
    category: defi
    requires_toolsets: [terminal]
---

# On-Chain Security Toolkit (web3.py + ethers.js + cast)

## When to use

- Mengaudit kontrak yang sudah ter-deploy di chain (bukan repo sumber).
- Memverifikasi source code cocok dengan bytecode / mencari implementasi di balik proxy.
- Mendeteksi pola exploit di bytecode dan menguji hipotesis dengan state override.
- Monitoring keamanan real-time dan analisis lintas chain.
- Deteksi flash loan / MEV / sandwich, atau melacak asal saldo.

Bukan untuk: audit kode Sumber Solidity (`solidity-audit-toolchain`), membuktikan exploit Solana (`solana-exploit-hunt`), atau menilai token SPL (`solana-token-safety-check`).

## Peta alat (pilih yang paling kecil yang cukup)

| Kebutuhan | Alat | Catatan |
|---|---|---|
| Baca storage / panggil fungsi / kirim tx | `cast` (Foundry) | paling cepat untuk satu pertanyaan; `cast code`, `cast storage`, `cast call` |
| Simulasi dengan state diubah | `eth_call` + `state_override` (web3.py/ethers) | butuh RPC yang mendukung override |
| Disassembly & pola opcode | skrip Python di bawah / Heimdall | wajib lewati byte data PUSH |
| Bukti simbolik (property) | **Halmos** (`pip install halmos`) | eksekusi simbolik EVM di atas Foundry; cocok untuk "bisa tidak kondisi X tercapai" |
| Fuzzing stateful | Medusa / Echidna | untuk repo dengan kontrak sumber, bukan bytecode |
| Verifikasi sumber | Sourcify / explorer API | `references/audit-drift-fork-terverifikasi-sourcify-v2-c.md` |
| Peta kontrak & alamat | referensi BNB/opBNB, Sourcify | lihat bagian Files |

Halmos (a16z, Python, lisensi AGPL-3.0) menjalankan fungsi test Foundry secara simbolik: `halmos --contract X --function testY`. Pakai ketika Pertanyaan bertipe "apakah ada input yang membuat saldo > totalSupply", bukan "apakah fungsi ini revert".

## Langkah kerja

1. Kumpulkan alamat + chain; `cast code <addr>` dulu — alamat tanpa kode berarti dokumen usang, bukan celah.
2. Deteksi proxy (urutan di bawah) dan ambil implementasi; baca storage EIP-1967.
3. Cocokkan sumber (Sourcify/explorer) dengan bytecode; kalau drift, catat.
4. Disassembly hanya lewat loop yang melewati byte data PUSH; hitung selector yang dipanggil.
5. Rumuskan hipotesis (satu kalimat) lalu buktikan dengan `eth_call` state override atau Halmos di fork.
6. Simpan bukti: alamat, blok, calldata, hasil, perintah. Jangan menyimpulkan dari satu `eth_call` tanpa kontrol negatif.

## Setup

```bash
pip install web3 halmos          # web3 v7.16+, halmos dari PyPI
npm install ethers               # v6.17+
forge --version                  # Halmos memakai proyek Foundry
```

## RPC endpoints (publik, tanpa kunci)

Jangan pakai satu endpoint untuk sapuan panjang. Bangun **pool terverifikasi** dulu (gerbang lengkap + rotasi): lihat `references/rpc-pool-verifikasi.md`. Ringkas: `eth_chainId`+`net_version` harus cocok, `eth_syncing` false, timestamp blok < 120 s, tinggi TIDAK beku (dua poll berjeda), dan hash blok pada tinggi sama harus **sepakat antar-provider** (buang minoritas). Batasi laju **per host** dan pensiunkan endpoint yang gagal beruntun.

```
Ethereum: https://ethereum-rpc.publicnode.com  (rate limited ~50 calls, state override WORKS)
          https://1rpc.io/eth                  (getLogs limited to 5 blocks)
          https://eth.llamarpc.com             (backup)
Base:     https://mainnet.base.org             (works, no key)
NOTE: Ankr RPC now requires API key (2026)
```

## Key patterns

### Proper disassembly (CRITICAL)
```python
# MUST skip PUSH data bytes or opcode counts are wrong!
i = 0
while i < len(code_bytes):
    op = code_bytes[i]
    if 0x60 <= op <= 0x7f:  # PUSH1-PUSH32
        n = op - 0x5f
        i += 1 + n  # skip data
    else:
        i += 1
```

### Storage slot calculation
```python
# mapping(address => uint256) at slot N
slot = keccak256(abi.encode(key_address, N))
# nested mapping(address => mapping(address => uint256)) at slot N
inner = keccak256(abi.encode(owner, N))
slot = keccak256(abi.encode(spender, inner))
# keccak-based (Kiln pattern)
slot = keccak256("StakingContract.globalFee")
```

### State override attack sim
```python
w3.eth.call(
    {'to': contract, 'data': calldata},
    state_override={contract: {'stateDiff': {slot_hex: value_hex}}}
)
```

### Proxy detection order
1. ERC-1167 minimal proxy: bytecode memuat `363d3d373d3d3d363d73` (salinan logika inline sesudahnya).
2. EIP-1967 implementation: slot `0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc`.
3. EIP-1967 beacon: slot `0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50`.
4. EIP-1967 admin: slot `0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103`.
5. Legacy: slot 0 atau 1 berisi address.
6. Custom: ada DELEGATECALL (`0xf4`) di bytecode — baca `references/27-tools.md` untuk pola lain.

Slot di atas dari EIP-1967 (Final). Jangan menebak nama slot: `cast storage <proxy> <slot>` lalu `cast code` alamat hasilnya.

## Pitfalls (pojok khas kontrak OP-style)

- **Getter huruf besar.** Immutable `CHALLENGER`/`PROPOSER` di OP-style hanya punya getter `CHALLENGER()`/`PROPOSER()`; memanggil `challenger()` dibalas `execution reverted: 0x` dan mudah salah dibaca sebagai "kontrak rusak". Coba varian huruf besar sebelum menyimpulkan fungsi tidak ada.
- **`execution reverted: 0x` tanpa pesan** sering hanya berarti fungsi itu tidak ada di implementasi/proxy yang dibaca.
- **RPC publik BNB Chain**: `https://bsc-dataseed.bnbchain.org` (56), `https://data-seed-prebsc-1-s1.bnbchain.org:8545` (97), `https://opbnb-mainnet-rpc.bnbchain.org` (204) — `cast chain-id` dulu untuk memastikan jaringan.
- **Alamat dari dokumen bisa basi**: cek `cast code <addr>`; "tidak punya kode" pada alamat yang diklaim portal = konfigurasi lama/dokumen usang.
- `state_override` tidak didukung semua RPC; kalau `eth_call` mengabaikannya, hasil "sukses" palsu — uji dengan override yang seharusnya mengubah hasil.
- Halmos tidak mengeksekusi bytecode yang belum dikompilasi dari sumber: tanpa proyek Foundry yang cocok, pakai `cast`/override.

## Contoh

```bash
# proxy?
cast storage 0x<proxy> 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --rpc-url $RPC
# pemanggilan dengan override (via cast, bila didukung) atau python web3
cast call 0x<contract> "balanceOf(address)(uint256)" 0x<user> --rpc-url $RPC
halmos --contract TokenTest --function testCannotMint
```

## Edge case

- Bytecode `0x` pada alamat yang dilaporkan aktif → cek chain salah atau kontrak self-destruct.
- Proxy dengan admin slot tetapi implementation kosong → belum diinisialisasi; jangan anggap aman.
- `eth_call` di blok terbaru bisa berbeda dari saat tx masuk; kunci blok (`--block`) untuk bukti.
- RPC mengembalikan `0x` untuk fungsi yang memang tidak ada vs fungsi yang revert tanpa pesan — bedakan dengan `cast 4byte` selector.
- Kontrak OP-style: nama getter uppercase; lihat pitfall.

## Guardrail

- Hanya probe kontrak yang boleh diuji (audit/bug bounty/sendiri); jangan menembak mainnet dengan transaksi eksploit.
- Simulasi dan pembuktian di fork; kontrol negatif wajib.
- Kunci RPC/API tidak dicetak; rate limit dihormati (satu host, backoff).
- Jangan menyimpulkan vulnerability dari satu panggilan tanpa sumber/hipotesis yang jelas.

## Kriteria selesai

- Alamat, chain, blok, calldata, dan hasil tercatat; proxy terdeteksi dan implementasi diverifikasi.
- Hipotesis dibuktikan dengan alat (override/Halmos/fork) + kontrol negatif.
- Klaim "tidak ada kode"/"fungsi tidak ada" disertai bukti (`cast code`, selector).

## Files

- `references/bnb-chain-opbnb-addresses.md` — peta kontrak BNB Chain/opBNB, slot proxy, matriks versi.
- `references/melacak-asal-saldo.md` — melacak asal saldo/transfer: bisect blok arsip, jendela log sempit, klasifikasi settlement x402, koreksi waktu-blok Base.
- `references/rpc-pool-verifikasi.md` — membangun pool RPC terverifikasi + rotasi/pensiun endpoint.
- `references/audit-drift-fork-terverifikasi-sourcify-v2-c.md` — audit drift fork terverifikasi (Sourcify v2 + `cast`).
- `references/27-tools.md` — 27 tools; `references/pitfalls.md` — pitfall.
- `~/.hermes/superagent-v7/tools/WEB3_ETHERS_MASTER.md` — referensi lengkap.
- `~/.hermes/superagent-v7/tools/contract_scanner.py` — CLI scanner.
