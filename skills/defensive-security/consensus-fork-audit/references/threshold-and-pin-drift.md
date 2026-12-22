# Two thresholds for one rule — and two revisions for one file

## Why it happens
A fork keeps the old acceptance rule alongside the new engine rule so that historical headers stay valid: header
verification keeps `2f+1` seals while the consensus core moved to `ceil(2*min(qualifiedLen, committeeSize)/3)`.
That is a deliberate choice, so the report is never "these two differ" — it is "the weaker one is still the rule
for blocks at every height, not only the historical range it was kept for".

## Compute both numbers from the repo's own functions
In-package test, because the engine helper is unexported. A `nil` key/state is fine when the helper reads only its
arguments — check the helper body before assuming you need a full fixture.

```go
// consensus/<engine>/core/zz_threshold_report_test.go
package core

import (
	"testing"

	istanbul "github.com/<org>/<repo>/consensus/istanbul"
)

func TestThresholdDivergenceReport(t *testing.T) {
	s := istanbul.NewSealerImpl(nil)
	beda := 0
	for n := 4; n <= 40; n++ {
		f := s.F(0, n, n)
		validatorNeed := 2*f + 1                 // header acceptance
		coreNeed := calcQuorumSize(n, uint64(n)) // engine quorum
		mark := ""
		if validatorNeed != coreNeed {
			mark = "  <-- BERBEDA"
			beda++
		}
		t.Logf("N=%2d F=%2d validator=%2d engine=%2d selisih=%d%s", n, f, validatorNeed, coreNeed, coreNeed-validatorNeed, mark)
	}
	t.Logf("TOTAL berbeda: %d", beda)
}
```

```bash
PATH=/usr/local/go/bin:$PATH go test ./consensus/<engine>/core/ -run TestThresholdDivergenceReport -v
```

The legible result is a table plus a count (e.g. "24 of 37 committee sizes 4..40 differ by one seal"), and a named
value for the size where they agree (the live committee size) as the negative control.

## Interpret before you write
With `N = min(qualifiedLen, committeeSize)`: `2f+1` guarantees an honest member in the intersection of two quorums
only while `N = 3f+1` exactly. The safe size is `q = ceil((N+f+1)/2)`, i.e. the intersection condition `2q - N > f`.
For `N` a multiple of 3 the `2f+1` value is one below the safe value, so a coalition below the engine's 2/3
threshold can produce a header that verifiers accept. For other `N` (e.g. a live committee of 25) the two agree —
say that out loud in the report, it is what keeps the severity honest.

## Call-site exposure (this decides the verdict)
```bash
grep -rn "ValidateHeader(" --include=*.go . | grep -v _test.go
#   blockchain/blockchain.go  -> inside insertChain (NEW blocks)
#   node/cn/handler.go        -> blocks accepted from peers
#   blockchain/headerchain.go -> header sync
#   -> a weak threshold on these is a finding
#   -> if the only caller is a historical-replay helper, it is a hardening note
grep -n "PermissionlessCompatibleBlock" params/config.go   # is the legacy branch still the network's rule?
```

Pinned-revision drift (repeat for every dependency the build pins):
```bash
git -C <dep> fetch -q --depth 1 origin <rev-from-the-build-log-or-Cargo.lock/go.mod>
git -C <dep> diff --stat <rev> HEAD
# .github/dependabot.yml + workflow files only  -> HEAD findings apply to the shipped revision
# crypto/VM/consensus modules differ            -> re-verify the finding at <rev> before quoting it
```

## Report shape that survives triage
- title names the mechanism ("block seal threshold is lower than the consensus quorum"), not "inconsistent quorum"
- both quotients quoted with file:line, plus the one-line justification in the code comment that shows it was
  intentional — then the argument that the exemption is applied chain-wide
- the agreement size as the negative control, and the trigger condition (committee size a multiple of 3, which
  follows the registered validator count / governance) so the triager sees a latent-but-real condition, not FUD
- `PR:H` CVSS (a validator key is needed), Medium ceiling
