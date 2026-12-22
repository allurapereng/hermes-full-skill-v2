# Severity escalation — what counts as evidence

Escalation is its own claim. The bar is a NEW, re-runnable observation of a new impact class —
never code reading, never the operator's enthusiasm, never a stronger adjective in the report.

## 1. Contract / on-chain findings

Minimum package for raising a severity:

1. **Re-run the artefact** (harness / forked test), not the summary that describes it.
   Quote the pass count and the moved quantity verbatim: `attacker USDC drained (LIVE vault) = 57,486,755`.
2. **Fork block number** in the output, so the run is reproducible against the same state.
3. **A negative control inside the same test** — the direct path must `vm.expectRevert()` while the
   bypass succeeds. Without the control the run proves only that *something* happened.
4. **Formal layer if available** (halmos / echidna / medusa / invariant fuzz) showing the invariant
   RED. Four independent tools failing the same property is what turns "bug" into "invariant violated".

### Privileged-role findings — prove the trust model on-chain, do not assume it

A "role can move other users' funds" finding lands High or Critical depending purely on how the role is
held and granted. Read it off the live chain:

```bash
export PATH=$PATH:/root/.foundry/bin
cast call <AUTHORITY> "canCall(address,address,bytes4)(bool)" <ROLE_HOLDER> <TARGET> <SELECTOR>
cast call <AUTHORITY> "getUserRoles(address)(bytes32)"     <ROLE_HOLDER>
cast call <VAULT>     "owner()(address)"          # and <AUTHORITY>.owner() -- same multisig?
cast code  <ROLE_HOLDER>                          # empty => EOA, non-empty => contract
```

Decision rule:
- Role is grantable **only by the owner** (`setUserRole` behind `onlyOwner`) and the holder is an EOA the
  team chose -> the attacker must compromise or be trusted -> keep it **High**, and say so explicitly.
- Function is callable by an **unprivileged** caller, the role is self-grantable, or the holder is a
  contract anyone can drive -> **Critical**.
- Record the raw values (role bits, `canCall=true`, EOA vs contract) in the report; they are the whole
  argument, and a triager will re-check them.

### When NOT to escalate (write the reason, keep the lower severity)

- The loss path is unproven: e.g. a pool can be permanently frozen for trading but LPs can still burn
  pro-rata -> no funds are lost -> stays availability-High, not Critical.
- The exploit needs a network position (MITM / local) or a host the program does not list -> OOS.
- The second half of the chain needs a funded wallet the operator does not have -> leave the escalation
  step written down as "blocked: funding", not as claimed severity.

## 2. Web findings

- A new impact class must be demonstrated live, 3x, with a negative control (`/zz9-<rand>` style) and an
  unchanged baseline.
- Escalation depends on a **session-carrying** mechanism: cookie-based session + `SameSite=None` for a
  CORS chain; a write endpoint reachable cross-origin without CSRF for a CORS finding; server-authoritative
  price for a discount finding.
- If the value is set client-side, auth is via header/localStorage, or the disclosure is version/banner
  metadata, the escalation does not exist -> classify `LAYAK-TAPI-OOS` or `TIDAK-VALID` instead of inflating.

## 3. "Two deployments share state" hypotheses (replay / shared mapper)

Proving that a second deployment reuses the same registry turns a code-level replay note into a live
Critical. Enumerating contracts by name on a chain explorer is **not** identification: a search such as
`/api/v2/smart-contracts?q=Bridge` also returns same-named contracts from unrelated projects, and a
`mapper()`/`MAPPER()` probe reverts when that ABI is absent. Require instead:

1. A project-specific getter/immutable that resolves on the candidate (or the team's published address), and
2. evidence that two live instances resolve to the same registry address.

Until both exist, keep the finding at its code-level severity and write the missing evidence as the
next test — never claim the live escalation.

## 4. Where the escalation verdict belongs

Write the outcome where other engines and the next session will read it, not only in prose:
`queue/AUDIT-VERDICT.json` with buckets `CRITICAL` / `LAYAK_HIGH` / `LAYAK_MEDIUM_LOW` / `OOS` /
`TIDAK_VALID` plus an `eskalasi_belum_tuntas` map naming the exact missing test per finding. The
findings index reads severity from the artefact's own `Severity:` line — so after raising a severity,
update that line in **every** artefact for the finding (a stale `Severity: High` in the evidence file
silently resets the index, and the instant-alert for >=Low never fires on the raised value).
