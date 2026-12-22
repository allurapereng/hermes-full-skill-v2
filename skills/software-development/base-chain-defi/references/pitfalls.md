# Pitfalls

## Pitfalls
1. SwapRouter di Base = stub. Jangan dipake.
2. Jangan kirim ETH ke router. Wrap ke WETH dulu.
3. Test tiny amount dulu (0.0001 ETH).
4. Cek gasUsed + logs — jangan percaya status "success".
5. Gas <50k = swap gagal. Gas 100k-200k = real swap.
6. Setelah 2 gagal beruntun, stop & ganti strategi.
7. Pake web3.py Contract ABI dengan format `{"name":"...","type":"..."}`
8. ParaSwap API balance check bisa fail kalo nodenya beda — coba RPC berbeda kalo dapet "Not enough balance" padahal balance cukup.
9. Universal Router butuh Permit2 approve di `0x000000000022D473030F116dDEE9F6B43aC78BA3`, bukan approve router langsung.
10. Gas cost estimate: deploy contract ~$1-2, execute flash loan ~$0.50-1, simple swap ~$0.05-0.10.
11. Nonce management: web3.py `get_transaction_count` sering ngasih stale nonce. Pake `cast send` atau web3.py `get_transaction_count(W, 'pending')`.
12. `cast balance` returns decimal, not hex. Parsing trap: `int("165278633291496")` = 0.000165 ETH (decimal), `int("165278633291496", 16)` = 0.100530 ETH (WRONG).
14. `pool.swap()` dari EOA selalu gagal — V3 pool callback butuh contract. Jangan coba dari wallet langsung.
15. `sqrtPriceLimitX96 = 0` untuk pool swap selalu revert dengan SPL error. Set ke `sqrtCurrent + 1` (zeroForOne=false) atau `sqrtCurrent - 1` (zeroForOne=true).
16. ParaSwap API /transactions endpoint frequent 500 errors — retry with fresh quote after 3s delay. Sometimes the rate-limit resets, sometimes the API is genuinely down.
17. WETH/USDC fee-tier arb on Base is NOT profitable — combined pool fees (min 0.10%) exceed max cross-tier spread (~0.18%). Need market volatility or altcoin pairs like cbETH (see `flash-loan-arbitrage` skill).
18. **Cross-DEX callbacks differ** — PancakeSwap V3 pools call `pancakeV3SwapCallback` (selector `0x23a69e75`), NOT `uniswapV3SwapCallback`. QuickSwap's callback is unidentified. Before calling any pool's `swap()` from a contract, verify the callback selector via bytecode search first.
19. **SPL error fix** — Always read current sqrt from `slot0()` at execution time and use `sqrt + 1` (zeroForOne=false) or `sqrt - 1` (zeroForOne=true). Never hardcode 0 or MAX_UINT160.

