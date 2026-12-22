# Pull-oracle input harness (appended-calldata protocols)

Drive a signed-payload oracle library's real core contracts in a local Foundry project, with hand-built signed inputs, so
"what does this signature bind?" is answered by a passing test instead of by prose.

## When it applies

- The data path is "consumer reads an appended payload + signatures out of `msg.data`" (pull oracle). There is no getter to
  mock, and mocking the price bypasses the entire verification path you are auditing.
- You need to know whether the signature binds the feed id, the timestamp, the consuming contract, and/or the chain.

## Assembly recipe

1. **Copy the library's core as-is** into the Foundry project (`src/core`, `src/libs`); delete helper libs that import foreign
   frameworks instead of installing them (e.g. a logger importing `hardhat/console.sol`).
2. **Read two sources, not one**: the parser (which tells you the tail layout and how each field is read — word-aligned loads,
   low-N-bytes casts) and the protocol's own serializer (which gives the authoritative field order and endianness).
3. **One data package per signer**:
   `[feedId/symbol 32B][value 32B][timestamp 6B][valueByteSize 4B][dataPointCount 3B][signature 65B]`
   Numeric fields are big-endian and left-padded; Solidity `bytes6/bytes4/bytes3/bytes2` casts reproduce that padding.
4. **Digest = `keccak256(data package WITHOUT the signature)`** (RedStone hashes the unsigned package in the serializer and
   verifies over the same bytes). Sign with `vm.sign(pk, digest)` and append `r, s, v` — for our purposes the classic
   `v = 27/28` form is what the library accepts.
5. **Tail**: `[packages…][packagesCount 2B][unsignedMetadata N][metaSize 3B][marker 9B]`. The marker is a library constant
   (RedStone: `0x000002ed57011e0000`, 9 bytes, sitting in the low bytes of the last 32-byte word).
6. **Send it as one bytes blob**: `abi.encodePacked(abi.encodeWithSignature("read(bytes32)", FEED), payload)` — `call` and
   `staticcall` take exactly ONE bytes argument, so padding the payload separately is a compile error.
7. Consumer under test: `signer[N]` set, `getAuthorisedSignerIndex` mapping, `getUniqueSignersThreshold() = M`, entry point
   returning the extracted value. Log the returned uint in the happy path — seeing the number you signed come back is the
   proof the harness is wired correctly.

## Control set (mandatory)

| Test | Expected | What it proves |
|---|---|---|
| M-of-N valid signers | value you signed comes back | harness valid — nothing else counts until this passes |
| same signer twice | rejected | uniqueness guard (per-feed bitmap) is real |
| unauthorised signer | rejected | authorisation path is real |
| wrong feed id requested | rejected | feed binding is real |
| tampered value / signature | rejected | value integrity is real |
| same payload → SECOND consumer instance | see result | address binding present or absent |
| `grep -c chainId core/*.sol` | 0 hits expected | chain binding absent at the message level |

**A rejection-only suite proves nothing.** Until the happy path passes, every "rejected = correct" line is an artifact of a
malformed payload, and reporting it as a security property is a false positive with extra steps.

## Traps (each one cost a debugging cycle)

- **Timestamp is in MILLISECONDS.** A seconds value is read as ~1970 and rejected as stale, which looks like a signature
  failure.
- **Never append an empty signature slot.** Packing a placeholder entry makes the declared package count disagree with the
  payload and the parse fails before any signature logic runs.
- **Field order tripwire**: with the wrong order the parser still fails "cleanly" (generic payload error), so verify each
  field against the parser rather than guessing offsets one byte at a time.
- **`staticcall`/`call` take one argument** — wrap with `abi.encodePacked`, not a second argument.
- **Delete foreign-framework helpers** (`hardhat/console.sol`) — do not install the framework to satisfy an unused logger.

## Reading the result

Binding that typically EXISTS: signer set + threshold, feed id, timestamp freshness window (RedStone: ≤3 min stale, ≤1 min
future). Binding that typically DOES NOT: the consuming contract's address and the chain id.

Consequence: cross-contract and cross-chain replay of one signed payload is inherent to the pull model, not a library defect.
It becomes reportable only when an in-scope CONSUMER relies on a binding that does not exist (e.g. reusing one package for
actions on two chains). Finish the harness, then go map the consumers — that is where the paid bug lives.

## Reusable weapon

A working harness for this class is kept at `/root/ILMU/weapons/harness-binding-redstone/` (test file + `foundry.toml` +
usage notes). Copy it and swap the copied `src/core` when auditing another pull-oracle library.
