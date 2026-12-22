---
name: onchain-contract-verification
description: "Use when recovering deployed contract source."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, evm, bytecode, sourcify, etherscan, heimdall, forensics]
triggers:
  - "verifikasi apakah bytecode on-chain cocok dengan repo"
  - "baca storage layout kontrak tanpa ABI"
  - "deteksi proxy EIP-1167/1967 dan selector tak dikenal"
dependencies: [foundry, cast, python3, jq, curl]
metadata:
  hermes:
    category: defensive-security
    tags: [evm, bytecode, verification, proxy, storage]
    related_skills: [wallet-drainer-analysis, manual-review-engine, onchain-exploit-arsenal]
---

# On-Chain Contract Verification

Membaca kontrak yang sudah dideploy: mencocokkan bytecode dengan klaim source, mendeteksi proxy,
mengenali selector tanpa ABI, dan menelusuri penyimpanan. Dipakai saat source tidak tersedia,
tidak cocok, atau ada kecurigaan bytecode sudah berbeda dari repo.

## When to use

- Memverifikasi apakah kontrak on-chain cocok dengan source yang diklaim (repo/commit/tag).
- Mengecek vault ERC-4626 memakai virtual shares (mitigasi serangan inflasi).
- Membaca storage layout kontrak tanpa ABI, atau mendeteksi proxy (EIP-1167, EIP-1967, UUPS, custom).
- Mengenali selector/fungsi yang tidak ada di ABI, termasuk setelah upgrade.
- Mendiagnosis token yang tidak bisa dijual: honeypot vs gerbang venue/relayer vs pajak hook V4.

Bukan untuk: audit logika manual (pakai `manual-review-engine`); analisis drainer (pakai
`wallet-drainer-analysis`); membongkar bytecode tanpa-chain (pakai `re-charter`).

## Langkah kerja

1. **Ambil bytecode & metadata**: `cast code`/`cast code-size`, catat block + chain id + RPC.
2. **Cek verifikasi publik** (urutan: explorer ber-API key → Sourcify → decompile):
   - Etherscan API **V2** multi-chain (`chainid=` wajib; V1 dimatikan 15 Agustus 2025).
   - Sourcify APIv2 (`/v2/contract/{chain}/{address}`) untuk verified + partial match.
3. **Cocokkan bytecode**: bandingkan versi terkompilasi repo (hash metadata CBOR di 2 byte
   terakhir) atau `forge verify-bytecode`.
4. **Deteksi proxy** dan resolve implementation (lihat bagian 2).
5. **Identifikasi selector** (PUSH4) dan cari namanya; tandai yang tak dikenal.
6. **Baca storage** untuk menemukan owner/admin/impl/parameter; cek tipe transient storage.
7. **Bila perlu fork test**: `forge test --fork-url` untuk membuktikan perilaku (lihat ref 8).

## 1. Verifikasi via explorer & Sourcify

```bash
CHAIN=1
ADDR=0x...
KEY=$ETHERSCAN_API_KEY

# Etherscan API V2 (wajib chainid; V1 sudah deprecated 2025-08-15)
curl -s "https://api.etherscan.io/v2/api?chainid=$CHAIN&module=contract&action=getsourcecode&address=$ADDR&apikey=$KEY" | jq '.'

# Cek status sumber: "" berarti belum terverifikasi
curl -s "https://api.etherscan.io/v2/api?chainid=$CHAIN&module=contract&action=getsourcecode&address=$ADDR&apikey=$KEY" \
  | jq -r '.result[0].SourceCode' | head -5

# Sourcify APIv2 (tanpa API key)
curl -s "https://sourcify.dev/server/v2/contract/$CHAIN/$ADDR?fields=all" | jq '.match, .abi | type'
# Fallback repository Sourcify (file statis)
curl -sI "https://repo.sourcify.dev/contracts/full_match/$CHAIN/$ADDR/metadata.json"
```

- Sourcify **API v1 dimatikan total 7 Juli 2026**; gunakan `/v2/contract/{chainId}/{address}`.
- `getsourcecode` mengembalikan `SourceCode` kosong untuk kontrak belum terverifikasi — jangan
  dianggap kontraknya jahat, lanjut ke dekompilasi.

## 2. Deteksi proxy

```bash
# EIP-1167 minimal proxy (45 byte): 363d3d373d3d3d363d73 + 20 byte impl + 5af43d...
CODE=$(cast code $ADDR --rpc-url $RPC)
if [ "${CODE:2:20}" = "363d3d373d3d3d363d73" ]; then
  echo "EIP-1167 → impl 0x${CODE:22:40}"
fi

# EIP-1967 implementation & admin (slot keccak)
cast storage $ADDR 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --rpc-url $RPC
cast storage $ADDR 0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103 --rpc-url $RPC

# Beacon (EIP-1967 beacon slot)
cast storage $ADDR 0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50 --rpc-url $RPC

# Gnosis Safe
cast code $ADDR --rpc-url $RPC | grep -c "6a761202"     # execTransaction selector
cast call $ADDR "getThreshold()(uint256)" --rpc-url $RPC
cast call $ADDR "getOwners()(address[])" --rpc-url $RPC
```

EIP-1167 storage: clone memakai DELEGATECALL, jadi storage per-instance; semua slot nol berarti
kontrak hanya memakai immutable + mapping (hitung slot mapping lewat `keccak256`).

## 3. Selector tanpa ABI

```bash
BYTECODE=$(cast code $ADDR --rpc-url $RPC)
python3 - "$BYTECODE" <<'PY'
import re,sys
bc=sys.argv[1][2:]
for m in sorted(set(re.findall(r'63([0-9a-f]{8})', bc))):
    if m not in ('00000000','ffffffff'): print('0x'+m)
PY

curl -s "https://www.4byte.directory/api/v1/signatures/?hex_signature=0xSELECTOR" \
  -H "User-Agent: Mozilla/5.0" | jq '.results[0].text_signature'
```

Selector yang tidak ada di 4byte bukan bukti malware — bisa custom/baru. Catat dan lanjutkan
dengan dekompilasi (Heimdall: `heimdall decompile $ADDR --rpc-url $RPC`).

## 4. Transient storage (EIP-1153, Cancun+)

`TSTORE = 0x5d`, `TLOAD = 0x5c` di bytecode yang dideploy.

```bash
CODE=$(cast code $ADDR --rpc-url $RPC)
echo "TSTORE ~$(grep -o 5d <<<"$CODE" | wc -l) TLOAD ~$(grep -o 5c <<<"$CODE" | wc -l)"
```

Hati-hati: hitungan substring hex kasar (bisa false positive). Transient storage dipakai untuk
reentrancy guard, flag `_expectedReceiveAmount`, dan konteks antar-panggilan dalam satu tx.
Tidak persisten — bersih di akhir tx, jadi aman untuk guard tetapi tidak bisa dibaca tx berikutnya.

## 5. ERC-4626 & storage layout

- Cek virtual shares/offset: baca `decimals()` implementasi dan `_decimalsOffset()` (jika ada).
  Tanpa offset, depositor pertama bisa menyerang vault kosong lewat donasi.
- Layout: baca slot 0..n, cocokkan dengan `forge inspect <Contract> storageLayout` untuk repo.
- Lihat `references/1-storage-layout-discovery-no-abi-needed.md` dan
  `references/3-erc4626-virtual-shares-verification-critic.md`.

## Jebakan

- **Etherscan V1 mati** (15 Agustus 2025): semua panggilan harus ke `api.etherscan.io/v2/api`
  dengan `chainid`. Respons V1: `"You are using a deprecated V1 endpoint"`.
- **Source code bukan bukti bytecode**: kontrak bisa punya metadata berbeda / compiler berbeda.
  Selalu bandingkan hash atau `forge verify-bytecode`.
- **Proxy tanpa admin**: `admin` EIP-1967 bisa nol (transparent proxy memakai `ProxyAdmin`).
- **Salah RPC**: baca slot di chain salah memberi hasil nol → kesimpulan "storage kosong" palsu;
  jangan menyimpulkan dari satu RPC saja.
- **`cast code` mengembalikan `0x`**: alamat EOA/belum dideploy; cek nonce.
- **Selfdestruct pasca-Cancun** tidak menghapus kode (EIP-6780).

## Kriteria selesai

- [ ] Chain, block, alamat, dan RPC tercatat di laporan.
- [ ] Status verifikasi dilaporkan dari minimal dua sumber (explorer + Sourcify/decompile).
- [ ] Proxy/implementation (bila ada) terbukti lewat slot atau pola bytecode.
- [ ] Daftar selector tak dikenal + hasil dekompilasi dilampirkan.
- [ ] Kesimpulan ("cocok"/"tidak cocok") merujuk bukti bytecode, bukan hanya UI explorer.

## Sumber

- Etherscan V2 migration (V1 deprecated 2025-08-15): <https://docs.etherscan.io/v2-migration> (dibuka 2026-12-21)
- Sourcify APIv2 lookup: <https://docs.sourcify.dev/blog/apiv2-lookup-endpoints> (dibuka 2026-12-21)
- Sourcify API docs: <https://docs.sourcify.dev/docs/api>
- Heimdall-rs (decompiler): <https://github.com/Jon-Becker/heimdall-rs>
- `references/6-deployed-vs-repo-selector-diff-critical.md`
- `references/7-tradability-forensics-i-bought-this-token-.md`
- `references/7-rate-setter-admin-chain-tracing-closed-sou.md`
- `references/web3-py-ethers-js-security-forensics-toolkit.md`, `references/blackbox-closed-source-audit.md`
- `references/4-security-tool-pipeline.md`, `references/8-fork-test-verification-pitfalls.md`,
  `references/7b-pitfalls.md`, `references/reference-files.md`
