## 4e. Thresholds computed twice, revisions pinned twice

The same rule is often implemented twice — block-seal quorum in the validator vs the engine's commit quorum, committee size vs qualified-validator count. Legacy branches are kept on purpose ("preserve historical validity"), so the question is not *whether* they differ but *from which height the weaker one is reachable*.

- Compute BOTH from the repo's own functions in a throwaway in-package test (unexported helper; a `nil` key is fine when it reads only its arguments). Never re-derive the formula by hand.
- Decide exposure by call site: `grep -rn "<Validator>(" --include=*.go . | grep -v _test.go` — new block import, peer-supplied blocks and header sync mean a finding; a historical-replay helper alone means a hardening note. Read the fork switch to confirm the legacy branch is still the network's rule.
- Give the size where both agree (the deployed committee) as the negative control; `PR:H`, Medium ceiling.
- **Pinned revisions:** `git -C <dep> fetch -q --depth 1 origin <rev> && git -C <dep> diff --stat <rev> HEAD` — only `.github/*`/lockfiles differing means HEAD findings hold for the shipped code; crypto/VM modules differing means re-check at the pinned rev.

Recipe, divergence arithmetic and call-site list: `references/threshold-and-pin-drift.md`.

