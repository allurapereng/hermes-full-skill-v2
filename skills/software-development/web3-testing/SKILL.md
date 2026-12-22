---
name: web3-testing
description: "Use when testing smart contracts on Hardhat or Foundry."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [web3, solidity, hardhat, foundry, testing, fuzzing]
triggers:
  - "menulis unit test dan integration test smart contract"
  - "menyiapkan mainnet fork untuk menguji interaksi kontrak nyata"
  - "menambah fuzzing, coverage, dan gas limit check"
  - "memasang CI yang menjalankan test tiap commit"
metadata:
  hermes:
    category: software-development
---
# Web3 testing

## When to Use

- Menulis unit test atau integration test smart contract (Hardhat, Foundry, atau keduanya).
- Butuh mainnet fork untuk menguji kontrak nyata (Uniswap, token, protokol) pada block tertentu.
- Mau menambah property-based fuzzing, cek gas limit, coverage, atau gate CI tiap commit.
- Meningkatkan cakupan kontrak yang akan diaudit atau di-deploy.

- Bukan untuk: audit keamanan manual/pencarian kerentanan (pakai `solidity-audit-toolchain`/`defi-security-audit`), menulis kontrak baru dari nol (pakai `nft-standards` atau skill kontrak terkait), atau uji frontend dApp (pakai `browser-testing-with-devtools`).

## Alur kerja

1. Pilih stack: Hardhat (JS/TS, ekosistem plugin) atau Foundry (Solidity-native, cepat, fuzz). Perlu keduanya? Hardhat untuk deployment/verify, Foundry untuk test cepat.
2. Siapkan konfigurasi: `hardhat.config.js` dengan optimizer, jaringan fork, gas reporter; atau `foundry.toml` dengan `[profile.default]` dan `rpc_endpoints`.
3. Tulis test per behavior: happy path, edge boundary, unauthorized caller, event, revert condition.
4. Untuk perubahan state yang saling mempengaruhi: snapshot/revert (`evm_snapshot`/`evm_revert` atau `vm.snapshot`).
5. Fork test: pin `blockNumber` agar deterministik; reset provider sebelum suite.
6. Tambah fuzz/invariant (`forge test` dengan `testFuzz_*`) dan cek gas (`forge test --gas-report`, gas reporter).
7. Ukur coverage (`forge coverage`, `npx hardhat coverage`); target >90% untuk kontrak inti, garis yang tidak masuk akal dikecualikan.
8. Jalankan gate CI: `forge test -vvv` / `npx hardhat test` di setiap commit, gagal = blok merge.

## Perintah nyata

```sh
npx hardhat test
npx hardhat coverage
npx hardhat node
npx hardhat test --network hardhat
npx hardhat run scripts/deploy.js --network localhost
```

```sh
forge init
forge build
forge test -vvv
forge test --match-test testFuzz --fuzz-runs 5000
forge test --fork-url "$MAINNET_RPC_URL" --fork-block-number 15000000 -vvv
forge coverage --report summary
forge snapshot
```

```sh
# cek gas dan ukuran kontrak
forge build --sizes
```

## Konfigurasi contoh (Hardhat)

```js
// hardhat.config.js
require("@nomicfoundation/hardhat-toolbox");
require("@nomiclabs/hardhat-etherscan");
require("hardhat-gas-reporter");
require("solidity-coverage");

module.exports = {
  solidity: {
    version: "0.8.19",
    settings: { optimizer: { enabled: true, runs: 200 } },
  },
  networks: {
    hardhat: {
      forking: { url: process.env.MAINNET_RPC_URL, blockNumber: 15000000 },
    },
  },
  gasReporter: { enabled: true, currency: "USD", coinmarketcap: process.env.COINMARKETCAP_API_KEY },
  etherscan: { apiKey: process.env.ETHERSCAN_API_KEY },
};
```

```js
describe("Complex State Changes", function () {
  let snapshotId;
  beforeEach(async function () { snapshotId = await network.provider.send("evm_snapshot"); });
  afterEach(async function () { await network.provider.send("evm_revert", [snapshotId]); });

  it("Test 1", async function () { /* state changes */ });
  it("Test 2", async function () { /* clean slate */ });
});
```

```js
describe("Mainnet Fork Tests", function () {
  let uniswapRouter, dai;
  before(async function () {
    await network.provider.request({
      method: "hardhat_reset",
      params: [{ forking: { jsonRpcUrl: process.env.MAINNET_RPC_URL, blockNumber: 15000000 } }],
    });
    uniswapRouter = await ethers.getContractAt("IUniswapV2Router", "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D");
    dai = await ethers.getContractAt("IERC20", "0x6B175474E89094C44Da98b954EedeAC495271d0F");
  });
  it("Should swap on Uniswap", async function () { /* test */ });
});
```

## Jebakan

- Fork tanpa `blockNumber` berubah tiap run → test flaky; pin bloknya.
- `evm_revert` mengembalikan state tetapi bukan semua counter/seed; jangan berbagi snapshot antar test.
- `@nomiclabs/hardhat-etherscan` sudah diganti `@nomicfoundation/hardhat-verify` di Hardhat 3 — sesuaikan import.
- Test yang hanya mengecek revert reason bisa lolos tanpa memastikan alasan benar; cek isi error.
- Coverage 100% bukan bukti aman: jalur revert/guard sering tidak teruji secara semantik.
- Fork memakai RPC publik bisa kena rate limit; pakai RPC sendiri atau cache.
- Kontrak dengan `block.timestamp`/`msg.sender` butuh kontrol waktu/akun eksplisit.
- Path `<support-root>/...` dari katalog upstream tidak dibundel di sini; jangan mengklaim sudah menjalankan file yang tidak ada.

## Verifikasi

- `forge test` atau `npx hardhat test` exit 0 dan jumlah test yang lulus sama dengan yang ditulis.
- Jalankan suite 2× (fuzz dengan seed sama) — hasil deterministik.
- Satu test sengaja dirusak harus gagal; kalau tetap hijau, assertion-nya lemah.
- `forge coverage`/`hardhat coverage` menghasilkan laporan nyata, bukan hanya angka di layar.

## Rujukan

- references/asli.md

## Sumber

- https://book.getfoundry.sh/forge/tests
- https://book.getfoundry.sh/forge/fork-testing
- https://hardhat.org/docs
- https://docs.openzeppelin.com/test-helpers
