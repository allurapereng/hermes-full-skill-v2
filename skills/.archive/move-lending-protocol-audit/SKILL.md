---
name: move-lending-protocol-audit
description: "Use when auditing a Sui Move lending protocol."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [sui, move, defi, lending, audit, invariant]
    related_skills: [consensus-fork-audit, triage-validation, report-writing]
---
# Sui Move lending protocol audit

## When to Use

A bounty program's scope asset is a Sui Move lending/money-market repository
(`sui-lending-protocol`, obligation/market/obligation style, flash loans, liquidation
bonuses, share-priced receipts). Also use when the web assets are IP/WAF-blocked and the
repository is the only reachable scope.

Goal: name the broken accounting invariant, prove it on the public source, and write it so the
triager cannot answer "that is by design" — which is the default rejection for lending math.

## 1. Pin scope, gate and fee from the platform API first

```bash
curl -s -H 'User-Agent: Mozilla/5.0' \
  https://hackenproof.com/programs-api/programs/<slug> | python3 -m json.tool | head -40
```

Read `scopes[].target` + `criticality`, `max_bounty`, `min_reputation_points`,
`submission_cost`, `kyc_required`, `poc_required`. A repo-only asset can still be gated at
100 points; a $300k ceiling program rejects Low/Info noise harder than a cheap one.

## 2. Map by size, then read the money path in order

```bash
find . -name '*.move' -not -path '*/test*' -exec wc -l {} + | sort -rn | head -30
```

Read in this order, and stop reading a module once its invariant is either proven or
violated: `liquidate` → `liquidation_evaluator` → `obligation` (debt/collateral ops) →
`reserve` (cash/debt/revenue/share price) → `flash_loan` → `market` (accrual, inflow/outflow)
→ risk model / interest model → oracle rules → whitelist / limiter / referral.
Test-case files under `sources/test/` are free documentation of intended behaviour; read them
before declaring a behaviour wrong.

## 3. Establish a runnable baseline before hunting

```bash
cd <package with Move.toml> && sui move test
```

Record `Total tests: N; passed: N; failed: 0`. This proves the tree builds with the local
toolchain and gives you the harness you will extend for a PoC. If it does not build, fix the
toolchain first — an unbuildable tree cannot produce evidence, and a "finding" here is prose.

## 4. The invariants that actually break

- `references/4-the-invariants-that-actually-break.md`
## 5. Proof standard

- Cite `module.move:LINE` twice: where the value is produced and where it is consumed unverified.
- Move unit test in the package (`test_scenario`, `clock::set_for_testing`) with one positive case
  and one negative control of the same class (healthy obligation refused, real balance untouched,
  wrong price rejected). Three runs, log into `findings/POC-3x-*.txt`.
- Read-only on-chain corroboration via a public RPC the project does not control; state that no
  state was modified.

## 6. Honest-zero discipline

Seven rounds with no payable finding is a legitimate result on a mature lending protocol, and the
target state must be written to memory so the next session does not re-sweep the same files.
When the round ends empty:

- write the ledger with the invariant checked per module and the reason it held (with line refs);
- keep Low/Info observations in the ledger, **do not** ship them to a high-ceiling, gate-100 program;
- list the classes still uncovered (largest untouched module, query/indexer package, whitelist
  package, incentive/reward, referral distribution) so the operator can decide;
- recommend moving to another target once the money path is exhausted — a repo swept three times
  produces nothing new.

## Pitfalls

- `references/pitfalls.md`

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
