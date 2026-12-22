# Aderyn vs Slither Comparison (Verified Data)

## Test: Monetrix (2566 lines, 20 files, Solidity 0.8.28)

### Aderyn v0.6.8 (88 detectors)
```
High: 2
  H-1: Contract locks Ether without withdraw (9 instances)
  H-2: Reentrancy: State change after external call (13 instances)
Low: 15
  L-1: Centralization Risk
  L-2: Costly operations inside loop
  L-3: Empty Block
  L-4: Internal Function Used Only Once
  L-5: Large Numeric Literal
  L-6: Literal Instead of Constant
  L-7: Modifier Invoked Only Once
  L-8: nonReentrant Not First Modifier
  L-9: PUSH0 Opcode
  L-10: Loop Contains require/revert
  L-11: State Change Without Event
  L-12: Unchecked Return
  L-13: Unspecific Solidity Pragma
  L-14: Public Function Not Used Internally
  L-15: Unused State Variable
```

### Slither 0.11.5 (same codebase, 3 detectors)
```
reentrancy-eth: 0 results
reentrancy-no-eth: 0 results
unchecked-transfer: 0 results
```

### Semgrep (27 custom rules, same codebase)
```
53 findings (mostly pattern matches, ~20% true positive)
```

## Key Finding
**Aderyn found 13 reentrancy instances that Slither completely missed.**
Most were mitigated by `nonReentrant` modifier (false positives), but Aderyn's
detection breadth is significantly higher than Slither's for the same code.

## Install (from GitHub releases — cargo install times out)
```bash
curl -sL "https://github.com/Cyfrin/aderyn/releases/download/aderyn-v0.6.8/aderyn-x86_64-unknown-linux-gnu.tar.xz" -o /tmp/aderyn.tar.xz
tar -xf /tmp/aderyn.tar.xz -C /usr/local/bin/
# CRITICAL: binary is in subdirectory, not at top level
cp /usr/local/bin/aderyn-x86_64-unknown-linux-gnu/aderyn /usr/local/bin/aderyn
chmod +x /usr/local/bin/aderyn
aderyn --version  # aderyn 0.6.8
```

## Pitfalls
- Tar extracts to `aderyn-x86_64-unknown-linux-gnu/aderyn` subdirectory
- Must copy binary to PATH manually
- All remapped dependencies must be installed (forge install) or compilation fails
- Report output: `report.md` in project root
