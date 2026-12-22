# 6. Deployed-vs-Repo Selector Diff (CRITICAL)

## 6. Deployed-vs-Repo Selector Diff (CRITICAL)

**GitHub repo may NOT match deployed bytecode.** Always cross-reference selectors before auditing.

```bash
# Deployed selectors (from bytecode dispatcher pattern: 8063XXXXXXXX14)
CODE=$(cast code $ADDR --rpc-url $RPC)
echo "$CODE" | grep -oP '(?<=8063)[0-9a-f]{8}(?=14)' | sort -u > deployed.txt

# Local build selectors
forge inspect ContractName methodIdentifiers | grep -oP '[0-9a-f]{8}' | sort -u > local.txt

# Diff: extra in deployed = NEWER than repo; missing = OLDER
comm -23 deployed.txt local.txt  # in deployed but not local
comm -13 deployed.txt local.txt  # in local but not deployed
```

**Confirmed case:** Coinbase SpendPermissionManager — GitHub had 10 functions, deployed had 22 (12 new: spendWithWithdraw, approveBatchWithSignature, approveWithRevoke, etc.). Auditing the repo alone misses 55% of the attack surface.

**Action:** When deployed has extra selectors, pull verified source from Blockscout and audit THAT, not the repo.

### 6d. Which commit is live — bracketing the deployment, and the undeployed-fix class

A repo checkout is a *range*, not the deployed artifact. Pin it before auditing:

```bash
# deployment artifacts record the commit that was deployed (name varies by repo)
jq '.. | .DeployCommitId? // .deployCommitId? // empty' deployment/*deployment.json 2>/dev/null
# full verified source without an explorer key (WAF-blocked explorers still choke plain curl):
#   Sourcify v2 by chainId+address, or a routescan/blockscout API -> standard-json -> unpack
```

- If the live selector table sits **between** the deploy commit and HEAD, audit the live superset: that delta is exactly the code the previous audits never read.
- Interpret `comm` output by direction: extra selectors in deployed = deployed is NEWER than the checkout; extra selectors locally = the checkout is newer and the change is **not yet live**.
- **Highest-value class here: a fix that exists upstream but was never deployed.** Repo and published audits describe the safe code while the live proxy still runs the pre-fix implementation — confirming it needs three independent reads (normalized source diff live↔repo, a fork-test PoC on live state, and an on-chain role/capability read on the live contract). Call the *repo's* selector against the live proxy: it reverts when the fix is undeployed. Rate live impact, never the repo's state.

