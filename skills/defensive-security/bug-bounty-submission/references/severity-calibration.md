## Severity Calibration

Map the bug to severity using *exploitability conditions*, not just impact:

| Severity | Criteria |
|----------|----------|
| **CRITICAL** | Exploitable NOW on live contracts, direct fund loss, no special conditions, permissionless |
| **HIGH** | Direct fund loss BUT requires specific conditions (new deployment, specific state, timing) |
| **MEDIUM** | Potential loss requiring multiple conditions, or limited/partial loss |
| **LOW** | Minor impact, edge case, best-practice violation with no direct loss |
| **INFO** | No impact, informational, gas optimization |

**The key question: "Can this be exploited on the deployed contract RIGHT NOW, without special preconditions?"**
- Yes → CRITICAL
- No, but the code is definitely vulnerable under reachable conditions → HIGH
- Requires contrived conditions → MEDIUM or below

Example from session: an ERC4626 inflation attack where the protection was removed but live pools already had non-zero `totalSupply` (so not exploitable on existing pools, only on fresh deployments) = **HIGH, not CRITICAL**. The triager would downgrade a CRITICAL claim here.

