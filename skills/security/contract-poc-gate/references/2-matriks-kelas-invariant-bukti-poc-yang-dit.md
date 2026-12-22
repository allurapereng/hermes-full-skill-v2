# 2. Matriks kelas → invariant → bukti → PoC yang DITOLAK

## 2. Matriks kelas → invariant → bukti → PoC yang DITOLAK

Detail per kelas (termasuk invariant mana yang harus pecah dan bentuk harness)
ada di `references/class-to-invariant.md`.

| Kelas | Invariant yang harus dilanggar | Alat bukti | PoC ditolak bila |
|---|---|---|---|
| Accounting / share price | `convertToAssets(totalAssets) >= sum(saldo pengguna)` atau monotonicity harga saham | forge unit + echidna assertion | hanya assert revert; tanpa kontrol depositor normal; tanpa selisih terkuantifikasi |
| Cost basis / fee accrual | `totalAssets == principal + feesOwed` setelah harvest berulang | echidna (`seq-len 100`) | butuh admin jahat (`onlyOwner`) tanpa jalur pengguna |
| Oracle spot | `harga yang dipakai != TWAP` dan eksekusi untung dari selisih itu | forge fork + flash loan | fork di blok setelah patch; hanya menaikkan harga tanpa kerugian terukur |
| Oracle staleness/confidence | `now - updatedAt <= heartbeat && answer > 0` dilanggar saat keputusan dana | forge `vm.warp` + mock aggregator | mock tidak meniru `latestRoundData` asli; protokol sudah cek `updatedAt` |
| Signature replay | signature sah **sekali** per (signer, nonce, chainId, verifyingContract) | forge: `vm.chainId`, dua deployment | domain EIP-712 sudah memuat `chainId`+`verifyingContract` dan nonce naik (bukan bug) |
| Access-control drift | hanya role X bisa aksi Y, dan role tidak bisa memberi dirinya sendiri | forge + halmos (jalur non-admin) | asumsi `DEFAULT_ADMIN` jahat; `_disableInitializers()` ada |
| Upgrade/storage | slot V1 tidak bertabrakan dengan V2 | `forge inspect ... storageLayout` + test baca-tulis | V2 memakai ERC-7201/`__gap` benar |
| Rounding/dust | arah pembulatan tidak menguntungkan pengguna pada operasi berulang | echidna + loop 1000× | hanya selisih 1 wei sekali; tanpa akumulasi |

