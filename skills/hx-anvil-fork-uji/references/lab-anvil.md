# Lab anvil lengkap + pembersihan
```bash
BLK=$(cast block-number --rpc-url "$RPC")
anvil --fork-url "$RPC" --fork-block-number $BLK --port 8547 --chain-id 8453 --balance 100 &
sleep 3; cast chain-id --rpc-url http://127.0.0.1:8547   # harus 8453
SNAP=$(cast rpc evm_snapshot --rpc-url http://127.0.0.1:8547 | tr -d '"')
# … exploit …
cast rpc evm_revert "$SNAP" --rpc-url http://127.0.0.1:8547
kill %1
```
