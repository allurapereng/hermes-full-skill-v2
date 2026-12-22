# Simple ERC721/NFT Contract Deep Audit (firm-grade)

## Simple ERC721/NFT Contract Deep Audit (firm-grade)

**When the target is a simple NFT mint contract (<200 lines), the standard DeFi audit checklist (flash loans, oracles, AMM) is irrelevant.** Use this NFT-specific checklist instead. Confirmed through UACatsDivision audit (86 lines, 10+ tools, 57+ tests):

### NFT-Specific Attack Vectors (test ALL)
```
1. Overpayment not refunded — require(msg.value >= amount * PRICE) uses >= not ==
   → Excess ETH stays in contract, owner extracts via withdraw()
   → Severity: LOW (user error, not protocol exploit)

2. Owner bypasses per-account limit — mintNFTsOwner() skips _alreadyMinted check
   → Severity: BY DESIGN (team allocation)

3. Metadata rug — owner changes baseURI/contractURI after mint
   → All NFT art/description can be replaced
   → Severity: BY DESIGN (standard NFT pattern)

4. Renounce ownership → funds LOCKED forever
   → If owner calls renounceOwnership() before withdraw(), ETH is unrecoverable
   → Severity: INFO (owner self-harm, but worth noting)

5. Dead address owner — transferOwnership(0x...dEaD) → same lock
   → Severity: INFO

6. Gas griefing via _safeMint callback — attacker contract burns gas in onERC721Received
   → Self-harm only (attacker pays own gas)
   → Severity: INFO

7. Front-run owner mint — user sees mintNFTsOwner in mempool, mints first
   → Can block owner's team mint if near MAX_SUPPLY
   → Severity: LOW (griefing, no profit)

8. Sale toggle grief — owner deactivates sale mid-mint
   → Users' pending txs revert
   → Severity: BY DESIGN (owner control)

9. No ERC2981 royalties — marketplaces can't enforce creator fees
   → Severity: INFO

10. No ERC721Enumerable — can't enumerate tokens on-chain
    → Severity: INFO

11. Approval phishing — user approves malicious contract → NFT stolen
    → ERC721 spec behavior, not a bug
    → Severity: N/A

12. Token ID 0 off-by-one — _currentId starts at 0, first mint → ID 1
    → Some marketplaces assume 0-indexed
    → Severity: INFO
```

### Bytecode Verification (deployed contract)
```solidity
// Scan deployed bytecode for hidden functions/opcodes
uint256 codeSize;
assembly { codeSize := extcodesize(target) }
bytes memory code = new bytes(codeSize);
assembly { extcodecopy(target, add(code, 32), 0, codeSize) }

// Check for expected selectors (ERC721 + custom)
bytes4[] memory expected = [0x06fdde03, 0x95d89b41, ...]; // name(), symbol(), etc.
// Search bytecode for each selector

// Count dangerous opcodes
// SELFDESTRUCT (0xff) — should be 0 in non-destructible contracts
// DELEGATECALL (0xf4) — >0 indicates proxy or library usage
```

### Storage Forensics (deployed contract)
```solidity
// Dump storage slots 0-50 to verify layout matches source
for (uint i = 0; i < 50; i++) {
    bytes32 val = vm.load(target, bytes32(uint256(i)));
    if (uint256(val) != 0) { /* log slot + value */ }
}

// Verify specific slots:
// Slot 6: Ownable._owner → must match owner()
// Slot 8: _currentId → must match totalSupply()
// Slot 11: saleIsActive → must match saleIsActive()

// Check mapping values:
// _alreadyMinted[addr] at slot N: keccak256(abi.encode(addr, N))
bytes32 slot = keccak256(abi.encode(ownerAddr, uint256(12)));
bytes32 val = vm.load(target, slot);

// Scan for HIDDEN storage beyond expected layout (slots 15-50)
// Any non-zero value in unexpected slot = potential backdoor
```

### OZ Version Vulnerability Cross-Check
```
For the OZ version used (check pragma + imports):
1. Check https://github.com/OpenZeppelin/openzeppelin-contracts/security/advisories
2. Cross-reference with components ACTUALLY USED (ERC721, Ownable, ReentrancyGuard)
3. Most OZ vulns affect Governor/Timelock/ERC1155 — NOT ERC721/Ownable
4. ERC721 approval race (GHSL-2023-097) affects ALL versions — inherent to spec
```

### Decision Rule for Simple Contracts
```
If contract < 200 lines AND uses standard OZ patterns AND no DeFi logic:
  → Run: Slither + Aderyn + 10 NFT attack vectors + storage forensics (1-2 hours)
  → Skip: Echidna/Medusa/Halmos (nothing complex to fuzz/prove)
  → Expected: 0 HIGH, 0 MEDIUM, 1-2 LOW, 3-5 INFO
  → If user wants "all tools" for reputation: run them all, but set expectations
  → Submit LOW findings for reputation building, not for payout
```

