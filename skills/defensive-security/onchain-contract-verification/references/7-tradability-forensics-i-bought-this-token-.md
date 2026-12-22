# 7. Tradability Forensics — "I bought this token and cannot sell it"

## 7. Tradability Forensics — "I bought this token and cannot sell it"

Deliver an answer, not a bytecode tour: can it be sold at all, through which path, and what the realistic exit is versus the value the app displays. A wallet's displayed USD/market cap is a *paper* number when the only executable route is a gated or tax-hooked pool.

Order of proof (commands, decoders and the full recipe: `references/unsellable-token-forensics.md`):

1. **Contract-level honeypot check** — simulate `transfer()` with `eth_call` **from real holders** (no signature, no gas needed) at a sell-sized amount. Transfers passing = the ERC20 is not the blocker.
2. **Who actually sells** — `eth_getLogs` on the token with topic2 = the market address, then read each tx's `from` and count distinct callers. A handful of callers doing hundreds of sells = a relayer/operator fleet.
3. **Caller gate** — probe `isWhitelisted(address)` (`0x3af32abf`) on the market for the user's wallet, the app's router and a known relayer, and decode reverts (`0x08c379a0`) for literal gates such as `Caller is not an operator`. Also size the wallet's code (0 bytes = EOA, 23 bytes starting `0xef0100` = EIP-7702 smart account) and its gas balance: no whitelist entry + 0 gas = the user can only trade through the venue's relayer.
4. **Taxed pools** — enumerate the token's Uniswap V4 pools from PoolManager logs and read the `Initialize` payload (fee, tickSpacing, hooks). Tens-of-percent fees or a hook contract mean the UI's "price impact" is tax + shallow depth, i.e. the displayed price is not realizable.

Pitfalls:

- A clean token contract does **not** imply the token is sellable: the gate is usually the venue (whitelist / signed intents / hook tax), not the ERC20.
- Never derive a token's price or depth from the **V4 PoolManager's aggregate balance** — it is a singleton holding every pool on the chain.
- Strip the 4-byte selector before slicing calldata into 32-byte words (`tx.input[10:]`); otherwise every word is shifted 4 bytes and the decode is meaningless.
- Extract the pool key from a REAL successful swap tx instead of brute-forcing `keccak(poolKey)`.

---

