# Cross-Operation Accounting Inconsistency Pattern

**When a cap/limit is enforced across multiple operations (send/allocate/distribute/deallocate), check whether EACH operation's validation accounts for state set by ALL other operations.**

## Pattern: Cap checked per-operation but state tracked per-operation

```solidity
// VULNERABLE: SEND only counts distributed, ignores allocated
function _validateReward(operation, amount) {
    previouslyRewarded = rewards[hash].distributed;  // ← ONLY distributed
    if (operation == ALLOCATE) {
        previouslyRewarded += rewards[hash].allocated;  // ← allocated added ONLY for ALLOCATE
    }
    total = previouslyRewarded + amount;
    require(total <= maxAllowed);  // cap check
}
```

## Exploit trace:
```
Setup: payment = 100, maxRewardBps = 5000 (50%), maxAllowed = 50

TX1: allocate(50) → previouslyRewarded = distributed(0) + allocated(0) = 0
     total = 0 + 50 = 50 ≤ 50 ✅ → allocated = 50

TX2: send(50) → previouslyRewarded = distributed(0) = 0  ← allocated(50) IGNORED!
     total = 0 + 50 = 50 ≤ 50 ✅ → distributed = 50

RESULT: Total rewarded = 100 > cap(50) → CAP BYPASSED 2x
```

## Detection checklist:
```
For any contract with multiple state-modifying operations sharing a cap:
1. List ALL state variables the cap depends on (allocated, distributed, pending, etc.)
2. For EACH operation, check: does the cap validation read ALL state variables?
3. If operation A reads state X but operation B doesn't → potential bypass
4. Verify: can A and B be called independently by the same role?
5. If yes → cap can be exceeded by splitting across operations
```

## Severity calibration:
- **MEDIUM** when: requires trusted role (manager) but bypasses configured security parameter
- **HIGH** when: permissionless or low-privilege caller can bypass
- **NOT valid** when: operations are mutually exclusive by design

## Real example: CashbackRewards (Coinbase Flywheel, Tier 1)
`_validatePaymentReward()` line 325: `previouslyRewardedAmount = distributed` for SEND/DISTRIBUTE, but `distributed + allocated` for ALLOCATE only. Manager can allocate(X) + send(Y) where X+Y > maxAllowed. Fix: always include both `distributed + allocated` in the cap check.

---

# Blockscout API: Fetching Full Verified Source (additional_sources)

Blockscout's `/api/v2/smart-contracts/{address}` returns not just the main source but ALL dependency files in `additional_sources`. This is critical for auditing deployed contracts without a public repo.

```python
import json, urllib.request

def fetch_contract_source(chain_blockscout_base, address):
    """Fetch verified source + all dependencies from Blockscout."""
    url = f"{chain_blockscout_base}/api/v2/smart-contracts/{address}"
    with urllib.request.urlopen(url, timeout=15) as resp:
        d = json.load(resp)
    
    # Main source
    main_src = d.get('source_code', '')
    main_name = d.get('name', 'Unknown')
    
    # All dependency sources (OZ, Solady, project libs)
    additional = d.get('additional_sources', [])
    
    print(f"Main: {main_name} ({len(main_src.splitlines())} lines)")
    print(f"Dependencies: {len(additional)} files")
    
    for dep in additional:
        fp = dep.get('file_path', '')
        src = dep.get('source_code', '')
        print(f"  {fp}: {len(src.splitlines())} lines")
        # Save to disk for analysis
        # with open(f"/tmp/audit/{fp}", 'w') as f: f.write(src)
    
    return d

# Chain endpoints (free, no API key):
# Ethereum: https://eth.blockscout.com
# Base:     https://base.blockscout.com
# Optimism: https://optimism.blockscout.com
# Arbitrum: https://arbitrum.blockscout.com
```

### Proxy → Implementation source:
```python
# For proxies, the response includes implementations[]:
impls = d.get('implementations', [])
for impl in impls:
    impl_addr = impl.get('address_hash')
    impl_name = impl.get('name')
    # Fetch impl source separately
    fetch_contract_source(base_url, impl_addr)
```

### Pitfalls:
- Some chains' Blockscout APIs are unreliable (Sonic returned 404 for all calls in Jul 2026)
- `is_verified` field confirms source matches deployed bytecode
- `compiler_version` tells you the exact solc version
- `proxy_type` field (e.g., `eip1967_oz`) identifies proxy pattern
- Rate limiting: add 1-2s delay between requests for bulk fetching

---

# Z3 Pitfalls for Solidity Proofs

## URem not URemainder
```python
# WRONG: URemainder doesn't exist
progress = URemainder(ts - st, p)  # NameError

# CORRECT:
progress = URem(ts - st, p)
```

## Int vs BitVec for simple proofs
```python
# BitVec with mixed widths causes sort mismatch:
a = BitVec('a', 256)
b = BitVec('b', 16)
a * b  # Z3Exception: sort mismatch (256 vs 16)

# FIX 1: Use same width
b = BitVec('b', 256)

# FIX 2: Use Int for simple arithmetic proofs (faster, no width issues)
a = Int('a')
b = Int('b')
# Int division truncates toward zero (matches Solidity for positive values)
```

## Timeout per property
```python
s = Solver()
s.set('timeout', 5000)  # 5 seconds per check
# Without this, nonlinear division can hang indefinitely
```

## BitVec proofs return 'unknown' on nonlinear division
```python
# BitVec UDiv with large values → 'unknown' (timeout)
# Switch to Int for these:
a = Int('a'); b = Int('b')
s.add(a > 0, b >= 0, b <= 10000)
fee = (a * b) / 10000
s.add(fee > a)
assert s.check() == unsat  # proves fee <= a
```
