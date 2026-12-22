# Verifikasi

- Frontmatter: lolos `yaml_check` + `skill_lint`.
- Eksekusi NYATA pada LABBANK: `MAINNET_RPC_URL=https://eth.drpc.org forge test --contracts ./src/test/2025-11/DRLVaultV3_exp.sol -vv`
  → `Suite result: ok. 1 passed; 0 failed` (273,26 s).
- Bukti pergeseran harga: log `WETH Price after swap 865051903` vs `WETH Price after swap 3658` di pool berbeda (rasio ~236.000×).
- Bukti pengurasan: saldo vault USDC `100000000000` → `0`; penyerang memegang 812,95 ETH + 0,2022 WETH (202.213.274.263.176.443 wei).
- Catatan: yETH (2025-12) dicoba lebih dulu dan GAGAL `NotActivated` pada `update_rates` — dipakai sebagai jebakan versi/blok di skill.
