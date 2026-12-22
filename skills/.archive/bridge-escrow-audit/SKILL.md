---
name: bridge-escrow-audit
description: "Use when auditing a cross-chain bridge or light client."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [bridge, light-client, beefy, mmr, cadence, escrow, audit]
    related_skills: [consensus-fork-audit, audit-finding-patterns, report-writing]
---
# Bridge & Light-Client Audit

## When to Use

The asset is a cross-chain bridge: the verifier on one chain for another chain's consensus
(BEEFY/MMR, header-and-digest proofs), the contracts that escrow and mint bridged assets, or a
Cadence/Flow-style bridge with resource and entitlement semantics. Also use it when a program's
scope is "bridge only" and the reward is capped per sub-target.

Goal: name the broken binding (which hop of the proof chain, or which authority over escrow), prove
it on the project's own harness, and never spend an hour on a class the program already excluded.

## 1. Price the target before reading code

Pull the program JSON (see `consensus-fork-audit` §1) and read `focus_area` in full:

- which severities actually pay (bridge programs often pay **Critical only**);
- the per-sub-target cap (a $10k program can cap its bridge asset at $5k);
- the exclusion paragraphs, copied verbatim into the ledger as do-not-report lines;
- the required PoC harness (`flow-emulator`, `xcm-emulator`, unmodified deploy). A unit test in your
own repo does not satisfy it.

## 2. Map the proof chain, then check the binding at each hop

An inbound message is only as strong as its weakest hop: digest → parachain-head merkle root → MMR
leaf → MMR root held by the light client. For every hop ask "what exactly is compared, and can an
attacker choose it?". The concrete checks (digest kind+length+version tag, strict >2/3 quorum,
sub-sampling seed that must bind the bitfield hash, per-validator unset, ticket lifecycle,
monotonic validator-set rotation) are in `references/verification-and-cadence.md` §1.

## 3. Authority over funds

- wrapped-token `mint`/`burn` = gateway only, with the gateway set immutably in the constructor;
- the agent/executor holding escrow accepts calls only from the gateway, and the dispatcher refuses to
  drive the fund-custody agent through an arbitrary-call command;
- upgrades require a contract implementation **and** a matching proposed codehash before the proxy
  slot is written; the initializer's return data is verified;
- permit-style approvals bind `block.chainid` **and** `address(this)`, bump the nonce before recovery,
  and use an ECDSA library that rejects high-S.

## 4. Escrow accounting and conversion

The exploitable class on bridges is a mismatch between what is locked and what is minted/withdrawn,
not a missing `require`. Check that both directions truncate **down**, that the EVM-side amount is
truncated to the Cadence-representable precision **before** escrow, and that the fractional scaling
exponent flips correctly around 8 decimals. Full rules: `references/verification-and-cadence.md` §3-4.

## 5. Verdict rules

- one ledger file per target under `targets/<slug>/findings/`, listing files+lines read, guards proven,
  hypotheses killed with the reason, and the classes not exercised;
- a guard that holds is a **negative result** worth writing down — "escrow withdraw is access(account)"
  is evidence of coverage, not filler;
- never convert "I did not find it" into "the code is safe": state the remaining surface
  (source-chain emulator run, NFT metadata path, admin/pause interplay).

## Pitfalls

- Matching only the 32-byte payload of a digest item is not a binding: the same 32 bytes appear under
  other `kind`s. Require `kind`, exact `data.length`, and the version tag.
- A quorum computed as `>= 2/3` finalises with zero margin; the comparator must be `>`.
- A sub-sampling seed that omits the claimed-bitfield hash lets the prover pick which validators are
  verified; always check the seed input list, not just that sampling exists.
- `proofs.length == required` is necessary but not sufficient: without `unset` on each index the same
  validator satisfies two slots.
- Public capabilities: grep every `auth(<Entitlement>)` in a Cadence repo and prove each belongs to the
  caller's own fee provider. An escrow locker entitled for `FungibleToken.Withdraw` and published as a
  capability is a total loss.
- Fee wrappers must check **and mark** each filter in the same call path; marking after a successful
  inner call allows repeated draws up to the cap.
- Programs pre-write exclusions for the obvious-looking findings (informational `origin` metadata,
  EOA-callable adaptors, malicious tokens, DoS). Submitting one of those burns trust and points.
- When the destination-side contract is your only evidence, you cannot claim a source-chain message
  injection: that claim needs an end-to-end PoC on the source chain's emulator.

## Support files

- `references/verification-and-cadence.md` — hop-by-hop verifier checks, escrow/mint authority, Cadence
  resource/entitlement rules, fixed-point ↔ integer conversion, and bridge-specific out-of-scope traps.

## Verifikasi

- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

