# Harness fork untuk target nyata

Tujuan: menjalankan cacat yang sama seperti POC mock, tapi ke kontrak asli pada blok tertentu.

## Siapkan
```bash
cd /root/ladang-dana/lab-zero            # forge-std sudah terpasang
# foundry.toml wajib: via_ir = true, optimizer = true
forge test --fork-url <RPC-BASE> --fork-block-number <N> -vv
```
RPC Base yang tahan lama: `base-rpc.publicnode.com`, `mainnet.base.org`, `base.drpc.org`, `gateway.tenderly.co/public/base` (arsip penuh: Tatum dengan header `x-api-key`).

## Kerangka test fork
```solidity
contract ForkTest is Test {
    address constant POOL = 0xA238Dd80C259a72e81d7e4664a9801593F98d1c5; // contoh: Aave V3 Base
    function setUp() public { vm.createSelectFork(vm.envString("RPC_BASE"), BLOK); }
    function testCacat() public {
        uint256 sebelum = IERC20(T).balanceOf(address(this));
        // ... aksi ...
        uint256 sesudah = IERC20(T).balanceOf(address(this));
        console2.log("delta", sesudah - sebelum);
        assertGt(sesudah, sebelum, "tidak untung");   // bukti harus DELTA, bukan status
    }
}
```

## Wajib
- `vm.createSelectFork` + **nomor blok tetap** (bisa diulang 3× dengan hasil identik).
- Kontrol negatif: jalankan aksi yang sama pada alamat/skenario yang sudah dipatch → harus gagal.
- Gas fork: `gas_limit` longgar (8–10 juta) untuk liquidationCall/flash loan multi-hop.
- Jangan pakai kunci/tx nyata di tahap ini: fork tidak butuh.

## Kelas yang paling produktif diuji ke target hidup (urutan prioritas)
1. Proxy/akun ber-`initialize` terbuka (butuh TX, bukan eth_call).
2. Vault ERC-4626 tanpa virtual offset → uji 1 wei + donasi.
3. Protokol lending dengan oracle `getReserves()` (bukan TWAP).
4. Callback/hook yang membaca state pool setengah jadi (read-only reentrancy).
5. 4337 `validateUserOp` tanpa verifikasi tanda tangan.
