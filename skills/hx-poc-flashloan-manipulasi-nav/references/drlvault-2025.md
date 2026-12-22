# Insiden DRLVault V3 (2025-11)

- Berkas PoC: `src/test/2025-11/DRLVaultV3_exp.sol` (LABBANK), sha256 7cad7a572dd3881628bd934c98c1ad005479c4f183af6d158fedd870b6154a58
- Blok fork: 23769387 - 1
- Flashloan: Morpho, 13.980.773 USDC; swap lewat DEX router; aset: USDC/WETH
- Urutan: flashLoan → swap (geser harga) → deposit/redeem vault → swap balik → bayar pinjaman
- Bukti eksekusi: `Suite result: ok. 1 passed` (273,26 s)
