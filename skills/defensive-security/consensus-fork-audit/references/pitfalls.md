# Pitfalls
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## Pitfalls


- A long replay belongs under a process manager with a memory ceiling: the node's default trie cache
  is gigabytes, so on a shared host `--cache 4096` plus chain state can be OOM-killed mid-sync. Run it
  as `pm2 start <node> --max-memory-restart 9G -- --cache 1024 …`, then verify with a fresh height read
  that it is still progressing — a PM2 row saying `online` is not evidence that sync advanced.
- `open main database … resource temporarily unavailable` means a previous node still holds the data
  dir, not corruption. Kill the **child** binary (the wrapper shell's PID does not own the lock;
  `ps -eo pid,ppid,args | grep "[<node>] --network"`), wait a few seconds, then restart. Never `pkill -f`.
- `--network devnet` is parsed as a *path to a genesis file* on VeChainThor; only named networks
  (`mainnet|main|testnet|test`) start a node. For an RPC-surface test, `--network testnet --max-peers 0`
  brings the API up at genesis in seconds.
- The default `--verbosity 3` log grows fast during replay; read milestones with
  `grep -aiE "imported blocks|fork|upgrade"` on the PM2 out-log rather than tailing raw progress lines.
- A VeChainThor node serves only its own REST API; `cast call`/`cast code` hit the docs page and fail
  with a deserialization error. Use REST (`/accounts/...`, `/blocks/<n>`) unless the node was started
  with EVM JSON-RPC enabled — a failing `cast` here is the wrong client, not a broken node.
- `--network devnet` is parsed as a path to a genesis file; only named networks start a node. For a
  full replay, verify the genesis id (`/blocks/0` -> `id`) matches the network's fork-table key before
  trusting that the fork block numbers apply.

- `go vet <the-new-test-file.go>` says `undefined: <Type>` for package siblings — it compiles that
  file alone. Ignore it and run `go test ./pkg/`; chasing it wastes a cycle.
- A hand-built snapshot with only `Signers` populated panics `integer divide by zero` in
  `Snapshot.inturn()` on post-fork chains: the branch indexes `s.Validators`. Set both.
- The gomock mock package imports the package under test, so an in-package test cannot import it
  (import cycle). Stub the interface by embedding it in a struct and overriding the one method used.
- Reading a fork's `Finalize()` twice matters: the mining path (`FinalizeAndAssemble`, `mining=true`)
  uses the local validator address, while the import path (`Finalize`, `mining=false`) uses the header
  field. Only the import path is consensus-critical — quote that one.
- A header field that looks unvalidated in `verifyHeader` may be re-derived and compared later in
  `Finalize`. Trace VerifyHeader → snapshot.apply → Finalize → state root before writing it up;
  otherwise a forged-extraData "finding" dies on one comparison (`errMismatchingConsensusExtraData`).
- Hardfork block numbers come from the chain's own genesis (e.g. a `mainnet/genesis.json` in the
  node repo), not from the code defaults. Compare that number with the live block height before
  claiming a one-shot fork-block bug is still exploitable.
- `types.Signer.Hash(tx)` excludes `v,r,s` — it is the signing hash, not the sender. A check written
  as `bytes.Equal(signer.Hash(actualTx), signer.Hash(expectedTx))` binds the payload only; two
  transactions with identical fields and different keys pass it. Any "we verify the transaction"
  path must additionally recover `types.Sender` and compare it with the executed `msg.From`.
- A helper whose name says `isX()` can `return !x` and still be harmless in its only caller — check
  every call site before writing it up. An inverted return used solely to shift a timestamp by two
  seconds is a naming bug, not a finding.
- The repository's own test suite can encode the opposite of what a test name suggests: a case named
  `*_error` may assert that the second registration *succeeds*. Run the package tests and read the
  assertion body before reporting a guard as dead — a guard that never fires on a tested path is a
  hypothesis, not a finding, and shipping it burns the program's trust.
- An unguarded `Add`/`Sub` that accepts a negative amount is only a finding once a caller can supply
  one. Native calls decode ABI `uint256` and refunds are computed from non-negative products, so the
  missing guard is reachable zero times — log it as an observation, never as a report.
- Arithmetic that overflows only after a privileged actor moves a parameter for tens of thousands of
  blocks (gas limit raised `1/1024` per block by the proposer set) is OOS: quote the threshold and the
  block count in the ledger as an observation, and spend the remaining time elsewhere.
- Check what a `uint64` underflow does downstream before reporting it. `x = 0 - 1` inside a helper
  that only compares `x >= max` collapses to "no work" instead of a bad state, and the precondition
  that would reach it is usually impossible — that is a non-finding.

