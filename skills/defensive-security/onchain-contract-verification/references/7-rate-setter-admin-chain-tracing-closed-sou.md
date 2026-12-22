# 7. Rate-Setter / Admin Chain Tracing (Closed-Source Protocols)

## 7. Rate-Setter / Admin Chain Tracing (Closed-Source Protocols)

When a protocol's rate/price is externally SET rather than computed on-chain, trace the whole control chain before calling it a vulnerability:

```bash
# 1. Find the config/registry contract
cast call $TOKEN "lrtConfig()(address)" --rpc-url $RPC

# 2. Find the oracle/rate-setter via role hash
cast call $CONFIG "getContract(bytes32)(address)" $ROLE_HASH --rpc-url $RPC

# 3. Check whether the rate-setter is EOA or contract
cast code $RATE_SETTER --rpc-url $RPC | wc -c   # <10 bytes = EOA

# 4. If contract, check Safe/multisig threshold + owners
cast call $RATE_SETTER "getThreshold()(uint256)" --rpc-url $RPC
cast call $RATE_SETTER "getOwners()(address[])" --rpc-url $RPC

# 5. Check proxy admin / timelock separately
cast storage $PROXY 0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103 --rpc-url $RPC
cast call $ADMIN "owner()(address)" --rpc-url $RPC
cast call $TIMELOCK "getMinDelay()(uint256)" --rpc-url $RPC
```

**Critical distinction:** a timelock on the ProxyAdmin only protects UPGRADES. It may NOT protect direct rate updates. Always verify whether the rate-update path itself has a delay.

**Interpretation:**
- EOA rate-setter + no timelock = high centralization risk
- 2/4 Safe + no timelock = still centralization risk, but usually not a bounty-eligible bug
- TimelockController + delay on rate path = much safer
- On-chain computed rate = safest

**Bounty caveat:** centralization/trust-assumption findings are usually rejected as informational unless there is a permissionless exploit path.

---

