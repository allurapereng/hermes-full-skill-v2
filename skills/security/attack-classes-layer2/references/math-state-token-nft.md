# Matematika, state/reward, token mechanics, NFT

## Matematika & presisi
- **Arah pembulatan**: utang ke ATAS, aset pengguna ke BAWAH. `debt = (shares*totalDebt + totalShares - 1)/totalShares`.
- **Mismatch desimal**: asumsi 18 desimal vs token 6 (USDC) / 8 (WBTC) → skala error 1e12.
- **Downcast** `uint96(...)`/`uint128(...)` tanpa cek batas → truncation di jalur deposit.
- **`unchecked { a - b }`** di mana b > a → wrap.
- **Bagi sebelum kali**: `amount/1e18*price` (SALAH) vs `amount*price/1e18`.
- **`type(uint256).max` di perkalian share** → overflow, khususnya di blok unchecked.

## State machine, reward & klaim
- **Accumulator reward tanpa update di transfer**: `_updateReward` wajib di SEMUA jalur yang mengubah `balanceOf` (stake/withdraw/claim/transfer/transferFrom).
- **Snapshot staking**: stake tepat sebelum snapshot, unstake sesudah → seluruh reward satu epoch diambil dengan flash loan (kelas A).
- **claimed mapping kunci salah**: `keccak256(abi.encodePacked(account))` (SALAH) vs `keccak256(abi.encodePacked(index, account, amount))` + `require(!claimed[index])`.
- **Batch claim index duplikat**: `claimBatch(indexes[])` tanpa cek duplikat.
- **Cooldown bypass via transfer**: cooldown per-address, kirim ke address segar (cek `cooldown[tokenId]`, bukan `[msg.sender]`).
- **Vesting cliff**: `if (block.timestamp >= cliff) release()` tanpa cek `released` → klaim ganda; revoke yang tidak menyesuaikan `released`.

## Token mechanics & callback
- **ERC-777 `tokensToSend`**: hook sebelum saldo berkurang → reentrancy implisit tiap send (imBTC, token lama).
- **`onERC721Received`/`onERC1155Received`**: `safeTransferFrom` memanggil receiver sebelum state protokol diupdate.
- **Fee-on-transfer**: catat `amount` padahal diterima `amount - fee` → saldo internal > riil. Cek `balanceOf` sebelum/sesudah.
- **Rebasing** (stETH, AMPL): protokol yang meng-cache `balanceOf` → akuntansi melenceng dua arah.
- **`transfer` return false tanpa revert** (USDT lama): tanpa cek nilai balik, "gagal" dianggap sukses.
- **`decimals()` revert** pada sebagian token.
- **Blacklist/pause**: memasukkan address ke blacklist bisa mematikan withdraw semua orang.
- **Approve race**: `approve` tanpa set 0 dulu.

## NFT & randomness
- **`_safeMint` sebelum increment supply**: callback jalan sebelum `totalSupply++` → mint rekursif melewati batas.
- **Dutch auction pembagian bulat**: `startPrice - (elapsed*drop/duration)` → 0/underflow setelah waktu tertentu.
- **`block.timestamp`/`blockhash` sebagai randomness**: grind; validator bisa geser ±1 detik.
- **Royalty splitter `release`**: transfer ETH lalu update `released[account]` → reentrancy berkali-kali.
- **Auction refund**: `bid` mengembalikan dana penawar sebelumnya sebelum mencatat bid baru → reentrancy.

## Infrastruktur
- **CREATE2 pre-fund**: alamat ber-saldo tapi `cast code` = `0x` → deploy versi sendiri bila salt tertebak. (Detektor kami sempat salah menandai alamat `0x0` — sudah ditambal.)
- **Front-run deployment initialize** (deploy lalu initialize di tx terpisah).
- **`receive()` tanpa akuntansi** → balance naik, invariant jebol.
- **Loop tak terbatas `claimAll`/`distribute`** → tx melebihi block gas limit, dana terkunci.
