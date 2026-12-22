# CRITICAL: Never Present Verdict Until ALL Files Read (User Correction ×3)

## CRITICAL: Never Present Verdict Until ALL Files Read (User Correction ×3)

**User corrected this pattern THREE times in one session (Agglayer audit). This is the #1 workflow failure.**

The anti-pattern:
1. Read 6 primary-chain files → present "FINAL VERDICT: 0 findings"
2. User says "gali lebih dalam" → read secondary-chain, Certora, tests
3. User says "apa udah selesai?" → read bridge core, helper contracts
4. User says "kenapa harus aku bilang?" → agent finally reads everything

**Rule: "FINAL" or "VERDICT" may ONLY appear after:**
- [ ] EVERY .sol file in the repo read (not just "core" — helpers, extensions, variants)
- [ ] certora/ or formal-verification specs read (reveals their concerns = attack surface)
- [ ] test/ files scanned (reveals edge cases devs worried about)
- [ ] For bridge/cross-chain: ALL layers read (primary + secondary + bridge core + migration)
- [ ] 30-item tool matrix 30/30 complete (not 20/30 with "FINAL" label)
- [ ] If ANY file remains unread, say "X/Y files read, continuing" — NOT "done"

**Bridge/Cross-Chain Protocol Mandatory Reading Checklist:**
```
□ Primary-chain contracts (vault, token, manager)
□ Secondary-chain contracts (converter, custom token, extensions)
□ Bridge core contracts (claim verification, Merkle proof, wrapped tokens)
□ Helper/utility contracts (permit, initialization counter, versioning)
□ Chain-specific variants (agglayer/, layerzero/, wormhole/, polygon/)
□ certora/ or specs/ directory (formal verification invariants)
□ test/ directory (edge cases, integration tests)
□ Cross-chain message flow (bridgeAsset + bridgeMessage ordering)
□ Upgrade/reinitialize patterns (storage gaps, initialization counters)
□ External dependency interfaces (yield vault, bridge, oracle)
```

**The user should NEVER have to say "gali lebih dalam" or "udah pake semua tool?". If they do, the agent FAILED. Read everything FIRST, present verdict LAST.**

See `references/bridge-crosschain-audit-patterns.md` for Agglayer-specific patterns (1:1 peg ERC4626, claimMessage reentrancy, _reinitialize, nullifier bitmap).

