## Large-Repo Compile Timeout Workaround

**When `forge build` / `slither` timeout (>3 min) on repos with `via_ir = true` + new EVM versions (osaka/prague) + solc ≥0.8.30:**

Confirmed on: Morpho Midnight (solc 0.8.34, evm_version=osaka, via_ir=true), Morpho Vault V2 (solc 0.8.28, via_ir=true).

Fallback pipeline (no compilation needed):
```
1. Semgrep (seconds, no compile): semgrep --config <rules> src/
2. Custom Python regex scanner: pattern-match without compilation
3. Manual line-by-line: read core contracts directly, skip interfaces/mocks
4. Targeted slither (single file): slither src/SpecificFile.sol --detect reentrancy-eth,arbitrary-send-eth
   (fewer deps, may compile without full project)
```

**Priority order for multi-repo bounties:** newest code (least audited) > core logic > periphery > interfaces/mocks. Clone ALL repos with `--depth 1`, count lines per contract, then focus reading on the highest-value targets first.

