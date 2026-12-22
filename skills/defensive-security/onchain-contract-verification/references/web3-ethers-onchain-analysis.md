# web3.py & ethers.js On-Chain Analysis — Full Security Forensics Toolkit

Verified working: web3.py v7.16, ethers.js v6.17 (August 2026).
Built through 20+ progressive drills: core → advanced → deep → expert → grandmaster → mythic.

---

## 1. PROVIDER SETUP (with fallback chain)

```python
# web3.py — ALWAYS use fallback chain, public RPCs are unreliable
RPCS = ["https://ethereum-rpc.publicnode.com", "https://eth.llamarpc.com", "https://rpc.mevblocker.io"]
w3 = None
for rpc in RPCS:
    try:
        w3 = Web3(Web3.HTTPProvider(rpc, request_kwargs={'timeout': 10}))
        if w3.is_connected(): break
    except: continue
```

```javascript
// ethers.js — same pattern
const RPCS = ["https://ethereum-rpc.publicnode.com", "https://eth.llamarpc.com"];
let provider;
for (const rpc of RPCS) {
    try { provider = new ethers.JsonRpcProvider(rpc); await provider.getBlockNumber(); break; }
    catch { continue; }
}
```

### RPC Status (August 2026)
```
WORKS (no key):
  https://ethereum-rpc.publicnode.com  — rate limited after ~50 calls
  https://eth.llamarpc.com             — reliable fallback
  https://rpc.mevblocker.io            — MEV-aware, good for pending tx
  https://mainnet.base.org             — Base chain, no key
  https://base-rpc.publicnode.com      — Base chain

BROKEN/CHANGED:
  https://rpc.ankr.com/eth             — NOW REQUIRES API KEY (since ~mid 2026)
  https://1rpc.io/eth                  — aggressive rate limiting, getLogs limited to ~5 blocks
```

---

## 2. CORE API

### web3.py
```python
from web3 import Web3
import json

w3 = Web3(Web3.HTTPProvider(RPC))
w3.eth.block_number; w3.eth.chain_id; w3.client_version

# Account
w3.eth.get_balance(addr)                    # wei
w3.eth.get_transaction_count(addr)          # nonce
w3.eth.get_code(addr)                       # b'' = EOA
Web3.to_checksum_address(addr)              # checksum
w3.from_wei(balance, 'ether')               # format

# Block & Tx
block = w3.eth.get_block('latest', full_transactions=True)
tx = w3.eth.get_transaction(tx_hash)
receipt = w3.eth.get_transaction_receipt(tx_hash)

# Contract
contract = w3.eth.contract(address=addr, abi=json.loads(abi_json))
contract.functions.balanceOf(addr).call()

# Events (v7: topics MUST have 0x prefix!)
TRANSFER = "0x" + Web3.keccak(text="Transfer(address,address,uint256)").hex().replace("0x","")
logs = w3.eth.get_logs({'fromBlock': n, 'toBlock': 'latest', 'address': addr, 'topics': [TRANSFER]})
# Decode: from = Web3.to_checksum_address('0x' + log['topics'][1].hex()[-40:])
#         value = int(log['data'].hex(), 16)

# Gas
w3.eth.gas_price; w3.eth.max_priority_fee
w3.eth.fee_history(10, 'latest', [25, 50, 75])  # base fees + priority percentiles
```

### ethers.js
```javascript
const { ethers } = require("ethers");
const provider = new ethers.JsonRpcProvider(RPC);

// Account
await provider.getBalance(addr);             // BigInt wei
await provider.getTransactionCount(addr);
await provider.getCode(addr);                // "0x" = EOA
ethers.formatEther(balance); ethers.getAddress(addr);  // getAddress is STRICT checksum

// Block & Tx
const block = await provider.getBlock("latest", true);  // true = prefetch txs
const tx = await provider.getTransaction(hash);
const receipt = await provider.getTransactionReceipt(hash);

// Contract (human-readable ABI)
const c = new ethers.Contract(addr, ["function balanceOf(address) view returns (uint256)"], provider);
await c.balanceOf(addr);

// Events
const events = await c.queryFilter("Transfer", fromBlock, "latest");
const filtered = await c.queryFilter(c.filters.Transfer(null, toAddr), from, to);

// ABI encode/decode
const iface = new ethers.Interface(abi);
const calldata = iface.encodeFunctionData("transfer", [to, amount]);
const decoded = iface.parseTransaction({ data: calldata });
const errData = iface.encodeErrorResult("InsufficientBalance", [100, 200]);
const decodedErr = iface.parseError(errData);

// Utilities
ethers.id("Transfer(address,address,uint256)");     // keccak256
ethers.parseEther("1.5"); ethers.formatEther(1500000000000000000n);
ethers.solidityPackedKeccak256(["address","uint256"], [addr, 0]);
```

---

## 3. STORAGE ANALYSIS

### Mapping slot calculation
```python
# mapping(address => uint256) at slot N
def mapping_slot(key_addr, base_slot):
    key = bytes.fromhex(key_addr[2:].lower().zfill(64))
    return Web3.keccak(key + base_slot.to_bytes(32, 'big'))

# Nested: mapping(address => mapping(address => uint256)) at slot N
def nested_slot(owner, spender, base_slot):
    inner = mapping_slot(owner, base_slot)
    key = bytes.fromhex(spender[2:].lower().zfill(64))
    return Web3.keccak(key + inner)

# Keccak-based slots (e.g., Kiln StakingContractStorageLib)
slot = Web3.keccak(text="StakingContract.globalFee")
val = int(w3.eth.get_storage_at(addr, slot).hex(), 16)
```

```javascript
// ethers.js mapping slot
const slot = ethers.keccak256(ethers.AbiCoder.defaultAbiCoder().encode(["address","uint256"], [key, baseSlot]));
const val = await provider.getStorage(contractAddr, slot);
```

### Packed storage decode (Kiln VFI pattern: 4 validators per slot, 64 bits each)
```python
vfi_base = int(Web3.keccak(text="StakingContract.validatorsFundingInfo").hex(), 16)
for slot_offset in range(4):
    val = int(w3.eth.get_storage_at(addr, vfi_base + slot_offset).hex(), 16)
    for inner in range(4):
        chunk = (val >> (inner * 64)) & 0xFFFFFFFFFFFFFFFF
        available = chunk & 0xFFFFFFFF
        funded = (chunk >> 32) & 0xFFFFFFFF
```

### Storage collision detection (proxy safety)
```python
# Check if contract keccak-slots collide with EIP-1967 proxy slots
proxy_slots = {
    "impl": int("0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc", 16),
    "admin": int("0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103", 16),
    "beacon": int("0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50", 16),
    "tup_pause": int(Web3.keccak(text="eip1967.proxy.pause").hex(), 16) - 1,
}
for label in contract_labels:
    slot = int(Web3.keccak(text=label).hex(), 16)
    for name, pslot in proxy_slots.items():
        if slot == pslot: print(f"COLLISION: {label} == {name}")
```

---

## 4. PROXY DETECTION (ALL types)

```python
def detect_proxy(addr):
    code = w3.eth.get_code(addr); hex_code = code.hex()
    # ERC-1167 Minimal Proxy
    if '363d3d373d3d3d363d73' in hex_code:
        idx = hex_code.index('363d3d373d3d3d363d73') + 20
        return ('ERC-1167', Web3.to_checksum_address('0x' + hex_code[idx:idx+40]))
    # EIP-1967
    impl = w3.eth.get_storage_at(addr, "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc")
    if int(impl.hex(), 16) > 0:
        return ('EIP-1967', Web3.to_checksum_address('0x' + impl.hex()[-40:]))
    # Beacon
    beacon = w3.eth.get_storage_at(addr, "0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50")
    if int(beacon.hex(), 16) > 0:
        return ('Beacon', Web3.to_checksum_address('0x' + beacon.hex()[-40:]))
    # Custom (has DELEGATECALL)
    if 'f4' in hex_code: return ('Custom Proxy', None)
    return ('Not a proxy', None)
```

**CRITICAL**: Implementation contracts have ALL storage = 0. State lives in PROXY. Bounty pages sometimes list truncated proxy addresses — verify with `get_code()` first.

---

## 5. STATE OVERRIDE ATTACK SIMULATION

Simulate attacks by overriding storage via `eth_call` — no tx needed:
```python
# Override USDT owner to attacker
result = w3.eth.call(
    {'to': USDT, 'data': usdt.encode_abi('owner')},
    state_override={USDT: {'stateDiff': {
        '0x' + '0'*64:  # slot 0 = owner
        '0x' + '0'*24 + attacker_addr[2:].lower()
    }}}
)
# Returns attacker address — proves override works

# Override balance
bal_slot = mapping_slot(vitalik, 2)  # USDT balances at slot 2
result = w3.eth.call(
    {'to': USDT, 'data': usdt.encode_abi('balanceOf', [vitalik])},
    state_override={USDT: {'stateDiff': {bal_slot.hex(): hex(999999*10**6)[2:].zfill(64)}}}
)
```

```javascript
// ethers.js state override
const result = await provider.call({
    to: USDT, data: iface.encodeFunctionData("totalSupply"),
}, "latest", {
    [USDT]: { stateDiff: { "0x00...01": "0x00...03e7" } }
});
```

**Use for**: testing access control (call admin fn as attacker → should revert), simulating parameter changes (what if fee = 100%?), verifying storage layout.

---

## 6. EVM BYTECODE ANALYSIS

### Proper disassembly (MUST skip PUSH data bytes)
```python
OPCODES = {0x54:'SLOAD',0x55:'SSTORE',0xf1:'CALL',0xf4:'DELEGATECALL',0xfa:'STATICCALL',
           0xf0:'CREATE',0xf5:'CREATE2',0xfd:'REVERT',0xf3:'RETURN',0x00:'STOP',
           0x56:'JUMP',0x57:'JUMPI',0x5b:'JUMPDEST',0x20:'KECCAK256',0xff:'SELFDESTRUCT'}
for i in range(32): OPCODES[0x60+i] = f'PUSH{i+1}'

def disassemble(bytecode):
    code = bytes.fromhex(bytecode.replace('0x',''))
    ops = []; i = 0
    while i < len(code):
        op = code[i]; name = OPCODES.get(op, f'DATA_{op:02x}')
        if 0x60 <= op <= 0x7f:
            n = op - 0x5f; data = code[i+1:i+1+n].hex()
            ops.append((i, name, data)); i += 1 + n  # SKIP data bytes!
        else:
            ops.append((i, name, '')); i += 1
    return ops
```

### Selector extraction from dispatcher
```python
selectors = set()
for i, (offset, name, data) in enumerate(ops):
    if name == 'PUSH4' and data:
        for j in range(i+1, min(i+10, len(ops))):
            if ops[j][1] == 'EQ':
                selectors.add('0x' + data); break
            if ops[j][1] == 'PUSH4' and j > i+1: break  # next selector
```

### CEI analysis from bytecode
```python
# For each function: check if CALL appears before last SSTORE
# CALL before SSTORE = potential CEI violation
for sel, start in func_entries.items():
    calls, sstores = [], []
    for offset, name, _ in ops:
        if offset == start: in_func = True
        if in_func:
            if name == 'CALL': calls.append(offset)
            if name == 'SSTORE': sstores.append(offset)
            if name in ('RETURN','REVERT','STOP') and offset > start+10: break
    if calls and sstores and min(calls) < max(sstores):
        print(f"CEI violation: {sel}")
```

### Opcode security counts
```python
# Count from proper disassembly (NOT raw byte scan — PUSH data contains false positives!)
counts = Counter(name for _, name, _ in ops if not name.startswith('DATA_'))
# Key: SLOAD, SSTORE, CALL, DELEGATECALL, STATICCALL, CREATE, CREATE2, SELFDESTRUCT, REVERT
```

**PITFALL**: Raw byte scanning (`code_bytes.count(0xff)`) gives FALSE POSITIVES for SELFDESTRUCT — PUSH32 data can contain 0xff bytes. Always use proper disassembly.

### Contract metadata verification
```python
# Solidity appends CBOR metadata at end of bytecode
# Last 2 bytes = CBOR length, then CBOR data containing solc version + IPFS hash
cbor_len = int(hex_code[-4:], 16)
has_solc = 'solc' in bytes.fromhex(cbor).decode('utf-8', errors='ignore')
has_ipfs = 'ipfs' in bytes.fromhex(cbor).decode('utf-8', errors='ignore')
```

---

## 7. FLASH LOAN IMPACT SIMULATION

```python
def simulate_flash_loan(pair_addr, amounts, token0_dec=18, token1_dec=18):
    reserves = pair.functions.getReserves().call()
    r0 = reserves[0] / 10**token0_dec
    r1 = reserves[1] / 10**token1_dec
    k = r0 * r1; spot = r1 / r0
    for amount in amounts:
        new_r0 = r0 + amount; new_r1 = k / new_r0
        out = r1 - new_r1; eff_price = out / amount
        slippage = (1 - eff_price / spot) * 100
        print(f"  {amount} -> {out:.2f} (slippage {slippage:.2f}%)")
```

---

## 8. MEV / SANDWICH DETECTION

```python
# Pattern: same sender, 2+ swap txs in same block, same pair, opposite direction
SWAP_TOPIC = "0x" + Web3.keccak(text="Swap(address,uint256,uint256,uint256,uint256,address)").hex().replace("0x","")
# Group swap txs by sender → check first=buy, last=sell, same pair
# Victims = swap txs between frontrun and backrun indices
```

### Bot detection (nonce analysis)
```python
# High nonce = active bot/exchange
for tx in block['transactions']:
    nonces[tx['from']] = max(nonces.get(tx['from'], 0), tx['nonce'])
# nonce > 100,000 = bot; multiple txs per block from same sender = MEV bot
```

### Flashbots detection
```python
coinbase = block['miner']  # block builder
# Direct ETH to builder = bribe
bribes = [tx for tx in txs if tx['to'] == coinbase and tx['value'] > 0]
```

---

## 9. EIP-7702 / EIP-4844 DETECTION

```javascript
// EIP-7702 (Account Abstraction): tx.type === 4
const eip7702 = txs.filter(tx => tx.type === 4);
// Delegated EOA: code starts with 0xef0100
const code = await provider.getCode(addr);
if (code.startsWith("0xef0100")) { /* delegated */ }

// EIP-4844 (Blob txs): tx.type === 3
const blobTxs = txs.filter(tx => tx.type === 3);
// block.blobGasUsed, block.excessBlobGas, tx.blobVersionedHashes
```

---

## 10. MULTICALL3 BATCH READS

```javascript
const MULTICALL3 = "0xcA11bde05977b3631167028862bE2a173976CA11";
const mc = new ethers.Contract(MULTICALL3, mcAbi, provider);
const calls = tokens.map(t => ({
    target: t.addr, allowFailure: true,
    callData: iface.encodeFunctionData("balanceOf", [target])
}));
// MUST use .staticCall() — no signer available
const results = await mc.aggregate3.staticCall(calls);
```

---

## 11. WALLET & SIGNING

```javascript
// HD derivation (FIXED: use fromPhrase with path as 3rd arg)
const wallet = ethers.HDNodeWallet.fromPhrase(mnemonic, undefined, "m/44'/60'/0'/0/0");
// DON'T: HDNodeWallet.fromPhrase(mnemonic).derivePath("m/44'/60'/0'/0/0") — fails at non-root

// EIP-191 message signing
const sig = await wallet.signMessage("hello");
const recovered = ethers.verifyMessage("hello", sig);

// EIP-712 typed data (domain separation prevents cross-protocol replay)
const typedSig = await wallet.signTypedData(domain, types, value);
const verified = ethers.verifyTypedData(domain, types, value, typedSig);
// Cross-domain replay: verifyTypedData with different domain → returns wrong address ✓ BLOCKED

// Signature malleability: ethers v6 always produces low-s (non-malleable)
const secp256k1n = BigInt("0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141");
const isLowS = BigInt(sig.s) <= secp256k1n / 2n;

// Raw tx construction
const signed = await wallet.signTransaction({to, value, data, chainId, nonce, gasLimit, maxFeePerGas, maxPriorityFeePerGas});
const parsed = ethers.Transaction.from(signed);  // verify chainId, type, signature

// Deployment prediction
ethers.getCreateAddress({ from: addr, nonce: 0 });
ethers.getCreate2Address(deployer, salt, initCodeHash);
```

---

## 12. UNISWAP V3 TWAP ORACLE

```javascript
const pool = new ethers.Contract(UNIV3_POOL, poolAbi, provider);
const slot0 = await pool.slot0();
const tick = Number(slot0.tick);
const price = Math.pow(1.0001, tick);
// TWAP: observe([1800, 0]) → tickCumulatives → avgTick = diff / 1800
const [tickCumulatives] = await pool.observe([1800, 0]);
const avgTick = Number(tickCumulatives[1] - tickCumulatives[0]) / 1800;
```

---

## 13. ADVANCED FORENSICS

### eth_getProof (Merkle proof)
```python
proof = w3.eth.get_proof(addr, [0, 1, 2], 'latest')
# Returns: balance, nonce, codeHash, storageHash, accountProof[], storageProof[]
```

### Balance change tracking per tx
```python
# Read balance at block N-1 vs N for all addresses in a tx
before = w3.eth.get_balance(addr, block_identifier=blk_num - 1)
after = w3.eth.get_balance(addr, block_identifier=blk_num)
```

### Token flow graph + circular detection
```python
flows = defaultdict(float)
for log in transfers:
    flows[(from[:10], to[:10])] += value
circular = sum(1 for (f, t) in flows if (t, f) in flows)
```

### Mempool analysis
```python
pending = w3.eth.get_block('pending', full_transactions=True)
# Analyze: high gas (frontrun), multi-tx senders (bots), contract creates
```

---

## 14. CRITICAL PITFALLS (all learned through failures)

1. **web3.py v7 topics**: MUST have `0x` prefix
2. **ethers.js getAddress()**: STRICT checksum — pass lowercase for conversion
3. **Implementation ≠ Proxy**: Storage reads on implementation = all zeros
4. **TUPProxy**: Custom pause slot, not standard EIP-1967
5. **Public RPC getLogs**: Max ~5-10K blocks per query
6. **Ankr RPC**: NOW REQUIRES API KEY (changed mid-2026)
7. **1rpc.io**: Aggressive rate limiting, getLogs limited to ~5 blocks
8. **publicnode.com**: Rate limited after ~50 rapid calls — use fallback chain
9. **ethers v6 HDNodeWallet**: `fromPhrase(mnemonic, undefined, path)` — can't `derivePath` from non-root
10. **Multicall**: Use `.staticCall()` not direct call when no signer
11. **block.logsBloom**: May be undefined in ethers v6 — use `?? "0x"`
12. **Raw byte scanning for opcodes**: FALSE POSITIVES from PUSH data — always use proper disassembly
13. **state_override format**: Keys must be proper hex strings with 0x prefix, 32-byte padded
14. **Bounty page addresses**: Often truncated — verify with `get_code()` before assuming wrong
15. **USDC address checksum**: Must use `ethers.getAddress("0xa0b869...")` — mixed-case input fails
