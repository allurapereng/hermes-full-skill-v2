---
name: standalone-audit-project
description: "Use when auditing a big repo as a testable subset."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [defensive-security, audit, foundry, halmos, echidna, medusa]
triggers:
  - "repo besar tidak bisa di-build karena dependency/submodule hilang"
  - "via_ir true tapi Halmos gagal parse AST"
  - "perlu proyek minimal yang bisa dites terpisah dari repo penuh"
dependencies: [forge, halmos, echidna, medusa, mythril, python3]
metadata:
  hermes:
    category: defensive-security
    tags: [audit, foundry, halmos, echidna, medusa]
    related_skills: [hajar-kontrak, manual-review-engine, manual-review-training, solidity-invariant-verification]
---

# Standalone Audit Project Setup

## When to use

When auditing a protocol with:

- Multiple repos with cross-repo imports
- Heavy external deps (LayerZero, Uniswap, Chainlink) that can't resolve
- `via_ir = true` needed for stack-too-deep but breaks Halmos
- Git submodules not initialized or private repos inaccessible
- Build fails due to missing test/script deps but core logic is analyzable

Bukan untuk: audit kontrak yang repo-nya sudah bisa di-build (pakai `hajar-kontrak`); verifikasi formal penuh dengan Certora/Kontrol (pakai `formal-verification-tooling`); fuzzing invariant yang sudah punya harness matang (pakai `solidity-invariant-verification`).

## Langkah kerja

1. **Kunci versi**: satu commit/tag (`git tag audit-2026-12`), catat hash; jangan audit kode yang berubah.
2. **Buat proyek minimal**: salin hanya kontrak yang diuji + dependency yang benar-benar dipakai; jangan bawa seluruh repo.
3. **Pin compiler** di `foundry.toml` (`solc = "0.8.26"` atau versi deploy) dan pastikan `forge install && forge build` jalan dari clone kosong.
4. **Buktikan build bersih** sebelum menambah harness; catat perbedaan versi deployed vs repo.
5. **Pilih alat sesuai keterbatasan** (Halmos tanpa via_ir, Echidna tanpa argumen fungsi, Medusa `medusa fuzz`, Mythril `--solc-json` file).
6. **Jalankan properti/invariant** dengan timeout eksplisit; simpan counterexample dan reproduksi.
7. **Catat batas**: kontrak yang tidak tersalin, dependency yang di-stub, versi yang berbeda.

## Halmos Compatibility (CRITICAL)

**via_ir strips AST → Halmos cannot parse build output.**

Solution: Create a SEPARATE minimal project for Halmos properties:

```bash
mkdir -p /tmp/halmos-<name>/{src,test,lib}
cd /tmp/halmos-<name>
forge init --no-git --force

# Copy ONLY the contract under test (simplified if needed)
# NO via_ir in foundry.toml
# If stack-too-deep: simplify the contract (extract logic into smaller functions)

# Halmos properties use check_ prefix
cat > test/Props.t.sol << 'EOF'
// SPDX-License-Identifier: MIT
pragma solidity 0.8.29;
import "forge-std/Test.sol";
import "../src/Target.sol";

contract Props is Test {
    Target target;
    function setUp() public { target = new Target(); }

    function check_property_name(uint128 rawInput) public {
        uint256 input = uint256(rawInput) % BOUND + MIN;
        // ... property assertion
        assert(result <= expected);
    }
}
EOF

# Run with all 3 solvers, --loop 20 for loop-heavy code
halmos --solver z3 --contract Props --solver-timeout-assertion 30000 --loop 20
halmos --solver bitwuzla --contract Props --solver-timeout-assertion 30000 --loop 20
halmos --solver yices --contract Props --solver-timeout-assertion 30000 --loop 20
```

## Echidna Harness Pattern

**Echidna does NOT support function arguments.** Use state-based approach:

```solidity
contract EchidnaHarness {
    Target target;
    uint256 public param1;
    uint256 public param2;

    constructor() { target = new Target(); param1 = DEFAULT; }

    // Setters for fuzzer to call
    function setParam1(uint256 x) public { param1 = x % MAX + MIN; }
    function setParam2(uint256 x) public { param2 = x % MAX + MIN; }

    // Properties (no arguments!)
    function echidna_invariant_holds() public view returns (bool) {
        try target.functionUnderTest(param1, param2) returns (uint256 result) {
            return result <= EXPECTED_MAX;
        } catch { return true; }  // Reverts are acceptable
    }
}
```

## Mythril Configuration

**--solc-json must be a FILE, not inline JSON. Must include remappings + viaIR:**

```bash
cat > /tmp/mythril_settings.json << 'EOF'
{"optimizer":{"enabled":true,"runs":200},"evmVersion":"cancun","viaIR":true,"remappings":["@openzeppelin/contracts/=lib/openzeppelin-contracts/contracts/","forge-std/=lib/forge-std/src/"]}
EOF

python3 -m mythril analyze src/Target.sol \
  --solc-json /tmp/mythril_settings.json \
  -t 3 --execution-timeout 60
```

## Medusa Command

```bash
# Correct: medusa fuzz (not bare 'medusa')
medusa fuzz 2>&1 | tail -20

# Config: medusa.json in project root
# targetContracts must match contract names in build output
# propertyTesting.testPrefixes: ["echidna_"]
# assertionTesting.enabled: true
```

## Fork Test Pattern

```solidity
contract ForkTest is Test {
    function setUp() public {
        vm.createSelectFork("https://arbitrum-one-rpc.publicnode.com");
    }

    function test_Invariants() public {  // NOT 'view' — emit modifies state
        ITarget target = ITarget(DEPLOYED_ADDRESS);
        uint256 value = target.getter();
        emit log_named_uint("value", value);
        assertGe(value, EXPECTED_MIN);
    }
}
```

## Deployed vs Repo Version Check

For upgradeable protocols, ALWAYS check:

```python
# Read IMPLEMENTATION_VERSION from deployed contract
version = contract.functions.IMPLEMENTATION_VERSION().call()
# Compare with repo
# Mismatch is EXPECTED if protocol upgraded since bounty commit
# Document it but don't report as finding
```

## References

- `references/stablecoin-yield-vault-patterns.md` — Architecture, invariants, attack vectors, and FP patterns for stablecoin yield vault protocols (from USDai audit).
- `references/pull-oracle-payload-harness.md` — Driving a signed-payload pull oracle (appended-calldata) in a local Foundry project: field layout, control set, traps, and how to read the binding verdict.

## Pitfalls

1. **Don't spend >15 min fixing full repo build** — extract core and move on
2. **via_ir + Halmos = incompatible** — always need separate non-via_ir build
3. **Echidna: no function args** — state-based harness only
4. **Mythril: --solc-json is a FILE path** — not inline JSON string
5. **Medusa: `medusa fuzz`** — bare `medusa` just shows help
6. **Foundry test: `emit` in `view` function = compile error** — remove `view`
7. **Halmos: `--contract` not `--test`** for contract name filtering
8. **Halmos: `--loop N`** to increase loop unrolling bound (default 2 is too low)
9. **OZ v5.x moved ReentrancyGuardUpgradeable** — check actual path in lib/
10. **forge build --skip test --skip script** still fails if test imports missing deps — use standalone project instead
11. **Kode berubah setelah tag** — diff setelah `audit-<tanggal>` adalah kode yang belum direview; catat, jangan dianggap sudah diaudit (Nomad $190 juta 2022: upgrade sebelumnya menandai zero hash sebagai trusted root).
12. **Versi deployed berbeda dari repo** — dokumentasikan; jangan dilaporkan sebagai temuan tanpa dampak.

## Guardrail

- Jangan mengubah repo target; bekerja di salinan `/tmp` atau worktree terpisah.
- Jangan men-stub dependency yang memegang logika keamanan tanpa mencatatnya sebagai batas audit.
- Jangan mengklaim properti "terbukti" hanya karena fuzzer tidak menemukan counterexample dalam satu seed.
- Jangan menghapus kontrak dari subset hanya agar build lolos; catat alasan dan dampaknya.

## Verifikasi

- `forge install && forge build` lulus dari clone kosong; `forge test` lulus.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- `halmos`/`echidna`/`medusa` menghasilkan counterexample atau menyatakan batas waktu, bukan "aman" tanpa bukti.

## Kriteria selesai

- Ada tag/commit yang dikunci + hash-nya.
- Proyek minimal build bersih dari clone kosong; compiler dipin.
- Properti/invariant yang diuji tercatat dengan perintah reproduksi.
- Batas (kontrak tidak tersalin, stub, versi beda) tertulis di laporan.

## Detail references

- `references/pull-oracle-appended-calldata-harness.md` — Pull-Oracle / Appended-Calldata Harness
- `references/the-pattern.md` — The Pattern
- `references/pull-oracle-payload-harness.md` — payload oracle lengkap
- `references/stablecoin-yield-vault-patterns.md` — pola vault yield stablecoin

## Sumber

- QuillAudits, "How to prepare a Foundry project for a smart contract audit" (23 Nov 2026) — https://shield.quillaudits.com/blog/prepare-foundry-project-for-audit
- Code4rena, Megapot findings & analysis report (5 Jan 2026) — https://code4rena.com/reports/2025-11-megapot
- claudit — search Solodit's 20,000+ audit findings from Claude Code/Codex CLI — https://github.com/marchev/claudit
- Foundry book, forge test & fork testing — https://book.getfoundry.sh/forge/tests
- Halmos releases — https://github.com/a16z/halmos/releases
