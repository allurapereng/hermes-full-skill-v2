# Verifier hop checks, escrow authority, Cadence rules, conversion math

## 1. Light-client proof chain (BEEFY/MMR style)

Order of verification: commitment in the parachain header **digest** → header merkle leaf → parachain
heads root → MMR leaf → MMR root stored by the light client.

- digest match pins **kind**, **exact length** and a **version tag** (`kind == OTHER`, `len == 33`,
  `data[0] == 0x00/0x01`). Payload-only comparison lets another digest item carry the commitment.
- SCALE encoding of the header rejects out-of-range numbers (`checkedEncodeCompactU32`) and an unknown
  digest `kind` reverts instead of being skipped. A header that re-encodes differently than the chain
  encodes it is a verification bypass on its own.
- quorum = `n - (n-1)/3`, compared with **`>`** (strictly more than two thirds).
- required-signature floors: `min(configured_min + log2(n) + 1 + 2*log2(usage+1), n/3 + 1)` — verify the
  cap term exists, otherwise a large validator set never reaches the sampled count.
- sub-sampling seed must bind commitment hash, **hash of the claimed bitfield**, validator-set root,
  set id and length. Omitting the bitfield hash lets the prover choose who gets checked.
- `proofs.length` must equal the seed-derived count; each verified index is `unset` so one validator
  cannot fill two slots.
- interactive tickets: id = `keccak(account, commitmentHash)`, bitfield hash compared with the stored
  one at finalisation, ticket deleted after use, stale commitments rejected by
  `blockNumber > latestBeefyBlock`.
- rotation: new set id must strictly increase (`leaf.nextAuthoritySetID > current.id`) *and* the MMR
  leaf must prove against the newly committed root; per-validator usage counters reset for the new set.

## 2. Escrow, mint, upgrade authority

- wrapped token: `mint`/`burn` behind `onlyGateway`, gateway immutable from the constructor.
- custody agent: `invoke` reverts unless `msg.sender == GATEWAY`; the command dispatcher rejects
  arbitrary-call commands whose `origin` is the fund-custody agent.
- message dispatch: per-command `try/catch` may mark `success=false` without reverting the message, but
  an insufficient forwarded gas **must** revert the whole submission — otherwise a message silently
  half-executes.
- upgrade: `impl.isContract()` + `impl.codehash == proposedCodeHash` before writing the ERC1967 slot;
  initializer via delegatecall with verified return data.
- permit: domain separator includes `chainid` and `address(this)`; nonce incremented before recovery
  (the revert undoes it); high-S rejected.

## 3. Cadence resource and entitlement rules

- escrow entry points (`lock*`, `unlock*`, `initialize*`) are `access(account)`.
- a locker/vault implementing `FungibleToken.Provider` gates `withdraw` behind
  `access(FungibleToken.Withdraw)`; that entitlement is never published as a public capability.
  Grep every `auth(<Entitlement>)` and attribute each one (caller's fee provider vs escrow).
- reference-borrow helpers for storage stay `access(self)`.
- resource duplication/construction/destruction is the Critical class: look for creation of a resource
  the bridge should mint, and for `destroy` paths that release escrow accounting without moving assets.
- fee wrappers: each filter is checked **and marked** before forwarding; the inner provider borrow must
  not be force-unwrapped on a path where the capability can be revoked mid-flow without a revert.

## 4. Fixed-point ↔ integer conversion

- Cadence `UFix64` = 8 decimals, ERC20 = integer with arbitrary `decimals`. Both directions truncate
  **down**; rounding up mints value out of escrow.
- truncate the EVM amount to the Cadence precision **before** escrowing it (`castERC20AmountToCadencePrecision`
  pattern), so locked == mintable and no sub-precision dust is stranded.
- top end: assert scaled integer part `<= UFix64.max`, and at exactly `UFix64.max` require the fractional
  part `< 0.09551616`.
- exponent rules: `decimals < 8` → fractional scaled by `10^decimals`, fraction multiplier 1;
  `decimals > 8` → 8-decimal fraction shifted by `10^(decimals-8)`. Reversing them is a silent 10^x error.
- overflow note to check rather than assume: `UFix64.max * 10^18 ≈ 1.8e37` sits well inside uint256, so
  the realistic failure is truncation and wrong exponent, not overflow.

## 5. Out-of-scope traps in bridge programs

- "`message.origin` is informational metadata, not an authorisation input" — a missing origin check on a
  verifier only BridgeHub can feed is excluded by policy.
- asset adaptors invoked atomically inside one message batch: "any EOA can call deposit/send/sweep" is
  excluded because production never pre-funds them across transactions.
- PoCs must use the project's contracts and standards-compliant tokens; a lying ERC20/721 or a
  re-implementation in a fresh repo is rejected, not triaged.
- source-chain claims need a source-chain emulator PoC; destination-side code alone cannot prove that a
  malicious message can enter the outbound queue.
