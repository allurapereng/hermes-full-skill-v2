# Aderyn (Cyfrin) — Setup + Usage + Comparison

## Install (pre-built binary — cargo install times out)

```bash
curl -sL "https://github.com/Cyfrin/aderyn/releases/download/aderyn-v0.6.8/aderyn-x86_64-unknown-linux-gnu.tar.xz" -o /tmp/aderyn.tar.xz
tar -xf /tmp/aderyn.tar.xz -C /tmp/
cp /tmp/aderyn-x86_64-unknown-linux-gnu/aderyn /usr/local/bin/aderyn
chmod +x /usr/local/bin/aderyn
aderyn --version  # aderyn 0.6.8
```

**Pitfall:** The tarball extracts to a subdirectory (`aderyn-x86_64-unknown-linux-gnu/aderyn`), NOT directly to the target path. Don't `tar -xf ... -C /usr/local/bin/` expecting the binary at `/usr/local/bin/aderyn`.

## Run

```bash
cd /path/to/foundry-project  # must have foundry.toml + compilable source
aderyn .                     # outputs report.md in project root
```

Auto-excludes `lib/`, `test/`, `script/` directories.

## Aderyn vs Slither (verified on Monetrix, 2026-07-30)

| Metric | Aderyn | Slither |
|--------|--------|---------|
| Detectors | 88 | ~30 (used 7) |
| HIGH findings | 2 | 0 |
| LOW findings | 15 | 0 |
| Reentrancy detection | 13 instances found | 0 (even with reentrancy-eth detector) |
| Locked Ether detection | 9 instances found | Not checked |
| Speed | ~10s | ~5s |

**Key finding:** Aderyn caught "Reentrancy: State change after external call" in 13 places that Slither's `reentrancy-eth` and `reentrancy-no-eth` detectors completely missed. The difference: Aderyn flags ANY state change after ANY external call (broader pattern), while Slither only flags specific reentrancy patterns.

**Use BOTH tools** — they complement each other. Aderyn is broader, Slither is more precise on specific patterns.

## Limitations

- **Requires compilable Foundry project** — correct remappings + all dependencies installed via `forge install`
- Blockscout-extracted source often lacks proper project structure → Aderyn fails with "Source not found" errors
- Fix: set up proper Foundry project, install OZ/Solmate/etc via `forge install`, create correct `remappings.txt`
- Does NOT check for `nonReentrant` modifier context → flags reentrancy patterns that are actually mitigated (false positives)
- No cross-contract analysis (single-file scope per detector)

## Pipeline Position

Insert as step 3 (after Slither, before Medusa):
```
1. Semgrep (seconds) → quick pattern match
2. Slither (minutes) → built-in detectors
3. Aderyn (minutes) → 88 detectors, catches Slither misses  ← NEW
4. Medusa (minutes) → fuzz
5. Echidna (minutes) → cross-validate
```
