---
name: solidity-audit-toolchain
description: "Jalankan matriks alat audit Solidity lengkap."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [solidity, audit, slither, halmos, echidna, medusa, fuzzing]
triggers: ["matriks alat audit solidity", "udah pake semua tool", "halmos timeout", "aderyn dihentikan"]
dependencies: [python3, forge, slither, semgrep, echidna, medusa, halmos, z3]
metadata:
  hermes:
    category: defi
    requires_toolsets: [terminal]
---

# Solidity Audit Toolchain

## When to use

- Mengaudit proyek Solidity dengan matriks alat lengkap (statis, fuzz, simbolik).
- Operator bertanya "udah pake semua tool?" sebelum verdict dikeluarkan.
- Proyek berat (`via_ir` + Osaka/Prague) butuh harness terpisah, atau Halmos timeout dan perlu cross-check Z3.
- Matriks alat harus disesuaikan karena Aderyn dihentikan Cyfrin (Nov 2026).

Bukan untuk: menilai satu temuan secara manual (`manual-review-engine`), membuktikan exploit di fork (`hx-anvil-fork-uji`), atau memeriksa kontrak yang sudah ter-deploy (`onchain-security-toolkit`).

## CRITICAL RULE: Run ALL Tools Before Reporting
The user WILL ask "udah pake semua tool?" — this is a verification checkpoint.
You MUST have actually executed every applicable tool before answering.
Never report a verdict without running the full matrix.

## Tool Execution Order (dependency-aware)

```
Phase 1 — No compile needed (run immediately, parallel):
  1. Semgrep (custom + auto rules)
  2. Custom static scanner (regex patterns)
  3. Z3 formal verification (standalone Python)
  4. On-chain verification (web3.py bytecode/state)
  5. Economic/logic analysis (manual + scripted)
  6. Access control matrix extraction
  7. Cross-contract interaction mapping

Phase 2 — Needs forge build:
  8. forge build (background if heavy)
  9. Slither (needs compiled artifacts)
  10. Aderyn (LEGACY — dihentikan Cyfrin Nov 2026; opsional, jangan dijadikan gerbang)

Phase 3 — Needs compiled harness:
  11. Echidna (property tests)
  12. Medusa (property tests)
  13. Halmos (symbolic execution)
  14. Mythril (per-file, can run without full build)

Phase 4 — Cross-validation:
  15. Z3 cross-check for any Halmos timeouts
  16. Bytecode verification (deployed vs compiled)
```

## Heavy Project Workarounds

Projects using `via_ir = true` + new EVM versions (osaka/prague) + solc >=0.8.30:
- Compilation takes 5-15+ minutes — run `forge build` in BACKGROUND
- `clz` opcode (Osaka) breaks solc <0.8.34 — cannot downgrade evm_version
- Without `via_ir`, get "stack too deep" — cannot disable it
- **Solution: Create standalone minimal harness projects** for Echidna/Medusa/Halmos

### Standalone Harness Pattern
```bash
mkdir -p /tmp/<name>-harness/src && cd /tmp/<name>-harness
cat > foundry.toml << 'EOF'
[profile.default]
src = "src"
out = "out"
solc = "0.8.28"
build_info = true
EOF
# Copy ONLY the math/logic you want to test into src/Harness.sol
# No imports from the heavy project — self-contained
forge build
```

## Echidna

### Property Test Pattern (CRITICAL: no function arguments)
```solidity
contract Harness {
    uint128 internal _x;
    uint128 internal _y;
    function setX(uint128 v) external { _x = v; }
    function setY(uint128 v) external { _y = v; }
    
    function echidna_myProperty() public view returns (bool) {
        // Use _x, _y (set by fuzzer via setters)
        return true;
    }
```
- Property tests MUST have zero arguments or Echidna aborts
- Use uint128 (not uint256) for inputs to avoid harness overflow
- Use `--test-mode property` with `--test-limit 50000-100000`
- If the full project is too heavy, use standalone harness

### Common Echidna command
```bash
echidna src/Harness.sol --contract Harness --test-mode property --test-limit 100000
```

## Medusa

### Config template
See `templates/medusa-config.json`

### Key pitfalls
- `targetContracts` must EXACTLY match the contract name in compiled artifacts
- If "no tests found": check that propertyTesting.enabled=true and testPrefixes match
- Use standalone harness if main project compile is too heavy
- `callSequenceLength: 50` is good default (100 can be slow)

## Halmos

### Setup requirements
- `build_info = true` in foundry.toml (for AST)
- `extra_output = ["storageLayout"]` helpful
- Test functions prefixed with `check_` or `invariant_`

### Timeout handling (CRITICAL)
Halmos times out on multiplication-heavy properties (common in DeFi math).
**Always cross-check timeouts with Z3:**
```python
from z3 import *
s = Solver()
# Model the property with Int (not BitVec for large values)
# Add contract constraints as assumptions
# Check if violation is possible
r = s.check()
# UNSAT = property verified, SAT = potential issue
```

### Known timeout patterns
- Linear interpolation with division: `(a*(end-t) + b*t) / (end-start)`
- mulDiv with large uint128/uint256 values
- Nested division chains

### Bitwuzla solver
- Needs `HALMOS_ALLOW_DOWNLOAD=1` env var on first use
- Not always faster than Z3 for arithmetic-heavy properties
- `--solver-timeout-assertion 120000` (not `--solver-timeout` which is ambiguous)

## Z3 Formal Verification

### Property patterns for DeFi
See `references/z3-property-patterns.md`

### Key rules
- Use `Int` (not `BitVec`) for values > 128 bits — avoids timeout
- Model contract constraints as assumptions (require statements)
- SAT doesn't always mean bug — check if contract has explicit guards
- Always report: "SAT = possible without contract logic, UNSAT = mathematically impossible"

## Slither

### Setup
```bash
export PATH="$HOME/.foundry/bin:$PATH"  # CRITICAL — forge must be in PATH
slither src/ --detect all --json output.json
```

### Triage patterns for mature protocols
- `arbitrary-send-erc20` in flashLoan -> FP (callback must repay)
- `divide-before-multiply` in math libs -> FP if bounded by rounding step
- `incorrect-equality` for magic bytes (CALLBACK_SUCCESS) -> FP (intentional)
- `reentrancy-no-eth` in factory CREATE -> FP (no reentrancy path)
- `uninitialized-local` for uint256 -> FP (defaults to 0, correct)
- `locked-ether` in Log/utility contracts -> FP (by design)

## Mythril
```bash
python3 -m mythril analyze <file.sol> --execution-timeout 30
# For projects with remappings:
python3 -m mythril analyze <file.sol> --solc-json solc_settings.json
```
- Works per-file without full forge build
- Good for libraries and small contracts
- "External Call To User-Supplied Address" on trusted targets = FP

## Semgrep
```bash
# Custom rules
semgrep --config <rules.yaml> src/
# Auto (registry)
semgrep --config auto src/
```
- No compilation needed — works on raw source
- Fast first-pass screening

## Status alat (diverifikasi 21 Des 2026)

- **Aderyn dihentikan.** Repo `Cyfrin/aderyn` berlabel "Retired and no longer maintained.
  Historical source for the Aderyn Solidity static analyzer." (push terakhir 2026-11-17);
  `Cyfrin/vscode-aderyn` dan `aderyn-ci` juga "Retired". Matriks **tidak boleh gagal** karena
  Aderyn tidak ada/error — pakai Slither + Semgrep sebagai lapis statis.
- **Halmos** (`a16z/halmos`, AGPL-3.0, ~1,1k bintang) tetap simbolik utama; `a16z/halmos-cheatcodes`
  untuk cheatcode di properti.
- **Medusa** (`crytic/medusa`, ~504 bintang) paralel, coverage-guided, powered by go-ethereum.
- **Echidna** (`crytic/echidna`) tetap fuzzer properti; **Chimera** (`Recon-Fuzz/chimera`) untuk
  property-based testing lintas Echidna/Medusa.
- Pembanding metode: `devdacian/solidity-fuzzing-comparison` (Foundry vs Echidna vs Medusa).
- Gerbang minimal yang sah: Slither + Semgrep + satu fuzzer (Echidna ATAU Medusa) + Halmos untuk
  properti aritmatika; Mythril/Z3 hanya pelengkap. Semua yang dijalankan dicatat dengan perintahnya.

## Pitfalls
- NEVER report verdict without running ALL applicable tools
- Alat mati bukan bukti: Aderyn berhenti dipelihara — jangan menulis "Aderyn bersih" dari versi lama.
- forge must be in PATH for Slither/Aderyn/Echidna/Medusa
- Heavy projects (via_ir + Osaka): use background build + standalone harness
- Echidna: NO arguments on property tests
- Medusa: targetContracts must match artifact names exactly
- Halmos: build_info=true required, timeout -> Z3 cross-check
- Z3: use Int not BitVec for >128-bit values
- Public RPC rate limits: rotate endpoints, max ~50 calls per endpoint
- Slither JSON format varies: check if results is list or dict with 'detectors' key

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
