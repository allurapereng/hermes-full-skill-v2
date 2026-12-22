# Proof-based bridge / light-client review (Solidity + verifying side)

Use when the in-scope asset is a bridge whose Ethereum side trusts a light client (BEEFY/MMR,
IBC-style headers, attestation sets) rather than a multisig. Phase 13 in SKILL.md is the shallow
version; this is the checklist that finds the bugs auditors keep shipping.

## 0. Before reading code: copy the program's OOS into the ledger

The platform's `focus_area` text (HackenProof) often lists exclusions in prose, not in a scope
field. Read it in chunks — it is long JSON — and paste the exclusions into the target workspace.
Recurring ones on bridge programs:

- "missing `origin` check" on the destination handler (declared informational metadata, authorised
  on the source side by the trust domain)
- adaptor contracts callable by any EOA (`deposit*`, `send*`, residual-sweep) because production
  invokes them atomically inside one message batch
- anything requiring a privileged role / committee / governance key

Auditing one of these wastes a round and produces a report the triager closes as OOS. If the claim
is "I can get a malicious message into the outbound queue", the program usually demands an
end-to-end source-chain PoC (emulator harness), not a contract-level argument — check that before
starting.

## 1. Draw the proof chain, then check each hop binds the next

Typical 4-hop chain (Snowbridge, and the same shape elsewhere):

1. message -> leaf hash (`keccak(abi.encode(message))`)
2. leaves -> commitment root (merkle proof, `processProof`)
3. commitment -> parachain/consensus header **digest item**
4. header -> parachain-heads merkle root -> light-client leaf (MMR) -> signature set

For every hop ask "what stops me from substituting this input?" and quote the line that answers it.

Hop 3 is the classic weak point — check the digest parser is *exact*:

- item kind whitelisted (e.g. `kind == OTHER`, not "any kind")
- data length exactly `1 + 32` bytes, tag byte (version/variant) checked
- remaining bytes compared to the commitment, not a substring of them
- any other accepted kind/engine id cannot smuggle the same bytes

## 2. Quorum arithmetic

- `quorum(n)` must be **2/3 + 1**, and comparisons must be **strictly greater** than the threshold;
  `>=` finalises on exactly 2/3. Integer forms worth recognising: `n - (n-1)/3`, `(2n)/3 + 1`.
  Verify by substitution: n=3 -> 3, n=4 -> 3, n=100 -> 67.
- A "max required signatures" shortcut like `n/3 + 1` is the honest-single-validator bound, not a
  quorum — it is legitimate only where sampling already guarantees at least one honest signer.
- The claimed bitfield must have the right container length, `countSetBits >= quorum`, and all
  padding bits beyond `n` zero. Missing padding validation lets a colluding subset pad the count.

## 3. Signature sampling / Fiat-Shamir binding

Mandatory-signature schemes that sample a subset must derive the sample from data the caller cannot
choose freely:

- seed = hash(domain, commitmentHash, hash(bitfield), set root, set id, set length) — if the seed
  omits the bitfield hash, a prover grinds the bitfield until the sample lands on colluding signers.
- `subsample` must reject `n > countSetBits` and must refuse an index already selected, otherwise
  the loop runs forever or the same signer is counted twice.
- Interactive variant: a ticket keyed by `(submitter, commitmentHash)` with `numRequiredSignatures`
  frozen at submit time, and `proofs.length == ticket.numRequiredSignatures` enforced at finalise.
  Check the ticket is deleted (or nonce-marked) after use.
- Signature recovery must reject malleable signatures (`ECDSA.recover` with v in {27,28} and low-s).

## 4. Validator-set rotation

- New set id must be **strictly greater** than the current next-set id (monotonic); `<=` allows
  replaying an old set.
- The new set root/len must come from a leaf proven against the *new* MMR root in the same payload,
  not from a caller-supplied struct.
- Per-signer usage counters (anti-grinding) must reset for the new set.
- Commitments must be rejected if `blockNumber <= latestVerifiedBlock` (stale replay).

## 5. Authorisation on the destination side

- mint/burn on the wrapped token: `onlyGateway`, gateway address immutable and set in the
  constructor — never a settable role.
- agent/executor pattern: the agent's `invoke`/`delegatecall` entry must be `msg.sender == GATEWAY`,
  and the handler must refuse to drive the agent that custodies bridge funds (explicit
  `origin == <treasuryAgentId>` revert is the fix to look for; its absence is the finding).
- message nonce marked **before** dispatch is fine *only* because a failed proof reverts the whole
  call — confirm there is no `try/catch` swallowing the verification.
- per-command `try/catch` that merely records `success=false` is by design; the message-level gas
  check (`gasleft()*63/64 < required`) must still revert the whole submission, or a submitter can
  starve commands and mark messages dispatched.

## 6. Upgrade path

- implementation must be a contract, and its `codehash` must equal the hash carried in the upgrade
  payload (blocks swapping in arbitrary code).
- initializer called via delegatecall from the new implementation, result checked (`verifyResult`,
  not a bare `delegatecall`).
- proxy storage written through the ERC-1967 slot helper, never a plain state variable.

## 7. Evidence bar

- Proof must cover **both** sides when the program says so: a contract-level weakness that only
  matters with a malicious source-chain message needs the source-side PoC (emulator/parachain test).
- Absence findings ("this check is missing") are Informative on HackenProof unless a concrete loss
  path is shown. Prefer a runnable test that moves value or mints tokens.
- Keep the reading list in the ledger: which hop you verified, which file:line answered it, which
  hops remain unread. "0 findings" without that list is indistinguishable from "not audited".
