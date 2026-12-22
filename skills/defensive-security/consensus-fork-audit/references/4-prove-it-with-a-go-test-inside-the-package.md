# 4. Prove it with a Go test inside the package

## 4. Prove it with a Go test inside the package

Never ship a consensus finding as prose. Build a test in the package that can reach the
unexported internals (`verifySealPoS`, `snapshot`, `Finalize`, `distributeIncoming`):

```bash
export PATH=/usr/local/go/bin:$PATH GOTOOLCHAIN=local GOFLAGS=-mod=mod
go build ./consensus/clique/ && go test -count=1 -run 'TestPOC_' -v ./consensus/clique/
```

If `go test` refuses with `go.mod requires go >= X (running go Y; GOTOOLCHAIN=local)`, install the
required toolchain **side by side** rather than replacing the pinned one other projects depend on:

```bash
curl -sL -o /tmp/goN.tgz https://go.dev/dl/go<N>.linux-amd64.tar.gz
rm -rf /usr/local/go<N> && mkdir -p /usr/local/go<N> \
  && tar -C /usr/local/go<N> --strip-components=1 -xzf /tmp/goN.tgz
PATH=/usr/local/go<N>/bin:$PATH GOTOOLCHAIN=local go test ./...
```

Pick the exact version from `https://go.dev/dl/?mode=json` (the repo's `go 1.x.y` line is a floor,
not the only accepted value). A toolchain mismatch is a setup issue, never a finding.

Full harness recipe (snapshot setup, signing a header, stubbing the contract client without
an import cycle, the exact panic that hits a hand-built snapshot, control cases):
`references/go-consensus-poc-harness.md`.

Rules that make the harness count as evidence:

- one positive case + one **negative control of the same class** (unknown signer rejected, real
  validator balance untouched) — a test that only shows the happy path proves nothing
- `-count=1` on every run; plain `go test` reports `(cached)` and is not a run
- three runs, log saved to the target's `findings/POC-3x-*.txt`
- the finding itself must be provable from the unit harness; a live node (§4b) only corroborates or
  supplies DoS evidence, never substitutes for a test that shows the broken invariant
- for a crash class, assert the panic (`defer recover()`) and quote the runtime message — `index out of range [-1]` on a block-import path is the finding; "it did not crash" is not

> Dipindah ke `references/4b-standalone-node-repo-baseline-decoders-live-n.md` — detail topik ini tidak lagi memakan konteks tiap muat.

