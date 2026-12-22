---
name: hx-poc-access-control-mint-tanpa-guard
description: 'Use when mint/state-changer kontrak tanpa modifier akses.'
version: 1.1.0
author: kurasi-hermes
license: Apache-2.0
category: security
tags: [solidity, access-control, mint, foundry, fork, defi]
triggers: [mint tanpa onlyOwner, access control hilang, fork mainnet exploit, shezmu]
dependencies: [forge, cast, docker, git]
metadata:
  hermes:
    category: security
    tags: [solidity, access-control, mint, foundry, fork, defi]
    related_skills: [hx-anvil-fork-uji, hx-poc-flashloan-manipulasi-nav]
---

# Access control hilang pada `mint()` → cetak agunan → pinjam habis

Kelas bug: fungsi pengubah state (paling sering `mint`, kadang `burn`/`setCollateral`/`sync`) tidak punya
`onlyOwner`/`onlyRole`/`onlyMinter`. Penyerang mencetak agunan dari udara, menyetorkannya sebagai jaminan,
lalu meminjam seluruh likuiditas kolam dan membawa hasilnya. Bukan bug oracle: harga tidak digeser, hanya
jumlah agunan yang dipalsukan.

Lingkungan: **fork mainnet blok tetap** (Ethereum). Tanpa modal, tanpa flashloan, tanpa kunci privat.
Contoh terverifikasi: Shezmu, 2024-09, blok 20.794.864.

## When to use

- Kontrak token/agunan punya `mint(address,uint256)` yang bisa dipanggil siapa saja (tanpa modifier, atau
  modifier yang mengecek peran yang sudah dipegang penyerang).
- Kontrak yang sama dipakai sebagai jaminan di vault/lending (`addCollateral` + `borrow`).
- Perlu bukti saldo berubah, bukan sekadar pembacaan kode.

Bukan untuk: oracle/TWAP yang digeser, share-accounting vault, atau `initialize()` yang bisa di-front-run.

## Prasyarat

- LABBANK ter-clone (`~/.hermes/labs/defihacklabs`), PoC `src/test/2024-09/Shezmu_exp.sol`.
- `forge --version` dan `cast` tersedia; RPC **arsip** (`https://eth.drpc.org`). Endpoint publik lain
  (publicnode) membalas 403 untuk blok arsip.
- Blok fork tetap: **20.794.864** (satu sebelum tx serangan 0x39328e…6d0c71). Blok ini hardcoded di PoC.
- `cast code <token> --block 20794864 --rpc-url "$RPC"` harus mengembalikan bytecode; kosong = RPC non-arsip.

## Prosedur

1. Buktikan endpoint arsip dan blok target hidup (jangan lanjut bila kosong):
```bash
cd ~/.hermes/labs/defihacklabs
RPC=https://eth.drpc.org
cast code 0x641249dB01d5C9a04d1A223765fFd15f95167924 --block 20794864 --rpc-url "$RPC" | head -c 20
cast block 20794864 --rpc-url "$RPC" | grep -E '^(number|hash)'
```
2. Jalankan PoC apa adanya. `--fork-url` WAJIB: `MAINNET_RPC_URL` di shell tidak dibaca `foundry.toml`
   repo ini (alias `mainnet` masih menunjuk blastapi), jadi tanpa flag RPC env diabaikan.
```bash
forge test --contracts ./src/test/2024-09/Shezmu_exp.sol --fork-url "$RPC" -vv
```
3. Baca urutan serangan (4 panggilan): `mint` → `approve` → `addCollateral` → `borrow` → `transfer`.
```bash
sed -n '38,66p' src/test/2024-09/Shezmu_exp.sol
```
4. Catat delta saldo: log `Attacker Before/After exploit ShezUSD Balance` dari `basetest.sol` (modifier
   `balanceLog`). Profit bersih = `After − Before`, tanpa fee karena tak ada pinjaman.
5. Ulangi sekali lagi dengan perintah identik; angka dan gas harus sama (fork tetap = deterministik).
6. Kontrol negatif: salin PoC, ganti blok ke 20.600.000 (sebelum deploy), jalankan — harus FAIL.
```bash
sed 's/20794865 - 1/20600000/; s/contract Shezmu is/contract ShezmuNeg is/' \
  src/test/2024-09/Shezmu_exp.sol > src/test/2024-09/Shezmu_neg_tmp.sol
forge test --contracts ./src/test/2024-09/Shezmu_neg_tmp.sol --fork-url "$RPC" -vv
rm src/test/2024-09/Shezmu_neg_tmp.sol
```
7. Untuk kontrak lain: ganti alamat token/vault + blok, pertahankan urutan; jangan ubah alamat jadi
   variabel env supaya hasil bisa dibandingkan antar-jalan.

## Kriteria bukti

- `[PASS] testExploit()` dan `Suite result: ok. 1 passed; 0 failed`, gas identik di dua jalan.
- Saldo token penyerang naik dari 0 ke jumlah besar yang tak berasal dari transfer masuk
  (contoh nyata: 98.999.168.398,02 ShezUSD).
- `totalSupply` token naik sebesar amount `mint` (bukan hasil `transfer`) — cek dengan `cast call`
  `totalSupply()` sebelum vs sesudah, atau bandingkan log.
- `borrow` berhasil tanpa jaminan nyata: saldo vault turun, saldo penyerang naik.
- Kontrol negatif pada blok pra-deploy FAIL dengan `Contract … does not exist on active fork`.

## Jebakan

- RPC non-arsip mengembalikan `0x` tanpa galat; `setUp` tetap jalan dan `mint` ke alamat kosong
  **berhasil senyap** (call ke EOA), jadi kerusakan baru terlihat di `borrow`.
- `--fork-block-number` diabaikan karena PoC memakai `vm.createSelectFork("mainnet", blok)`; blok harus
  diubah di berkas, bukan lewat flag.
- `MAINNET_RPC_URL` diabaikan (`foundry.toml` hardcode blastapi); selalu `--fork-url`.
- Blok harus satu sebelum tx serangan. Blok tx itu sendiri sudah memuat state pasca.
- SWC-105 mencakup lebih dari `mint`: `withdraw`, `setFee`, `upgrade`, `pause`, `transferOwnership` tanpa modifier juga masuk kelas yang sama — sapu semuanya, bukan hanya mint.
- `mint` tanpa guard sering disalahartikan sebagai "by design" — buktikan dengan `totalSupply` yang
  melompat, bukan hanya saldo penyerang.
- Jangan pakai kunci produksi: cukup `cast`/`forge`; PoC memakai `vm` cheatcode, bukan akun nyata.

## Verifikasi

- Frontmatter lolos `python3 yaml_check.py --berkas <path>` dan `skill_lint` tanpa masalah untuk skill ini.
- Eksekusi nyata: `Suite result: ok. 1 passed; 0 failed` (lihat `verification.md`).
- Dua jalan berurutan menghasilkan gas 696213 dan profit 98999168398.02 identik.
- Kontrol negatif blok 20.600.000 → `[FAIL: Contract 0x641249…7924 does not exist on active fork]`.
- `cast code` pada blok target tidak kosong (prasyarat arsip benar).

## Rujukan

- `references/shezmu-2024.md` — alamat, blok, urutan panggilan, angka.
- `references/dorks.md` — cara menyaring kandidat `mint` tanpa guard (≤25 baris).
- `provenance.md` — sumber PoC, SHA-256, lisensi Apache-2.0, apa yang diubah.

## Sumber diperiksa

- `https://getfoundry.sh/reference/cheatcodes/create-select-fork` — `createSelectFork(urlOrAlias, blockNumber)` membuat sekaligus memilih fork, default `latest`, mengembalikan `forkId`; varian `txHash` memutar ulang tx sebelumnya (dibuka 2026-12-21).
- `https://www.evmsmart.com/vulnerabilities/unprotected-access-control` — kelas SWC-105 / OWASP SC01: fungsi public/external yang mengubah state (mint, pause, withdraw, upgrade, setFee, transferOwnership) tanpa modifier bisa dipanggil siapa saja; `mint` tanpa guard = faucet publik (dibuka 2026-12-21).
