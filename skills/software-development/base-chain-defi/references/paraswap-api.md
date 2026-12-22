# ParaSwap API Reference — Base Chain

Base URL: `https://api.paraswap.io`
Network: 8453

## Rate Limits
Free, no API key needed. ~10 req/min limit.

## Endpoints

### Get Price
```
GET /prices/?srcToken={addr}&destToken={addr}&amount={wei}&srcDecimals={18|6}&destDecimals={18|6}&side=SELL&network=8453&userAddress={wallet}
```
Returns `priceRoute` object with best route across all DEXs.

### Get Transaction
```
POST /transactions/8453
Body: {srcToken, destToken, srcAmount, destAmount, priceRoute, userAddress}
```
Returns `{to, data, value, gas}` — ready to sign & execute.

## Flow
1. Call `/prices` to get quote
2. Call `/transactions` to get tx data
3. Approve `0x93aAAe79a53759cD164340E4C8766E4Db5331cD7` (TokenTransferProxy)
4. Sign & send tx to `tx_data.to` with `tx_data.data`

## Known Working Tokens
- USDC: `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` (6 decimals)
- WETH: `0x4200000000000000000000000000000000000006` (18 decimals)
- AERO: `0x940181a94A35A4569E4529A3CDfB74e38FD98631` (18 decimals)

## Error Handling
- "Not enough <token> allowance given to TokenTransferProxy" → need approve
- "Not enough <token> balance" → wallet doesn't have enough tokens
- 400 Bad Request → check payload format
  
## Notes
- TokenTransferProxy is shared across all ParaSwap users
- One approve per token is enough (set max uint)
- Slippage default 1% (100 basis points)
- ParaSwap aggregates: Uniswap V3, Aerodrome, PancakeSwap, QuickSwap, SushiSwap, etc.
