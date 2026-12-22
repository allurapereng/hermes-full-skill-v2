# "Documented ≠ Safe" Finding Pattern (HIGH-VALUE)

## "Documented ≠ Safe" Finding Pattern (HIGH-VALUE)

**A behavior documented in code comments is NOT automatically safe.** This is a common judge rejection reason ("it's documented") but the rebuttal is strong when the documented behavior creates a privilege escalation.

### Pattern: Permissionless function bypasses admin security control
```
1. Admin has a security function (e.g., setBlacklist, pause, freeze)
2. A SEPARATE permissionless function undoes that security action
3. The permissionless function documents this ("Paying also clears any blacklist")
4. BUT: the Q&A/scope says "admin is trusted" for the security function
5. "Trusted admin" ≠ "anyone can bypass admin's action"
```

### Real example (Metric OMM, OracleBase.register()):
```solidity
// Admin security control:
function setBlacklist(address account, bool value) external onlyRole(ADMIN_ROLE) { ... }

// Permissionless bypass:
function register(bytes32 feedId, address pool, address factory) external payable {
    require(msg.value >= registrationFee); // 1 wei
    // ...
    if (blacklisted[pool]) {
        blacklisted[pool] = false;  // ← ANYONE clears admin's blacklist
    }
}
```

### Severity calibration:
- **MEDIUM** when: unprivileged party defeats admin emergency response, enables continued exploitation
- **LOW** when: the bypass has limited practical impact (e.g., admin can re-apply faster than attacker can bypass)
- **NOT valid** when: the "bypass" is the INTENDED design (e.g., user unpause after timelock)

### Rebuttal to "it's documented" rejection:
```
1. Documentation describes WHAT happens, not WHETHER it's safe
2. The Q&A explicitly lists blacklist as an admin security control
3. The invariant "no trade on bad oracle" is violated when blacklist is bypassed
4. register() callers are NOT listed as trusted in the Q&A
5. The cost asymmetry (1 wei vs admin gas + time) makes this a griefing vector
```

