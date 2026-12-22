# Dork kandidat `mint()` tanpa guard

- `grep -rl "\.mint(" ~/.hermes/labs/defihacklabs/src/test/2025-* | head`
- `grep -rn "lacks access control\|no access control" ~/.hermes/labs/defihacklabs/src/test/202[45]-*`
- `cast call $TOKEN "totalSupply()(uint256)" --rpc-url $RPC`
- `cast call $TOKEN "minter()(address)" --rpc-url $RPC` (kosong/revert = tak ada peran)
- `cast call $TOKEN "owner()(address)" --rpc-url $RPC` lalu bandingkan dengan pemanggil
- `cast 4byte 0x40c10f19` → `mint(address,uint256)` (kenali selector di bytecode/ABI)
- `cast code $TOKEN --block $B --rpc-url $RPC | head -c 20` (pastikan ada kode di blok itu)
- `cast logs --from-block $B --to-block $B --address $TOKEN "Transfer(address,address,uint256)" --rpc-url $RPC | head`
- `git -C ~/.hermes/labs/defihacklabs log -1 --format=%H`
- `ls ~/.hermes/labs/defihacklabs/src/test/202[45]-*/ | grep -i "mint\|vault\|lend"`
