---
name: hx-anvil-fork-uji
description: 'Use when membuktikan exploit kontrak di fork lokal.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: security
tags: [foundry, anvil, fork, poc, solidity, cheatcode]
triggers: [buktikan exploit kontrak, fork lokal, test tanpa gas]
dependencies: [anvil, cast, forge, jq]
metadata:
  hermes:
    category: security
    tags: [foundry, anvil, fork, poc, solidity, cheatcode]
    related_skills: [hx-poc-flashloan-manipulasi-nav, hx-web-audit-aksesibilitas]
---

# Fork test lokal dengan anvil (bukti exploit tanpa gas mainnet)

Exploit kontrak dibuktikan di **fork** rantai sungguhan: state asli disalin, transaksi kita lokal, saldo
berubah, dan bisa di-`revert` untuk mengulang. Jaringan: **fork lokal** (bukan mainnet), tidak butuh dana —
kecuali fork dari akun yang butuh saldo; pakai `--balance` untuk menyuntik.

Sifat scan: **lokal** (tidak menyentuh jaringan publik kecuali satu RPC baca). Rate limit: 1 RPC/detik.

## When to use

- Ada dugaan bug kontrak yang butuh state nyata (saldo, likuiditas, oracle).
- Perlu PoC yang bisa diulang orang lain tanpa membakar gas.
- Perlu membuktikan klaim "dana bisa diambil" dengan selisih saldo.

Bukan untuk: fork test yang butuh private key produksi (cukup akun anvil), atau pengujian gas.

## Prasyarat

- `anvil`, `cast`, `forge` (Foundry). Cek `anvil --version`; pasang dengan `curl -L https://foundry.paradigm.xyz | bash` lalu `foundryup`.
- RPC gratis untuk fork; taruh di `$RPC`. Jaringan wajib dicatat (base/ethereum/…).
- Akun uji anvil (bawaan) diberi saldo lewat `--balance`.

## Prosedur

1. Nyalakan fork dari blok tetap (blok tetap = hasil bisa diulang). Bentuk pendek: `anvil --fork-url "$RPC@$BLK"`
   (sufiks `@blok` setara `--fork-block-number`; bila keduanya diberi, flag yang menang). Alternatif tanpa anvil: `forge test --fork-url "$RPC"
   --fork-block-number $BLK --fork-state-by-number` bila RPC hanya melayani state per nomor blok (mode nomor melemahkan
   perlindungan reorg dan tidak memakai cache disk):
```bash
BLK=$(cast block-number --rpc-url "$RPC")
anvil --fork-url "$RPC" --fork-block-number $BLK --port 8547 --chain-id 8453 --balance 100 &
sleep 3 && cast block-number --rpc-url http://127.0.0.1:8547
```
2. Catat dua akun anvil (pemanggil + korban), beri saldo bila perlu:
```bash
cast wallet new --json | tee /tmp/akun.json
PK=$(jq -r '.[0].private_key' /tmp/akun.json); ADDR=$(jq -r '.[0].address' /tmp/akun.json)
cast rpc anvil_setBalance "$ADDR" 0x56BC75E2D63100000 --rpc-url http://127.0.0.1:8547
```
3. Simpan titik balik sebelum menyentuh state:
```bash
SNAP=$(cast rpc evm_snapshot --rpc-url http://127.0.0.1:8547 | tr -d '"'); echo "$SNAP" > /tmp/snap
```
4. Ukur saldo **sebelum** exploit (target + pemanggil):
```bash
cast balance "$KORBAN" --rpc-url http://127.0.0.1:8547
cast balance "$ADDR" --rpc-url http://127.0.0.1:8547
```
5. Jalankan exploit (script forge lebih baik; atau `cast send` bertahap):
```bash
forge script script/Exploit.s.sol --rpc-url http://127.0.0.1:8547 --private-key "$PK" --broadcast
```
6. Ukur saldo **sesudah** dan hitung selisih; selisih > 0 pada pemanggil = berhasil:
```bash
cast balance "$ADDR" --rpc-url http://127.0.0.1:8547
```
7. Ulangi dari titik balik untuk memastikan deterministik:
```bash
cast rpc evm_revert "$SNAP" --rpc-url http://127.0.0.1:8547
```
8. Matikan anvil, catat blok fork dan hash transaksi ke laporan.

## Kriteria bukti

- `cast block-number` pada anvil mengembalikan angka yang sama dengan `$BLK`.
- Saldo pemanggil naik, saldo target turun, keduanya terukur di blok lokal.
- Transaksi exploit punya hash dan status `1` (`cast receipt <hash>`).
- `evm_revert` berhasil lalu saldo kembali ke angka sebelum exploit.

## Jebakan

- Fork tanpa `--fork-block-number` bergerak mengikuti rantai → hasil tak bisa diulang.
- `anvil_setBalance` butuh hex; desimal ditolak senyap.
- Kontrak dengan oracle berbasis timestamp butuh `evm_setNextBlockTimestamp`, jangan tunggu jam nyata.
- Proxy/upgradeable: fork bisa memakai implementasi yang berubah; catat alamat implementasi.
- RPC gratis sering memotong `eth_getLogs` besar — pakai potongan kecil di script.
- Di dalam test Foundry, `vm.createSelectFork(url, block)` memilih fork di tengah test; jangan lupa `vm.warp`/`vm.roll` untuk kontrak berbasis waktu.
- `fork_state_by_number = true` hanya untuk RPC yang menolak baca per hash; replay transaksi tetap butuh baca per hash.

## Guardrail

- Hanya di fork lokal; tidak ada private key produksi, tidak ada transaksi mainnet.
- RPC dipakai read-only dan ber-rate rendah (1 req/detik); tidak menyisir seluruh state.
- PoC memakai akun anvil ber-saldo suntikan; dana nyata tidak pernah dipindahkan.
- Setelah uji, `evm_revert` ke snapshot / matikan anvil dan catat blok fork+hash tx untuk reproduksi.

## Verifikasi

- Jalankan `cast chain-id --rpc-url http://127.0.0.1:8547` dan pastikan sama dengan rantai asal (fork, bukan chainId anvil acak).
- Ulangi exploit setelah `evm_revert`; selisih saldo harus identik (deterministik).
- Uji kasus salah: jalankan exploit ke blok sebelum bug diperkenalkan → selisih 0.
- Simpan 3 baris bukti (blok fork, selisih sebelum→sesudah, hash tx) di laporan.

## Rujukan

- `references/lab-anvil.md` — perintah laboratorium lengkap dan pembersihan.
- `references/dorks.md` — dork ABI/selector (≤25 baris).
- `provenance.md` — sumber dan perubahan.

## Sumber diperiksa

- `https://www.getfoundry.sh/guides/fork-testing` — `forge test --fork-url`, `--fork-block-number`, `--fork-state-by-number`, `vm.prank`, `vm.warp`, konfigurasi `foundry.toml` (dibuka 2026-12-21).- `https://www.getfoundry.sh/anvil/forking` — `anvil --fork-url`, sufiks `@<block>`, dan perilaku beberapa fork (dibuka 2026-12-21).
