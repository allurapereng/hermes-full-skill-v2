---
name: defi-security-audit
description: 'Use when auditing DeFi contracts with Foundry PoCs.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
    tags: [defi, solidity, foundry, audit, bug-bounty, immunefi]
    triggers: [audit DeFi, fondry PoC, oracle manipulation, flash loan, source-only audit]
    related_skills: [audit-finding-patterns, smart-contract-audit-tooling, bug-bounty-submission, flash-loan-profit-engine]
---

# DeFi Security Audit / Bug Bounty Workflow

## When to Use

- Audit kontrak DeFi dengan source terverifikasi atau bytecode saja, untuk laporan bounty (Immunefi/Code4rena) atau audit internal.
- Menilai apakah target layak (TVL, umur, riwayat audit, source tersedia) sebelum menghabiskan waktu.
- Membangun PoC Foundry yang membuktikan bug pada fork mainnet/Base.
- Membedah fork protokol untuk mencari regresi keamanan antara V1 dan V2.
- Bukan untuk: audit Solidity umum tanpa target DeFi (`audit-finding-patterns`), pengujian black-box web (`hajar-web`), atau menjalankan drainer/eksploit nyata ke dana orang lain (`wallet-drainer-analysis` untuk forensik).

## Alur kerja

1. **Layak dinilai?** Source tersedia, TVL > 0, umur < 3 bulan atau baru upgrade, ada program bounty. Pakai kriteria skip di bawah.
2. **Recon**: `cast code`, selector dari bytecode, deteksi proxy (EIP-1967/UUPS/1167), audit PDF untuk known issues.
3. **Ambil source** dari explorer (Blockscout keyless bila Etherscan butuh API key), `npm pack`, atau clone repo; resolve proxy dulu.
4. **Triage alat**: Slither/Aderyn/Medusa; buang temuan kelas umum, lalu manual review pola novel (lihat `references/novel-exploit-patterns.md`).
5. **PoC di fork** dengan Foundry: satu test per hipotesis, assert kerugian nyata, jalankan ulang.
6. **Nilai dampak** (severity, $ at risk), tulis laporan, cek duplikat, submit.

## Perintah nyata

```bash
# recon: kode ada? selector? proxy?
cast code <ADDRESS> --rpc-url <RPC> | wc -c
BYTECODE=$(cast code <ADDRESS> --rpc-url <RPC>)
python3 -c "import re;bc='''$BYTECODE''';print('\n'.join(sorted({'0x'+m.group(1) for m in re.finditer(r'63([0-9a-f]{8})(?!0000)',bc)})))"
cast storage <ADDRESS> 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --rpc-url <RPC>

# source keyless via Blockscout (resolve impl dulu)
curl -s "https://eth.blockscout.com/api/v2/smart-contracts/$IMPL" | python3 -c "import json,sys;d=json.load(sys.stdin);open('src/'+d.get('name','Contract')+'.sol','w').write(d.get('source_code',''))"

# triage statis + PoC fork
slither . --json slither.json 2>/dev/null | tail -20
forge test --fork-url https://base.gateway.tenderly.co --match-test testExploit -vvv
forge test --fork-url https://base.gateway.tenderly.co --match-test testExploit --gas-report

# cari bug di diff fork
git clone --depth 1 https://github.com/velodrome-finance/contracts.git v
git clone --depth 1 https://github.com/aerodrome-finance/contracts.git a
diff -r v/contracts a/contracts
```

## Severity

Critical / High / Medium — alasan harus menyebut dana yang berisiko, syarat serangan, dan apakah tanpa izin.

## Root Cause

Kode terdampak, nomor baris, penjelasan. Sebut fungsi dan invariant yang dilanggar.

## Attack Flow

Bernomor, step-by-step, sebut panggilan kontrak dan prasyarat (siapa penyerang, izin apa, blok/waktu).

## Proof of Concept

Test Foundry yang benar-benar dijalankan; tempel output `forge test` dan angka saldo sebelum/sesudah.

## Impact

Apa yang dicapai penyerang, nilai $, apakah dana bisa diselamatkan.

## 5. Base Chain Specifics

- RPC: `https://base.gateway.tenderly.co`
- ParaSwap API works for wallet swaps, NOT for flash loan flows (balance check at quote time)
- Uniswap Universal Router: `0xfdf682f51fe81aa4898f0ae2163d8a55c127fbc7`
- Aave V3 Pool: `0xA238Dd80C259a72e81d7e4664a9801593F98d1c5`

### When to skip a target

- No source code (private/unavailable) → skip. If a protocol does not open-source its contracts, you cannot audit them pre-deployment.
- Dead/dormant protocol: contracts have 0 code on expected chains, TVL = $0. Even a valid bug yields minimal reward (no "Funds at Risk").
- Auto-compounders (Yearn forks): no oracle of their own; they inherit underlying pool pricing. Not a target for oracle manipulation.
- Bonding-curve protocols (Metronome): set price from supply/reserve formula, not external feed. Not a target for oracle manipulation.
- 50+ audits from top firms → skip. Probability of finding a critical bug approaches zero.
- No bug bounty program → stakeholder trade-off: report for goodwill (no guaranteed reward) or hold for a future program.
- **Mature protocols (3+ years, multi-version, well-audited)** → extremely low ROI. Example: Ampleforth (WAMPL + Spot + Token Geyser, ~3000 lines audited, 0 findings). Code that survived multiple versions and audits has consistent rounding, ReentrancyGuard everywhere, and no removed protections. Don't waste time here.
- **Protocols > $1B TVL with 3+ audits** → confirmed 0 exploitable bugs across Morpho ($5B), Aave ($30B), EtherFi ($8B), Lido ($30B), EigenLayer ($15B). All have stored accounting, multiple defense layers, and extensive formal verification. Use them as REFERENCES for secure patterns, not as bug targets.
- **Closed-source protocols** → can identify centralization risks (rate setter architecture, admin multisig threshold) via on-chain probing, but CANNOT confirm logic bugs. Useful for risk reports, insufficient for bounty submissions.

### Target selection for maximum ROI

**High-value targets (bugs likely):**
- Protocols that RECENTLY UPGRADED (V1→V2, migration) — regressions are the #1 source of bounties
- Protocols deployed < 3 months — fewer eyes on code
- Protocols with public source but NO public audit report yet
- Protocols that changed accounting/logic between versions (diff V1 vs V2)

**Duplicate risk assessment (before spending time):**

| Bug type | Duplicate risk | Why |
|----------|---------------|-----|
| Well-known patterns (ERC4626 inflation, reentrancy) | 40-50% | Every auditor checks these first |
| Protocol-specific logic errors | 10-20% | Requires deep protocol understanding |
| Cross-contract composability bugs | <10% | Requires multi-contract analysis |
| V1→V2 regression (removed protection) | 20-30% | Visible in diff but needs on-chain verify |

**Rule:** If the bug is a "textbook pattern" that any auditor would find in 30 minutes, expect duplicates. If it requires understanding protocol-specific economics + on-chain parameter verification, duplicates are unlikely.

### Fork comparison technique

Many DEX/Lending protocols fork from established codebases. **Bugs hide in the differences.**

```bash
git clone --depth 1 https://github.com/velodrome-finance/contracts.git v
git clone --depth 1 https://github.com/aerodrome-finance/contracts.git a
diff -r v/contracts a/contracts
```

Check for: removed MINIMUM_LIQUIDITY, changed sync()/skim() behavior, modified fee calculation, different Oracle/TWAP implementation.

## Jebakan

- Menilai target dari TVL saja: protokol > $1B dengan 3+ audit hampir pasti 0 temuan. Waktu lebih baik untuk protokol baru upgrade.
- Menyerahkan temuan tanpa PoC yang jalan; reporter yang tidak bisa direproduksi triager ditolak.
- Membaca source impl tanpa resolve proxy → audit kontrak yang salah.
- Blockscout `name` bisa salah label (oracle impl mengembalikan "RegistryAccess"); baca source hasil ekstrak.
- Pola textbook (ERC4626 inflation, reentrancy) 40–50% duplikat; cari regresi V1→V2 atau bug ekonomi spesifik protokol.
- Audit report PDF adalah petunjuk gratis: `strings audit.pdf | grep -i "donat\|inflat\|your-pattern"` sebelum menyimpulkan bug baru.
- Fork test harus memakai blok/waktu yang relevan; `forge test` yang lolos karena state fork default bukan bukti.

## Verifikasi

- `forge test --match-test testExploit -vvv` membuktikan rugi nyata dengan assert saldo sebelum/sesudah; jalankan 2× hasil sama.
- `cast code` mengembalikan bytecode non-kosong dan `cast storage` slot proxy terisi sesuai dugaan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat (forge/slither/cast) diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://book.getfoundry.sh/
- https://docs.soliditylang.org/en/latest/security-considerations.html
- https://github.com/crytic/slither
- https://immunefi.com/

## Detail references

- `references/detail-references.md` — Detail references
- `references/fix-recommendation.md` — Fix Recommendation
- `references/1-reconnaissance.md` — Recon, proxy, Blockscout keyless
- `references/novel-exploit-patterns.md` — pola exploit yang jarang
- `references/flash-loan-attack-patterns.md` — pola flash loan
- `references/protocol-scanning-workflow.md` — alur scanning protokol
- `references/4-bug-bounty-submission.md` — format pengiriman
