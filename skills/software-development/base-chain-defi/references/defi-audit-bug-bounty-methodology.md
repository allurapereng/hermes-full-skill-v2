# DeFi Audit / Bug Bounty Methodology

## DeFi Audit / Bug Bounty Methodology

### Quick Contract Checklist

1. **Get bytecode size**: `cast code $ADDR --rpc-url $RPC | wc -c`
   - EMPTY (<10 bytes) = EOA, NOT a contract. If docs say "contract" -> flag.
   - <500 bytes = minimal proxy or stub. Find implementation.
   - >1000 bytes = full implementation. Extract selectors.

2. **Check proxy pattern**: `cast storage $ADDR $SLOT --rpc-url $RPC`
   - EIP-1967 admin: `0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103`
   - EIP-1967 impl: `0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc`
   - Beacon: `0xa3f0ad74e5423aebfd80d3ef4346578331a914b2fd2a12cc02e8e5ef01d2bd86`
   - All zero -> custom proxy. Search bytecode for PUSH20 (0x73).

3. **Extract selectors**: `cast code $ADDR --rpc-url $RPC | grep -oP '63\K[0-9a-f]{8}' | sort -u`
   - Lookup: https://api.4byte.directory/api/v1/signatures/?hex_signature=...
   - Custom = non-standard. Needs decompilation.

4. **Access control**: Try owner(), admin(), hasRole(...). Private-key controlled = centralization risk.

5. **Standard function presence**:
   - `0x6e553f65` = deposit(uint256,address) (ERC4626)
   - `0x2e1a7d4d` = withdraw(uint256) (WETH)
   - `0x18160ddd` = totalSupply()
   - Vault without standard functions = only accessible via gateway/router.

### AMM Audit: Donation/Inflation Attack (HIGH)

**Attack**: First depositor donates tokens directly to contract, inflates share price, second depositor gets near-zero LP.

**Detection**: Search for MINIMUM_LIQUIDITY. Uniswap V2 mints first 1000 LP to address(0) as defense. Missing = potentially vulnerable.

**Related**: sync() function that mints LP from excess balances + donation = value extraction.

**Defense**: Protocol should mint MIN_LIQUIDITY to dead address, reject deposits at totalSupply==0, or require minimum initial deposit.

### Docs vs On-Chain Reality Check

Bug bounty finding: contracts documented as smart contracts but deployed as EOA wallets.

**Check**: cast code $ADDR | wc -c + cast nonce $ADDR
- Empty code + nonce > 0 = active EOA, not a contract.
- Example (YO Protocol Base): Redeemer (0x0439e941..., 0 bytes, nonce 172) and OnchainWorker (0x5c28b54e..., 0 bytes). Both documented as contracts, both are EOA wallets.
- Severity: INFORMATIONAL. Flag as docs-contract mismatch, but not exploitable.

### Foundry Audit Project Setup

When starting a DeFi protocol audit:

```bash
mkdir audit && cd audit
cat > foundry.toml << 'EOF'
[profile.default]
src = "src"
lib = "lib"
rpc_endpoints = { base = "https://base.gateway.tenderly.co" }
EOF
forge install foundry-rs/forge-std --no-commit
```

**Test template** (minimal):
```solidity
import "forge-std/Test.sol";
contract AuditTest is Test {
    function setUp() public { vm.createSelectFork("base", BLOCK_NUM); }
    
    // Fuzz test: any random call should revert gracefully
    function test_random_calldata(bytes calldata data) public {
        vm.prank(address(1));
        (bool ok,) = CONTRACT.call(data);
        // Empty calldata may succeed via fallback; non-empty should revert
        if (data.length > 0) assertTrue(!ok);
    }
```

**Fork anvil for interactive debugging:**
```bash
anvil --fork-url $RPC --fork-block-number $BLOCK
# Then use cast send --rpc-url http://localhost:8545
```

### Common Vulnerability Patterns (DeFi)

| Pattern | Detection | Severity |
|---------|-----------|----------|
| **Donation/Inflation** | No `MINIMUM_LIQUIDITY` mint to address(0). Check init(). | Medium-High |
| **Public sync()** | `sync()` is external, reads `balanceOf()` not stored reserves | Medium-High |
| **Callback mismatch** | Bytecode has `swap()` (0x128acb08) but callback selector differs | High |
| **Docs vs code** | Address documented as contract but has 0 bytecode | Informational |
| **Rounding direction** | `calcReserve` vs `calcLpTokenSupply` round in protocol favor | Low-Medium |

### Bug Bounty Report Template

A complete report must include:

```markdown
# Protocol: [Vulnerability Title]

