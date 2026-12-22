---
name: wallet-drainer-analysis
description: "Use when tracing drainer kits and Permit2 abuse."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, wallet, drainer, permit2, forensics, ethereum]
triggers:
  - "wallet drained, lacak kontrak drainer dan signature"
  - "analisis kit drainer Permit2 / SeaPort / EIP-7702"
  - "forensik allowance dan aliran dana setelah phishing"
dependencies: [foundry, cast, python3]
metadata:
  hermes:
    category: defensive-security
    tags: [drainer, permit2, wallet, forensics]
    related_skills: [onchain-contract-verification, seed-entropy-audit, onchain-exploit-arsenal]
---

# Wallet Drainer Analysis

Memahami cara kerja kontrak wallet drainer untuk pertahanan dan forensik: evolusi dari penyalahgunaan
approval ERC-20 sampai drainer Permit2 multi-chain. Berdasarkan analisis on-chain kontrak drainer
aktif (mis. `0x0F7A...0E`) dan laporan industri 2025.

## When to use

- Ada korban/dompet yang terkuras dan perlu merekonstruksi transaksi, signature, serta kontrak pelaku.
- Perlu mengklasifikasi kit drainer (approval abuse, Permit/Permit2, SeaPort offer, EIP-7702 delegation).
- Menilai apakah sebuah alamat adalah drainer, forwarder, atau kontrak tak terkait sebelum melapor.
- Menyusun checklist pencegahan/pemulihan untuk pengguna atau tim.

Bukan untuk: mengambil alih atau memakai kit drainer (di luar cakupan); memindai seed/privkey
(pakai `seed-entropy-audit`); audit kontrak berbayar biasa (pakai `manual-review-engine`).

## Data 2025 (Scam Sniffer via Cointelegraph, Jan 2026)

| Metrik | 2024 | 2025 |
|---|---|---|
| Total kerugian phishing signature (EVM) | ~$494 juta | **$83,85 juta** (−83%) |
| Korban | ~331.000 | **106.000** (−68%) |
| Kerugian rata-rata per korban | — | $790 |
| Serangan > $1 juta | 30 | 11 |
| Saham Permit/Permit2 pada insiden > $1 juta | — | **38%** |

- Serangan terbesar 2025: $6,5 juta (September) lewat signature Permit berbahaya.
- EIP-7702 (Pectra) membuka vektor baru: dua kasus Agustus 2025 = $2,54 juta.
- Q3 2025 (rally ETH) mencatat kerugian tertinggi: $31 juta; Agustus–September ±29% kerugian tahunan.
- Kesimpulan laporan: "drainer ecosystem remains active" — kit lama keluar, kit baru masuk.

Sumber: <https://cointelegraph.com/news/crypto-phishing-losses-fell-83-percent-2025-wallet-drainers> (dibuka 2026-12-21).

## 1. Konsep inti — penyalahgunaan approval ERC-20

```text
1. User:    token.approve(drainContract, type(uint256).max)
            → allowance[user][drainContract] = MAX
2. Attacker: token.transferFrom(user, attacker, balance)
            → token pindah tanpa kunci user — hanya approval terbuka
```

`transferFrom()` memakai `msg.sender` sebagai spender; kontrak drainer ITU spender-nya.

## 2. Permit / Permit2

- **EIP-2612 `permit`**: signature off-chain mengesahkan allowance; tidak perlu tx `approve`.
  Signature bisa dipakai ulang sampai `deadline` + `nonce` habis.
- **Permit2** (Uniswap) = dua kontrak:
  - `SignatureTransfer` — izin sekali pakai, berlaku hanya dalam tx yang sama; allowance token
    dilewati, jadi approval tidak terlihat di `eth_approval` log.
  - `AllowanceTransfer` — allowance berbasis signature dengan jumlah + durasi (`expiration`).
  - Alamat kanonik: `0x000000000022D473030F116dDEE9F6B43aC78BA3` (semua chain).
  - Domain `PermitBatch`/`PermitSingle` — periksa `spender`, `permitted` (token+amount), `deadline`,
    `nonce`. `permitWitnessTransferFrom` dipakai SeaPort/Blur-style offer.

## 3. Storage layout untuk DELEGATECALL

```text
DrainerMain:  Slot 0: owner (address)      Slot 1: victims array length
ExploitChild: Slot 0: owner                Slot 1: attacker  ← membaca victims.length (SALAH)
```

`ExploitChild` harus punya tepat 2 state variable yang memetakan slot 0–1; jika tidak, `owner`
dan panjang array tertukar dan drain gagal.

## 5. Strategi multi-chain

Alamat CREATE2 sama di setiap chain; approval bersifat per-chain.

```solidity
registerChain(uint256 cid) { chainDeployed[cid] = true; }
```

Bytecode sama dideploy di Base, Optimism, Arbitrum, dst. — tiap chain dikuras terpisah. Untuk
forensik: cari alamat yang sama di chain lain lewat `cast code` di beberapa RPC.

## 6. Penghindaran (dari kontrak hidup 0x0F7A...0E)

| Teknik | Implementasi |
|---|---|
| Zero storage | Hanya parameter, tanpa state persisten |
| 8 selector tak dikenal | Tidak ada di basis data 4byte |
| Tanpa event | Drain senyap |
| Selfdestruct anak | 4 kontrak, semuanya hilang |
| Cek harga gas | Ambang harga front-run |
| Batas batch | 64 per panggilan |

EIP-6780: sejak Cancun `selfdestruct` tidak menghapus kode (hanya transfer saldo) — kontrak "hilang"
masih bisa dipanggil. Jangan menganggap kode hilang sebagai bukti tidak ada kerusakan.

## 7. Forensik

```bash
RPC=${RPC:?set RPC url}            # RPC publik bisa mati; pakai node sendiri
ADDR=0x0F7A...0E

cast code $ADDR --rpc-url $RPC | head -c 200          # ada kode? (EIP-6780)
cast code-size $ADDR --rpc-url $RPC
# Opcode mencurigakan: CALL 0xf1, DELEGATECALL 0xf4, CREATE 0xf0, CREATE2 0xf5, SELFDESTRUCT 0xff
cast disassemble $(cast code $ADDR --rpc-url $RPC) | grep -E "DELEGATECALL|SELFDESTRUCT|CREATE2"

# Storage: semua nol = proxy/forwarder
cast storage $ADDR 0 --rpc-url $RPC
cast storage $ADDR 1 --rpc-url $RPC

# Selector yang dipanggil pemakan korban (dari tx korban)
cast 4byte $(cast calldata "transferFrom(address,address,uint256)" 2>/dev/null || echo 0x23b872dd)
```

Jejak approval/permit:

```bash
# Approval log korban → spender
cast logs --address $TOKEN --from-block $BLK \
  'Approval(address indexed owner, address indexed spender, uint256 value)' \
  $VICTIM --rpc-url $RPC | tail -20

# lacak aliran keluar dari alamat penerima
cast tx $TXHASH --rpc-url $RPC
cast receipt $TXHASH --rpc-url $RPC --json | jq '.logs'
```

Untuk token yang tidak punya ABI: baca `allowance(owner,spender)` langsung dengan
`cast call $TOKEN "allowance(address,address)(uint256)" $VICTIM $SPENDER`.

## 8. Checklist pertahanan

| Tindakan | Alat |
|---|---|
| Cabut approval | revoke.cash / `cast send $TOKEN "approve(address,uint256)" $SPENDER 0` |
| Jangan approve tak terbatas | jumlah persis per tx |
| Verifikasi domain | URL + umur SSL + tanggal pembuatan domain |
| Isolasi dompet | hot ≠ cold wallet |
| Monitoring tx | alert keluar real-time |
| Hardware wallet | Ledger/Trezor (tetap cek isi transaksi) |

## 13. Pelacakan CEX & realitas pemulihan

| Jumlah | Dilacak? | Pulih | Waktu |
|---|---|---|---|
| < $1k | ❌ tidak ada yang menyelidiki | 0% | — |
| $1k–50k | ⚠️ jika lapor cepat | 10–30% | hari–minggu |
| $50k–1M | ✅ CEX + Chainalysis | 30–60% | minggu–bulan |
| > $1M | ✅ FBI/Interpol | 50–80% | 1–2 tahun |

**Jendela kritis:** 0–1 jam pasca-drain. Jika dilaporkan sebelum penyerang menarik dari CEX, freeze
mungkin. Setelah 24 jam + banyak hop, peluang turun tajam. Tabel ini heuristik industri, bukan
jaminan — catat dasar penilaian di laporan.

**CEX ber-KYC (Binance, Coinbase):** bisa freeze, tetapi butuh laporan + bukti + kadang perintah
pengadilan. CEX kecil tanpa KYC (offshore) = jalan buntu.

## Jebakan

- Menyimpulkan "drainer" dari satu `Approval` — banyak protokol sah memakai `Permit2`/SeaPort.
  Cocokkan selector, alamat kanonik, dan korban aktual.
- Lupa bahwa `SignatureTransfer` tidak meninggalkan log `Approval`; ketiadaannya bukan berarti
  tidak ada signature.
- Membaca storage slot 0/1 tanpa cek arsitektur proxy (`EIP-1967` impl di slot keccak) — gunakan
  `cast storage $ADDR 0x3608...bbc`.
- Mengira `selfdestruct` menghapus kode (EIP-6780, Cancun) — kode tetap ada.
- Menyalin alamat "drainer terkenal" dari postingan tanpa verifikasi on-chain.

## Kriteria selesai

- [ ] Alamat kontrak, tx hash, dan signature (jika ada) tercatat dengan bukti `cast`/RPC.
- [ ] Klasifikasi vektor: approval ERC-20 / permit EIP-2612 / Permit2 / SeaPort / EIP-7702.
- [ ] Aliran dana minimal 2 hop setelah penerima pertama, dengan chain dan waktu.
- [ ] Laporan memisahkan fakta on-chain dari heuristik (tabel CEX ditandai perkiraan).
- [ ] Rekomendasi pertahanan spesifik untuk korban (cabut approval, monitor, lapor CEX).

## Referensi

- `references/evolution.md` — kode V1→V5
- `references/testing-patterns.md` — pola uji Foundry (MockToken, EIP-6780, batas batch)
- `references/4-permit2-integration.md`, `references/11-fund-flow-architecture.md`
- `references/2-architecture-evolution.md`, `references/9-pitfalls.md`, `references/10-gas-economics.md`
- `references/12-distribution-vectors-how-victims-are-foun.md`, `references/simdrainer-template.md`
- Permit2 overview: <https://developers.uniswap.org/docs/protocols/permit2/overview> (dibuka 2026-12-21)
- Approval hacks & exploits ("Over $351M stolen since 2020"): <https://revoke.cash/en/exploits> (dibuka 2026-12-21)
