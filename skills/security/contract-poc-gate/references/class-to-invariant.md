# Kelas → invariant → harness

Tiap bagian: klaim, invariant yang harus pecah, kerangka harness yang bisa
ditempel, dan bentuk bukti angka yang diharapkan. Semua perintah memakai alat
yang terpasang di VPS (forge 1.9.0, halmos 0.3.3, echidna 2.4.0, medusa 1.5.1).

---

## 1. Accounting / share price (ERC-4626, lending, vault)

**Klaim**: depositor berikutnya menerima saham lebih sedikit daripada nilai yang
dia setor, karena `totalAssets()` dibaca dari saldo kontrak (bisa didonasi).

**Invariant**
```
totalAssets() >= sum(balanceOf(u) * pricePerShare)   // tidak ada kebocoran nilai
previewDeposit(x) * previewWithdraw(previewDeposit(x)) >= x - 1 wei
```

**Harness (forge)**
```solidity
function test_PoC_donationInflation() public {
    address a1 = address(0xA11CE); address a2 = address(0xB0B);
    vm.deal(a1, 1 ether); vm.deal(a2, 1 ether);
    // 1. depositor pertama: 1 wei
    vm.startPrank(a1); asset.approve(address(v), 1); uint s1 = v.deposit(1, a1); vm.stopPrank();
    // 2. donasi langsung -> totalAssets naik tanpa nambah share
    asset.transfer(address(v), 1_000e18);
    // 3. depositor kedua: 1e18, dapat berapa share?
    vm.startPrank(a2); asset.approve(address(v), 1e18); uint s2 = v.deposit(1e18, a2); vm.stopPrank();
    uint out = v.redeem(s2, a2, a2);
    emit log_named_uint("shares2", s2);
    emit log_named_uint("assets back", out);
    assertLt(out, 1e18, "depositor kedua dirugikan");  // KONTROL: tanpa donasi, out == 1e18
}
```
**Bukti angka**: "setor 1e18 → kembali 0,000…e18; tanpa donasi kembali 1e18".
Jalankan versi kontrol (tanpa `asset.transfer`) di test yang sama.

---

## 2. Cost basis / fee accrual

**Invariant**: `totalAssets() == sum(principal) + accruedFees - losses`, dan
`sum(feesOwed)` tidak pernah melebihi aset nyata.

**Harness**: echidna assertion test dengan dua aksi berlawanan (deposit/withdraw,
harvest/claim) dan `seq-len 100`. Assertion di fungsi `assert_*`:

```solidity
function assert_accounting() public view {
    assert(v.totalAssets() >= v.sumPrincipal());
    assert(v.sumFeesOwed() <= v.assetBalance());
}
```
```bash
echidna test/Inv.sol --contract Inv --test-mode assertion --seq-len 100 --corpus-dir corpus
```

---

## 3. Oracle: spot vs TWAP, staleness, confidence

**Klaim A (manipulasi)**: protokol memakai harga spot pool yang bisa digeser
flash loan dalam satu transaksi.
**Klaim B (stale)**: `updatedAt` tidak diperiksa; harga 3 hari lalu dipakai untuk
likuidasi/harga saham.

**Invariant**
```
untuk semua state: hargaKeputusan == median/TWAP berjendela, bukan spot
updatedAt >= block.timestamp - heartbeat  OR  revert
answer > 0 && (block.timestamp - updatedAt) <= heartbeat
```

**Harness B (forge, tanpa fork)**
```solidity
function test_PoC_stalePrice() public {
    mockAgg.setRoundData(1, 1_000e8, block.timestamp - 3 days);   // harga basi
    vm.warp(block.timestamp);
    uint before = vault.sharePrice();
    vault.liquidate(borrower);                                     // tetap jalan?
    assertLt(vault.sharePrice(), before);                          // kerugian pengguna
    // KONTROL: setRoundData fresh -> harga tidak berubah
}
```
**Harness A (fork)**: `vm.createSelectFork($RPC, N)` dengan N sebelum patch; flash
loan dari pool nyata; ukur profit `balanceOf(this)` akhir > awal. Sertakan
nomor blok di laporan.

**PoC ditolak**: mock yang "tidak mungkin terjadi" (harga negatif, `updatedAt`
masa depan), atau manipulasi spot tanpa menunjukkan jalur eksekusi yang memakai
harga itu.

---

## 4. Signature replay & domain separation

**Invariant**: signature hanya sah sekali untuk tuple
`(signer, nonce, chainId, verifyingContract, payload)`.

EIP-712 domain yang benar (semua field wajib ada dan dipakai):
```solidity
bytes32 domain = keccak256(abi.encode(
    keccak256("EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)"),
    keccak256(bytes(name)), keccak256(bytes("1")), block.chainid, address(this)
));
```

**Harness**
```solidity
function test_PoC_replaySameChain() public {
    (uint8 v, bytes32 r, bytes32 s) = vm.sign(key, digest);
    target.execute(payload, v, r, s);                      // pertama: sukses
    vm.expectRevert();                                     // KONTROL: replay harus gagal
    target.execute(payload, v, r, s);
}
function test_PoC_crossChain() public {
    vm.chainId(1);         bytes32 d1 = target.digest(payload); // pakai tanda tangan ini
    vm.chainId(137);       target2.execute(payload, v, r, s);   // bocor ke chain lain?
}
```
**PoC ditolak**: domain sudah memuat `chainid` + `verifyingContract` dan nonce
naik (itu perilaku benar), atau hanya assert revert tanpa menunjukkan aksi
istimewa yang berhasil dua kali.

---

## 5. Access-control drift

**Invariant**
```
hanya pemegang role X bisa memanggil f(); role tidak bisa memberi dirinya sendiri
initialize() hanya sekali; implementation tidak bisa di-initialize
```

**Harness**: halmos mencari jalur non-admin yang mencapai fungsi istimewa.

```solidity
function check_no_unauthorized_mint() public {
    vm.prank(attacker);
    try token.mint(attacker, 1e18) { assert(false); } catch {}
}
```
```bash
halmos --contract AccessTest --function check_ --solver-timeout-assertion 60000
```
**PoC ditolak**: `DEFAULT_ADMIN` diasumsikan jahat, atau `_disableInitializers()`
sudah ada di constructor implementation.

---

## 6. Upgrade & storage collision

Formula ERC-7201 (terverifikasi dari EIP-7201):
`erc7201(id) = keccak256(keccak256(id) - 1) & ~0xff`
(di Solidity: `keccak256(abi.encode(uint256(keccak256(bytes(id))) - 1)) & ~bytes32(uint256(0xff))`).

**Langkah bukti**
```bash
forge inspect src/V1.sol:V1 storageLayout
forge inspect src/V2.sol:V2 storageLayout
```
Lalu test lintas versi: set `slot0` lewat V1, `upgradeTo(V2)`, baca lewat V2,
tunjukkan nilai yang seharusnya berbeda menjadi tertimpa.
**PoC ditolak**: V2 memakai namespaced storage ERC-7201 atau `__gap` yang benar
(tidak ada tabrakan), atau hanya "layout berbeda" tanpa dampak baca-tulis.

---

## 7. Rounding / dust / fee-on-transfer

**Invariant**
```
pembulatan selalu menguntungkan protokol/pengguna sesuai spesifikasi, dan
akumulasi 1000 operasi tidak menghasilkan drift > 1e-6 dari nilai awal
sum(balanceOf) + sum(fees) == totalAssets  untuk token fee-on-transfer
```

**Harness**: loop 1000 deposit/withdraw kecil, bandingkan `sum` vs `totalAssets`.
Token FoT: uji dengan mock yang memotong 1% saat `transferFrom` — banyak protokol
mencatat `amount` bukan `amount diterima`.

**PoC ditolak**: selisih 1 wei sekali (dust biasa), tanpa akumulasi, tanpa
keuntungan pihak tertentu.

---

## 8. MEV-adjacent logic

**Invariant**: `slippage` dan `deadline` benar-benar mengikat, dan urutan
transaksi tidak bisa mengubah hasil lebih dari batas yang dideklarasikan.

**Harness**: forge test dengan `vm.prank(searcher)` menyisipkan swap sebelum
transaksi korban (sandwich), ukur selisih hasil korban vs `minAmountOut`.

**PoC ditolak**: slippage 0 tapi fungsi bukan untuk pengguna (mis. admin rebalance),
atau tanpa jalur yang bisa dipanggil penyerang.

---

## Tabel bukti angka (format laporan)

| Bukti | Contoh format yang diterima |
|---|---|
| Kerugian aset | "setor 1.000 token → kembali 20.666,666666666652249500 (assertEq tercatat)" |
| DoS state | "klaim ke-2 revert underflow: `totalRewards -= _reward` (baris N)" |
| Aksi istimewa berulang | "signature sama dipakai 2× untuk mint, mint ke-2 sukses" |
| Klasifikasi | "duplikat STONFISC-206: kernel `calculate_invariant` sama" |

Angka harus datang dari keluaran alat (assert/log), bukan dari perhitungan tangan
di laporan.
