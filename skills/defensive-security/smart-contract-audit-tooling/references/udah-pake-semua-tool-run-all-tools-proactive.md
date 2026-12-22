# "udah pake semua tool?" — Run ALL Tools PROACTIVELY (Never Wait to Be Asked)

## "udah pake semua tool?" — Run ALL Tools PROACTIVELY (Never Wait to Be Asked)

**CRITICAL USER CORRECTION (2026-08):** "kenapa harus aku perintah? kenapa ga otomatis pke semua tool" — the user should NEVER have to ask whether all tools ran. The moment a bounty target is identified, the FULL tool matrix must execute AUTOMATICALLY without prompting. Waiting for the user to ask is a workflow failure.

**Proactive execution rule:** Upon receiving a bounty URL or audit target:
1. Immediately start Tier 1 tools (no compile needed) in PARALLEL
2. Immediately start `forge build` in BACKGROUND (notify_on_complete=true) for Tier 2
3. Report progress as tools complete — don't wait for user to ask
4. If any tool is blocked, say so immediately and try workarounds
5. NEVER present partial results as "done" — keep running until all tiers complete

### Tiered Execution (compile-independent first):

**Tier 1 — No compile (run IMMEDIATELY, all in parallel):**
- Line-by-line source read (100% of scope)
- Semgrep (custom + auto rules)
- Custom Python regex scanner
- Z3 formal verification (math properties)
- Mythril on individual library files (no full build needed)
- Bytecode analysis (deployed contracts via RPC)
- On-chain state verification
- Economic/logic analysis (manual reasoning)
- Access control matrix + cross-contract interaction map

**Tier 2 — Needs compile (run in BACKGROUND while Tier 1 executes):**
- `forge build` (background, notify_on_complete)
- Slither (full detector suite)
- Echidna (100K+ fuzz)
- Medusa (50K+ fuzz)
- Halmos (symbolic execution — needs `build_info = true` in foundry.toml)
- Foundry PoC tests
- Aderyn

**Tier 3 — Cross-validation (after Tier 1+2):**
- Compare all tool outputs
- Triage every finding (FP vs TP with reason)
- Economic viability check for each TP
- Final verdict with full matrix table

The full matrix that must have actually executed:

```
Slither (default + custom) · Semgrep · Aderyn · Mythril (per-contract)
Foundry tests · Echidna (50K+) · Medusa (50K+) · Halmos · Z3
Bytecode/on-chain verification · Manual line-by-line
```

If only a subset ran, say exactly which: "Ran the custom scanner only; the 14-tool matrix has NOT been re-run this session." Never imply completeness from a partial run. When the user then says "gas run semuanya," re-run the entire matrix (batch the independent tools in parallel) and report each tool's status + triage in a table. See `audit-tooling-pitfalls` §9b for the full checklist.

