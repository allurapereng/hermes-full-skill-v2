# Bytecode Analysis + MEV/Flash Loan Attack Patterns

## Mythril Bytecode Disassembly (deployed contracts)

When auditing deployed contracts without source, disassemble the runtime bytecode directly.

### Correct API (verified)
```python
from mythril.disassembler.disassembly import Disassembly

# Get bytecode from chain
# bytecode = cast code $IMPL_ADDR --rpc-url $RPC | sed 's/^0x//'

# Disassembly class works (MythrilDisassembler.load_from_bytecode returns 0 instructions — use this instead)
disasm = Disassembly("0x" + bytecode_hex)
print(f"Instructions: {len(disasm.instruction_list)}")

# Extract function selectors
selectors = set()
for instr in disasm.instruction_list:
    if instr['opcode'] == 'PUSH4':
        arg = instr.get('argument', '')
        if arg and len(arg) == 10:  # 0x + 8 hex chars
            selectors.add(arg)

# Count security-relevant opcodes
from collections import Counter
opcodes = Counter(i['opcode'] for i in disasm.instruction_list)
calls = [i for i in disasm.instruction_list if i['opcode'] in ('CALL', 'DELEGATECALL', 'STATICCALL')]
sstores = [i for i in disasm.instruction_list if i['opcode'] == 'SSTORE']
selfdestructs = [i for i in disasm.instruction_list if i['opcode'] == 'SELFDESTRUCT']
```

### Pitfalls
- `MythrilDisassembler.load_from_bytecode()` returns contract with 0 instructions — use `Disassembly("0x" + hex)` directly
- `EVMContract(code=bytecode)` creates object but `function_selectors` attribute doesn't exist
- Mythril `analyze --bin file.hex` tries to compile hex as Solidity → fails. Use the Python API instead.
- Bytecode from `cast code` includes `0x` prefix — strip it for file storage, re-add for Disassembly

### Security Indicators from Bytecode
```
External calls (CALL/DELEGATECALL/STATICCALL): reentrancy surface area
SSTORE count: state complexity
SELFDESTRUCT: should be 0 in modern contracts
PUSH4 selectors: function count (compare against expected interface)
Bytecode size: complexity proxy (>20KB = complex contract)
```

### Real Example: USD0PP (Usual Labs)
```
Instructions: 7947
Function selectors: 93
External calls: 15 (reentrancy surface)
State writes (SSTORE): 35
SELFDESTRUCT: 0 (good)
Bytecode size: 12,798 bytes
```

## MEV/Flash Loan Attack Patterns (fork mainnet verified)

### 5 Flash Loan Attack Vectors

```
V1: Oracle Manipulation
  Flow: Flash loan → dump on low-liq pool → oracle reads bad price → exploit lending
  Defense: TWAP oracle, Chainlink, staleness check
  Examples: Mango Markets $115M, bZx $55M

V2: Governance Attack
  Flow: Flash loan → buy gov token → vote → return token
  Defense: Timelock, snapshot voting, vote escrow
  Example: Beanstalk $182M

V3: Liquidation Manipulation
  Flow: Flash loan → manipulate price → trigger liquidations → profit from discount
  Defense: TWAP for liquidation threshold

V4: ERC4626 Inflation Attack
  Flow: Flash loan → donate to vault → skew share price → steal deposits
  Defense: OZ v4.9+ virtual offset, dead shares

V5: Cross-Protocol Composability
  Flow: Flash loan → interact with multiple protocols in 1 tx
  Defense: Protocol-level invariants, integration testing
```

### Target-Specific Vector Mapping (Cantina bounties)
```
Usual Labs:  V4 (ERC4626 UsualX), V1 (oracle), V5 (composability)
Reserve:     V4 (RToken ERC4626), V1 (collateral oracle), V2 (STG voting)
Euler V2:    V1 (oracle), V3 (liquidation), V5 (EVC composability)
Morpho:      V4 (ERC4626), V1 (oracle), V3 (liquidation)
Uniswap:     V1 (price manipulation), V5 (hook composability)
```

### Cross-Pool Arb Detection (fork mainnet)
```solidity
// Compare ticks across fee tiers of same pair
(, int24 tick500,,,,,) = IUniswapV3Pool(WETH_USDC_500).slot0();
(, int24 tick3000,,,,,) = IUniswapV3Pool(WETH_USDC_3000).slot0();
int256 tickDiff = int256(tick500) - int256(tick3000);

// Each tick ≈ 0.01% price change
// Arb profitable if |tickDiff| > total fees in ticks
// fee500 (5 bps) + fee3000 (30 bps) + flashFee (5 bps) = 40 ticks
uint256 costTicks = 40;
bool arbExists = tickDiff > int256(costTicks) || tickDiff < -int256(costTicks);
```

**Reality check (verified on mainnet):** Tick diff between WETH/USDC pools is typically 1-9 ticks. MEV bots close gaps in <1 block. Cross-pool arb opportunities are RARE and SHORT-LIVED. Real MEV profit comes from sandwich attacks, liquidations, and JIT liquidity — not simple arb.

### Aave V3 Flash Loan (fork mainnet)
```solidity
// Aave V3 Pool: 0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2
// flashLoanSimple: single asset, 0.05% fee
// Check liquidity first: IERC20(WETH).balanceOf(AAVE_POOL)
// Note: liquidity can be very low (0.002 WETH observed) — check before testing

// Flash loan receiver must implement:
function executeOperation(
    address asset, uint256 amount, uint256 premium,
    address initiator, bytes calldata params
) external returns (bool) {
    require(msg.sender == address(POOL));
    require(initiator == address(this));
    // ... attack logic here ...
    IERC20(asset).approve(address(POOL), amount + premium);
    return true;
}
```

### Fork Mainnet Test Pitfalls
- Archive RPC needed for historical blocks (publicnode.com free tier blocks archive requests with 403)
- Use `vm.createSelectFork("mainnet")` for latest block (no archive needed)
- Aave WETH liquidity can be very low — check `IERC20(WETH).balanceOf(AAVE_POOL)` before flash loan test
- UniV3 `slot0()` returns 7 values — destructure carefully: `(uint160 sqrtPriceX96, int24 tick, uint16, uint16, uint16, uint8, bool)`
- `int24` → `uint256` cast requires explicit conversion: `uint256(uint24(int24(tick)))` or `int256(tick)`
