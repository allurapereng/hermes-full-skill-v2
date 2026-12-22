# Nuxaris SOL ↔ CC ERC20 Flow (Deposit-Address Model)

Discovered Aug 14 2026 while fixing "can SOL come back to the Nuxaris wallet per account?"

## The critical discovery

`POST /api/bridge/order/canton` rejects any route that touches SOL:

```
400 {"error":"Token SOL.solana is not on a Canton chain — use POST /order/erc20 instead"}
```

So `createOrder()` must route by token:
- Either leg is non-Canton (SOL.solana, ETH.base, ...) → `POST /api/bridge/order/erc20` with body `{tokenA, tokenB, amount, destinationAddress}` (NO userPartyId, NO prepare/sign/execute).
- Pure Canton → `POST /api/bridge/order/canton` with `{tokenA, tokenB, amount, userPartyId, destinationAddress}` (prepare → sign → execute as before).

## SOL→CC live response (real, premium account)

```json
{
  "orderId": "e7fc80e5-...",
  "walletAddress": "443ze8QrAP493JNwpUyy124ESRLo7K2oaDiUrJPp7p6B",
  "direction": "solana_to_canton",
  "isProvided": true,
  "sourceChain": "solana",
  "network": "mainnet",
  "expiresAt": "2026-08-14T17:51:02.827Z",
  "quote": {
    "amountIn": 0.02,
    "amountOut": 15.527262,
    "limits": {"minAmount": 0.013226, "maxAmount": 0.39818, "symbol": "SOL", "minAmountUsd": 1, "maxAmountUsd": 30.11},
    "fees": {"bridgeFee": {"percent": 0, "usd": 0, "standardPercent": 0.1, "premiumApplied": true}, "totalFeesUsd": 0, "totalFeesPercent": 0},
    "effectiveRate": 776.363076,
    "estimateTime": 1
  }
}
```

Key facts:
- `walletAddress` is a **Solana deposit address** the API assigns per order. The real flow is deposit-address, NOT Phantom wallet-approve.
- `premiumApplied: true` + `bridgeFee.percent: 0` proves the premium waive ($0 fee) on SOL→CC for premium accounts; standard would pay `standardPercent: 0.1`.
- SOL→CC limits: min 0.013226 SOL, max 0.39818 SOL (~$1 to ~$30.11).
- `expiresAt` ~30 min after creation — deposit must arrive before expiry.

## Correct SOL→CC execution in the bot

1. `createOrder('SOL.solana', 'CC.canton', amount, partyId, partyId, token)` → returns order with `walletAddress`.
2. `sendSolanaSol(username, order.walletAddress, amount)`:
   - `getSolanaKeypair(username)` — rebuilds `Keypair.fromSecretKey(Buffer.from(privateKey, 'base64'))` from `config/solana-wallets.json` (privateKey stored base64, 64 bytes).
   - Check balance via `conn.getBalance(from.publicKey)` vs `lamports + ~5000` fee; throws `"SOL balance tidak cukup: butuh X SOL, punya Y SOL"` otherwise.
   - `SystemProgram.transfer({fromPubkey, toPubkey, lamports})` → `conn.sendTransaction(tx, [from])` → `conn.confirmTransaction(sig, 'confirmed')`.
3. API detects deposit → `confirming → sending → completed` → CC lands in account's Nuxaris wallet (partyId).

CC→SOL (the other direction) is also `/order/erc20`: create order with `destinationAddress` = the account's Solana wallet address; API pulls CC from Nuxaris and sends SOL to that address (no on-chain send needed from bot side).

## Auto-detect saldo (pinter cek saldo)

- `refreshAccountState` now also sets `st.solBalance` via `getSolanaBalance(solWallet.address)` (RPC, read-only).
- `determineSwapDirection`: CC > 0 → CC route; CC == 0 && SOL > 0 → SOL→CC; both 0 → `null` (mainLoop logs "skip: CC kosong & SOL kosong — gak ada yang bisa di-swap").
- `isSwapWorthwhile` for SOL→CC: `balSOL >= 0.0132` (API min), not "assume layak".

Verified matrix:
| CC | SOL | direction |
|----|-----|-----------|
| 0 | 0 | null (skip) |
| 0 | 0.1 | SOL→CC |
| 100 | 0.1 | CC→SOL |

## Gotchas

- `getSolanaKeypair` address must match the wallet address shown in the dashboard — quick sanity check: `kp.publicKey.toBase58()` length 32–44.
- `depositWalletAddress` is recorded in the ledger entry so a failed swap is auditable.
- The old code (pre-fix) sent ALL routes to `/order/canton` and SOL→CC failed with the 400 above; the old `executeSwap` also tried prepare/sign/execute for SOL routes which is wrong — erc20 orders have no prepare/sign/execute step.
- Rate limiting (429) is common after a restart because refreshAccountState now does an extra RPC call per account per cycle; `ensureValidToken` retries with 5s backoff and premium heals itself.
