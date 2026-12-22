# Platform Form Fields (HackenProof example)

## Platform Form Fields (HackenProof example)

HackenProof splits the report into these fields. Other platforms are similar:

| Field | What to put |
|-------|-------------|
| **Target** | The specific contract/asset (e.g. "LendingPool") — must be in the program's scope |
| **Category** | Pick from the dropdown — see Category Selection below |
| **Title** | The specific title (see Report Structure) |
| **Vulnerability Details** | Root cause + vulnerable snippet + on-chain verification |
| **Validation Steps** | Exact commands to reproduce (cast calls + forge test command + expected output) |
| **Supporting files / PoC** | Upload the `.sol` PoC file (and REPORT.md if multiple uploads allowed) |

### Category Selection

Platforms have a FIXED category dropdown. Read the user's list and pick the closest match. Common mappings for smart-contract bugs:

| Bug type | Best category (if available) |
|----------|------------------------------|
| Flawed economic/share-price logic | **Business Logic Errors** |
| Missing access control | Broken Access Control / Improper Access Control |
| Reentrancy | Reentrancy |
| Oracle/price feed manipulation | (look for "Price Manipulation" or "Oracle") |
| Arithmetic overflow/underflow | Integer Overflow / Integer Underflow |
| Unchecked return / DoS via revert | DoS with (Unexpected) revert |

**If the platform's list is mostly web/mobile categories** (XSS, CSRF, SSL, etc.) with only a few smart-contract options, **Business Logic Errors** is usually the correct catch-all for DeFi economic flaws. Never pick a web category (e.g. "Token Leakage via Referer") for a smart-contract bug — instant rejection.

**Workflow when the user pastes the category list:** scan for the smart-contract-relevant entries, pick the one matching the bug's *root cause mechanism* (not just the impact), and confirm with one line of reasoning. Don't ask the user to choose — recommend decisively.

