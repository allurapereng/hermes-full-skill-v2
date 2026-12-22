# 3. The invariants that actually break in a consensus fork

## 3. The invariants that actually break in a consensus fork

For every value transfer the fork adds (block reward, fee distribution, slashing, treasury
sweep), ask: **is the recipient/amount taken from a header field the block producer writes,
and is that field cryptographically bound to the seal?**

Stock Clique never verifies `header.Coinbase` against the recovered signer, because stock
Clique pays nothing. The moment a fork pays from `header.Coinbase` (or `MixDigest`, or an
extra field), that inherited non-check becomes a payout-redirection bug. This generalises to
the whole checklist:

- payout address/amount derived from a producer-controlled field instead of the recovered signer
- **block-supplied system transactions**: the verify path compares `signer.Hash(tx)` (the *unsigned* signing hash) and never recovers `types.Sender`, while the executed message takes `From` from `header.Coinbase` — so the sealer chooses the `msg.sender` the system contracts see, with no key for it
- a producer-controlled address used as `msg.From` also consumes that account's nonce (`state.GetNonce(msg.From()` is bumped by the EVM) — nonce griefing against any address the sealer names, no key required
- field written in `Prepare()` but never compared in `verifySeal*` / `verifyCascadingFields`
- verification disabled after a hardfork (`if !config.IsX(...) { check }` — the check is gone forever)
- one-shot mutation of a cached snapshot keyed on `number == ForkBlock+1` (parsed from extraData, not from state)
- contract call error treated as success (`err != nil` → return nil / default value)
- state-transition dispatcher that discards the wrapped operation's result (`let _ = apply(...)` then `return true`) while the operation mutates state *before* its own validation — the failing transition still commits, so a timelock/deposit/refund fires early and block accounting reports it applied; audit the dispatcher that loops over tx types, not only the operation bodies
- discarded error feeding a consensus-critical input (`x, _ := ethAPI.Get...`, `x, _ := selectValidators(...)`) — trace whether the failure path panics on every node instead of returning a rejected block
- derived slice indexed without a bounds check (`binarySearch` returns -1 for an empty set, then `slice[index]`)
- hardfork storage surgery writing slots without validating the prior value
- checkpoint signer list compared against `snap.Signers()` but not against `snap.Validators`

Write the invariant as one sentence first ("the payout address must equal the seal signer"),
then hunt for the path that violates it. If you cannot state the invariant, you are reading
code, not auditing it.

