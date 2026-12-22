# Cross-chain, bridge, kriptografi, dan access control

## Bridge / cross-chain
- **Replay tanpa chainId/scratch**: `keccak256(abi.encode(recipient, amount, nonce))` (SALAH) vs tambahkan `block.chainid` + `address(this)`. Cek juga `lzReceive` tanpa `trustedRemote[srcChainId]`.
- **Pola Nomad**: `confirmAt[0x0]` tidak di-set → `prove()` dengan root nol + leaf sembarang lolos.
  ```bash
  cast call $BRIDGE "confirmAt(bytes32)(uint256)" 0x00..00   # 0 = belum di-set = celah
  ```
- **Asimetri mint/burn**: deposit 1 signature, withdraw 3 (atau sebaliknya) → pakai jalur yang validasinya lebih lemah. Bandingkan jumlah `require`/`ecrecover`.
- **Rate limit per-tx**: kalau counter direset di akhir tx, satu tx bisa dipecah jadi ratusan operasi.
- **refund + msg.value**: refund sebelum mencatat deposit → reentrancy klasik.

## Kriptografi & signature
- **Malleability ECDSA**: tanpa batas `s <= secp256k1n/2`, satu signature bisa dipakai dua kali (`s` dan `n-s`).
- **ecrecover → address(0)**: kalau `v` di luar {27,28}, return 0; tanpa `require(signer != address(0))` dan owner juga 0 → siapa pun jadi owner.
- **Prefix kebingungan**: `eth_sign` vs `personal_sign` vs EIP-712 — pastikan `ECDSA.toEthSignedMessageHash` konsisten.
- **ERC-1271 palsu**: `isValidSignature` balas `0x1626ba7e` tanpa `ECDSA.recover` → signature apa pun diterima. Uji: `cast call $WALLET "isValidSignature(bytes32,bytes)(bytes4)" 0x00..00 0x`.
- **Permit griefing**: `permit` menandai nonce terpakai sebelum transferFrom → penyerang pakai duluan dengan amount 0.
- **EIP-712 lemah**: tanpa chainId/verifyingContract, atau typeHash yang bisa ditumbuk.

## Access control, proxy & upgrade
- **initialize bisa dipanggil ulang**: guard `require(owner == 0)` saja + `renounceOwnership` → siapa pun bisa ambil alih.
  ```bash
  cast call $T "owner()(address)"      # 0x0 -> kandidat
  cast call $T "initialized()(bool)"   # true tapi owner 0x0 -> jalan juga
  ```
- **ProxyAdmin milik EOA**: `cast call $T "admin()(address)"` → `cast call $ADMIN "owner()(address)"`. Kalau EOA + tanpa timelock → `upgradeToAndCall(malicious, "")` + `sweep()` = takeover total (kelas A, potensi terbesar).
- **Collision selector** di proxy/diamond: `cast selectors $T`, cari duplikat.
- **Storage collision delegatecall**: wallet `execute` yang delegatecall ke sembarang alamat → kontrak jahat menulis slot 0 (owner).
- **selfdestruct force-feed** (pra-Cancun): paksa ETH ke kontrak yang menganggap `balance == total deposit`.
- **sweep/rescue tanpa filter**: pembersih yang bisa menarik principal, bukan cuma token nyasar.
