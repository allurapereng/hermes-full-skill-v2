# Provenance

- Sumber: SunWeb3Sec/DeFiHackLabs, `src/test/2024-09/Shezmu_exp.sol`
  (https://github.com/SunWeb3Sec/DeFiHackLabs/blob/main/src/test/2024-09/Shezmu_exp.sol)
- SHA-256 berkas sumber: `9dbc105d0975497c1369e666f082c9fa0e29aad90c511514a4b73fab699ff246`
- Commit lab yang dipakai: `f29abfbd14ca5203c9c58a42d3730e3b9673e00d`
- Lisensi sumber: Apache-2.0 (repo memuat Apache License 2.0) → skill memakai Apache-2.0.
- Tx insiden: `0x39328ea4377a8887d3f6ce91b2f4c6b19a851e2fc5163e2f83bbc2fc136d0c71`, blok 20.794.865.

Yang diubah dan mengapa:

- PoC 4-langkah digeneralisasi jadi prosedur kelas access-control (prasyarat arsip, blok tetap, kontrol
  negatif, kriteria delta saldo), bukan hanya satu kontrak.
- Ditambah fakta yang tidak ada di PoC: `--fork-url` wajib karena `MAINNET_RPC_URL` diabaikan
  `foundry.toml`, `--fork-block-number` diabaikan `vm.createSelectFork`, dan `mint` ke alamat tanpa kode
  lolos senyap.
- Angka, alamat, dan blok dipertahankan apa adanya.
