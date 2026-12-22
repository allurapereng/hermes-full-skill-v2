# 4b. Standalone node repo: baseline, decoders, live node
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## 4b. Standalone node repo: baseline, decoders, live node


When there is no upstream to diff, order beats breadth. Take a green baseline first so a red
later is signal instead of noise:

```bash
go test ./tx/... ./runtime/... ./builtin/... ./consensus/...   # baseline, note the ok times
go build -o /tmp/node ./cmd/<binary>
```

Then read in this order, and stop at the first real invariant break:

1. **tx model & signatures** — signature length checks before every `recover`, delegation
   signatures bound to the origin (hash over `signingHash ‖ origin`), low-S enforcement, and
   whether the tx id changes with `s` (if it does not, malleability is not a duplication path).
2. **header validation** — timestamp/interval, gasLimit vs parent (`IsValid` + bound divisor),
   exact `parent.TotalScore + score == header.TotalScore()`, VRF chain links, base fee equality.
3. **gas/energy payer order** — who is charged, and whether every refund returns to the same
   payer that was debited; a refund to a different account is a mint.
4. **native contracts** — stake/credit/reward accounting: is the credit path fully guarded
   (`used = plan - credit`, clamped at 0) and is the queued stake still locked while it counts
   toward a quorum?
5. **finality** — quorum must be **strictly** `> 2/3`; `>=` lets exactly 2/3 finalize.
6. **trie/encoding** — usually no proof API at all in a self-written trie, so the risk is
   length checks in key/compact encoding, not proof forgery.

Fuzz the decoders before hand-reading them — it is minutes for millions of inputs:

```bash
go test -run=XXX -fuzz=FuzzTransactionDecoding -fuzztime=90s ./tx/
go test -run=XXX -fuzz=FuzzBlockDecoding       -fuzztime=90s ./block/
```

Read the exec count from the **final** `elapsed: 1m30s` line; mid-run snapshots undercount by
millions. A new file under `testdata/fuzz/` is the only thing that counts as a crash signal —
no new artefact means nothing was found, and that is the honest wording.

Live-node evidence is worth having even when the unit level is clean (many programs accept
DoS): build the binary and probe the RPC surface. Recipe, probes, kill discipline and the
**full replay** mode: `references/live-node-evidence.md`.

Two modes, different evidence:

- **RPC-only** (`--max-peers 0`): API up at genesis in seconds; probes input limits. Says nothing
  about consensus correctness.
- **Full replay** (peers on, default 25): the node re-validates every historical block, so reaching
  the fork block of a real network is itself the proof that the upgrade/fork-transition code was
  exercised on production data. Read the network's fork table (e.g. `thor/fork_config.go`: named
  network genesis id -> `{GALACTICA, HAYABUSA, ...}` block numbers), then quote a field that only
  exists after the fork as the milestone marker. Name the field exactly as the node's API returns it:
  VeChainThor exposes **`baseFeePerGas`** (hex, e.g. `0x9184e72a000` = `InitialBaseFee` 1e13) and has
  **no** `baseFee` key at all — reading the wrong key returns `None` for every block and looks like
  "the fork never activated" when the replay is in fact correct. Confirm with a before/after pair
  (block `fork-1` has no base fee, block `fork+1` has it). Sync is resumable: a killed process restarts
  from the last persisted block, not genesis — always print the current height before relaunching so
  the report does not claim a fresh replay.

