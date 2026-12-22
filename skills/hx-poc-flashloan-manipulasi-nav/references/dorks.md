# Dork (≤25 baris)
- `cast call $VAULT "totalAssets()(uint256)" --rpc-url $RPC`
- `cast call $VAULT "convertToAssets(uint256)(uint256)" 1e18 --rpc-url $RPC`
- `cast call $POOL "getReserves()(uint112,uint112,uint32)" --rpc-url $RPC`
- `cast code $VAULT --block $B --rpc-url $RPC | head -c 20`
- `grep -l "flashLoan" ~/.hermes/labs/defihacklabs/src/test/2025-*/*.sol | head`
- `git -C ~/.hermes/labs/defihacklabs log -1 --format=%H`
