# 2. Get the fork delta in minutes (do not read 1,000 files)

## 2. Get the fork delta in minutes (do not read 1,000 files)

```bash
git clone --depth 1 <target-repo> target && git -C target rev-parse HEAD
# upstream at the matching era, e.g. the geth tag the fork says it is based on
git clone --depth 1 --branch v1.10.26 https://github.com/ethereum/go-ethereum geth-up
diff -rq geth-up/consensus target/consensus | head -30     # modified + fork-only files
diff -rq geth-up/params   target/params   | head
```

The `Only in target/...` lines are the attack surface: that is where the fork's own logic
lives. Read the fork-only directories first (consensus contract clients, hardfork
instructions, ctypes), then the modified core files.

For a Cosmos-style chain, run the same check on the module tree before reading code:
`ls x/<mod>/keeper/`. If a module holds only `types/`, `*.pb.go` and `grpc_query` converters,
the keeper logic lives in the replaced SDK fork — grep `go.mod` for the `replace` line and
confirm. Findings there are **outside the repo-scope asset**, so close that class in the ledger
("core logic in the SDK fork, not scope") instead of auditing vendored code and shipping a
report the triager rejects on scope. The in-scope surface of such a repo is its own added
modules (token issuance, ante decorators, DAO hooks, app wiring) — audit those hard.

`diff -rq` on `core/` or `eth/` returns a hundred "differ" lines that are mostly upstream
version drift — do not read them. Keep only `Only in target` for new code, and grep the
target for fork-specific identifiers (`systemContract`, `hardfork/`, `ContractClient`,
`<forkname>Block`) to find the modified ones that matter.

Keep the clone and its upstream under `targets/<slug>/recon/` and exclude that path from any
workspace archive. A `tar` of `targets/` that includes the cloned repos reaches gigabytes and
dies on a timeout; the irreplaceable bytes are `forms/`, `queue/`, `tools/`, `creds/`,
`targets/*/findings/` and each `scope.md` — a repo re-clones in seconds. Back up that subset,
not the tree.

