# Halmos Pitfalls + Setup Notes

## Test Function Prefix (CRITICAL)

Halmos ONLY runs functions with these prefixes:
- `check_` — symbolic property (proves for ALL inputs)
- `invariant_` — stateful invariant

**NOT supported:**
- `prove_` — IGNORED (looks like it should work but isn't)
- `test_` — IGNORED (that's Foundry's prefix, not Halmos)

```solidity
// ✅ WORKS
function check_cbr_zero_returns_zero(uint256 amount) public pure {
    vm.assume(amount > 0);
    assert((amount * 0) / 1e18 == 0);
}

// ❌ SILENTLY IGNORED
function prove_cbr_zero_returns_zero(uint256 amount) public pure {
    // This will NEVER run under Halmos
}
```

## Timeout Issues

Complex proofs with many `vm.assume()` constraints can timeout (>120s). Fixes:
- Simplify assumptions (fewer constraints = faster solving)
- Use `--solver-timeout-assertion 30000` (30s per assertion)
- Break complex properties into smaller checks
- Use `--solver z3` explicitly (default may not be optimal)

## Run Command

```bash
halmos --contract MyContract --solver z3 --solver-timeout-assertion 10000
```

## vm.expectRevert() NOT Supported

Workaround: call function then `assert(false)`. If "all paths reverted" = property proven.

## Best Use Cases

- Arithmetic invariants (conservation laws, bounds)
- Access control proofs (only role X can call Y)
- Rounding direction verification
- Monotonicity (value only increases/decreases)

## Worst Use Cases (timeout or unsupported)

- Complex multi-contract interactions
- Loops with dynamic bounds
- External calls / state-dependent reverts
- Anything needing `vm.prank` / `vm.deal` (limited support)
