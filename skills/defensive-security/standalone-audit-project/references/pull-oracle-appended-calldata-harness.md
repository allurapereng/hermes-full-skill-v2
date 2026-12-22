# Pull-Oracle / Appended-Calldata Harness

## Pull-Oracle / Appended-Calldata Harness

Some oracle and protocol libraries cannot be driven by a normal `view` call: the consumer reads a **signed payload
appended to `msg.data`** (RedStone-style pull oracles). Mock the price and you test nothing — the point of the harness is
to answer "what does the signature actually bind?" with a test instead of a reading.

Recipe (details + field layout: `references/pull-oracle-payload-harness.md`):

1. Copy the library's own `core/` into the standalone project — do not reimplement the verifier.
2. Read BOTH the parser (tail layout) and the project's own serializer (field order); never trust memory for offsets.
3. Build one data package per signer: `[feedId 32B][value 32B][timestamp 6B][valueByteSize 4B][count 3B][sig 65B]`, then the
   tail `[packagesCount 2B][metadata][metaSize 3B][marker 9B]`.
4. Digest = `keccak256(dataPackage WITHOUT signature)`; sign with `vm.sign`, call
   `target.staticcall(abi.encodePacked(realCallData, payload))`.
5. Consumer under test keeps `signer[N]` + `getUniqueSignersThreshold() = M`, and its entry point logs the returned value.

Controls (mandatory): duplicate signer · unauthorised signer · wrong feed requested · tampered value · stale timestamp ·
and the two binding probes — **same payload to a SECOND consumer instance** (address binding) and `chainId` grep in `core/`
(chain binding). Verdict shape: binding = signer set + feed id + timestamp window; absence of address/chain binding means
cross-contract/cross-chain replay is by design, and it is only reportable when an in-scope CONSUMER assumes a binding that
does not exist.

Traps that cost a cycle each: timestamp is **milliseconds** (seconds decodes as "too old"); **empty signature slots must be
skipped, not appended**; the append marker is the library's own constant; helper libs importing a foreign framework
(`hardhat/console.sol`) get deleted, not installed. And the discipline rule: **a suite that only rejects proves nothing** —
the happy path (your signed value coming back) must pass first, or every "rejected" line is just a malformed payload.

