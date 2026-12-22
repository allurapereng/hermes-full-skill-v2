# Dork ABI/selector (≤25 baris)
- `cast sig "transfer(address,uint256)"`
- `cast 4byte 0xa9059cbb`
- `curl -s "https://api.openchain.xyz/signature-database/v1/lookup?function=0xa9059cbb"`
- `cast code $KONTRAK --rpc-url "$RPC" | head -c 80`
- `cast storage $KONTRAK 0 --rpc-url "$RPC"`
