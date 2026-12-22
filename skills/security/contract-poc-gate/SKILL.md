---
name: contract-poc-gate
description: 'Use when a contract PoC must survive triage.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: security
---

# Contract PoC Gate

Jembatan antara "kelas bug yang masih dibayar" dan "bukti yang diterima triager".
Protokol audit lengkap ada di `hajar-kontrak`; katalog pola ada di
`audit-finding-patterns`; skill ini yang memutuskan **PoC ini laku atau tidak**.

## When to Use

- Ada dugaan bug kontrak (accounting, oracle, signature, access, upgrade,
  rounding, MEV) dan harus dibuktikan sebelum menulis laporan.
- PoC sudah ada tapi triager menyebut "theoretical"/"no impact"/"design choice".
- Perlu memilih alat: forge test, halmos, echidna, atau medusa — dan tahu
  kapan masing-masing tidak layak dipakai.

- Bukan untuk: mencari kelas bug dari nol (pakai `hajar-kontrak`) atau katalog pola (`audit-finding-patterns`); skill ini hanya memutuskan PoC laku atau tidak.

## 0. Tulis kalimat klaim lebih dulu (30 detik)

Format wajib: **`[mekanisme] + [tekanan] → [akibat terukur]`**.
Contoh: "`totalAssets()` dihitung dari `balanceOf(this)` + setoran pertama
mendonasi 1e18 → depositor kedua kehilangan 99,9% nilai sahamnya".

Kalau kalimat ini tidak bisa ditulis dengan angka, jangan buka Foundry.

## 1. Tangga bukti (naik satu per satu, jangan lompat)

1. **Unit test forge (deterministik)** — urutan panggilan + angka sebelum/sesudah.
   `forge test --match-test test_PoC -vvv`
2. **Kontrol negatif di run yang sama** — jalur tanpa tekanan (tanpa donasi,
   tanpa jeda waktu, tanpa harga palsu) harus **sukses normal**. Tanpa ini,
   PoC tidak bisa dibedakan dari kontrak yang memang selalu revert.
3. **Invariant/fuzz** — bila bug bergantung pada urutan/state:
   `echidna test/Inv.sol --contract Inv --test-mode assertion --seq-len 100`
   atau `medusa fuzz --config medusa.json`.
4. **Simbolik** — bila butuh bukti "untuk semua input":
   `halmos --contract VaultTest --function check_ --loop 3 --solver-timeout-assertion 60000`.
5. **Fork (hanya bila perlu state mainnet)** — pin blok **sebelum** patch, dan
   sebutkan nomor blok di laporan: `forge test --fork-url $RPC --fork-block-number N`.

Setiap naik tangga, simpan bukti mentah: perintah, keluaran, sha256 berkas hasil.

## 3. Hard gates sebelum laporan

1. **PoC jalan 3×** dengan hasil identik (angka sama, bukan "kadang gagal").
2. **Kontrol negatif lulus** di run yang sama (lihat tangga #2).
3. **Kerugian terkuantifikasi** dalam satuan aset (mis. "20.666,66 token dari
   setoran 1.000", "semua klaim revert setelah underflow").
4. **Tanpa asumsi admin jahat** kecuali program secara eksplisit memasukkan
   privilese sebagai dampak; jalur yang dilaporkan harus bisa ditempuh pengguna
   biasa atau penyerang tanpa kunci.
5. **Bukan duplikat**: cek apakah kelas/kernel matematis yang sama sudah pernah
   dilaporkan ke program itu (satu laporan kami identik dengan laporan lain
   karena memakai `calculate_invariant` yang sama → ditolak duplikat).
6. **Tidak OOS**: DoS/centralization/griefing sering di luar cakupan; baca
   policy sebelum menulis.

## 4. Jebakan (gejala → perbaikan)

- **"PoC hanya assert revert".** Gejala: `vm.expectRevert()` pada panggilan
  kedua. Perbaikan: tunjukkan state berubah/uang berpindah sebelum revert, dan
  tunjukkan jalur normal tetap sukses (kontrol).
- **Halmos meledak / timeout.** Gejala: tidak selesai berjam-jam. Perbaikan:
  batasi `--loop 2..3`, sempitkan `--function check_`, pakai
  `--solver-timeout-assertion 60000`; kalau masih meledak, turun ke echidna.
- **Echidna selalu lulus.** Gejala: 0 pelanggaran pada invariant yang jelas
  rapuh. Perbaikan: pastikan fungsi target publik, set `seq-len` ≥ 50, seed
  corpus dari unit test yang gagal, dan cek invariant-nya bukan tautologi.
- **Medusa tidak menyentuh kontrak.** Gejala: "no contracts deployed".
  Perbaikan: `medusa init` di root proyek lalu `medusa fuzz`; pastikan kontrak
  di `src/` dan ada fungsi tanpa modifier yang bisa dipanggil fuzzer.
- **Mock Chainlink realistis palsu.** Gejala: triager bilang mock tidak mungkin
  terjadi. Perbaikan: ambil nilai nyata dari feed di fork block yang sama, atau
  pakai `stdStorage`/`vm.mockCall` dengan angka on-chain tercatat.
- **Fork setelah patch.** Gejala: bug tidak muncul di fork tapi muncul di
  laporan lama. Perbaikan: `--fork-block-number` sebelum perbaikan, catat di
  laporan, dan sebut commit/tanggal patch.
- **Storage collision palsu.** Gejala: `forge inspect` berbeda tapi tidak ada
  dampak. Perbaikan: buktikan baca-tulis lintas versi (set di V1, upgrade,
  baca lewat V2) dan sebut slot yang bertabrakan.

## 5. Perintah (semua alat ini terpasang di VPS)

```bash
forge --version                                   # 1.9.0
forge inspect src/Vault.sol:Vault storageLayout   # slot per variabel
forge test --match-test test_PoC -vvv             # bukti unit + trace
echidna test/Inv.sol --contract Inv --test-mode assertion --seq-len 100
halmos --contract VaultTest --function check_ --loop 3 --solver-timeout-assertion 60000
medusa init && medusa fuzz --config medusa.json   # 1.5.1
python3 ~/.hermes/skills/security/contract-poc-gate/scripts/poc_scaffold.py --class oracle --contract Vault --out test   # harness awal
```

Tidak terpasang (jangan disebut sebagai jalur kerja): `scribble` (tidak ada CLI),
`aderyn`, `mythril`, `semgrep`, `manticore`, `wake`. Bila perlu:
`pip install mythril` / `cargo install aderyn` — tandai **belum diverifikasi**.

## Referensi

- `references/class-to-invariant.md` — invariant per kelas + bentuk harness.
- `hajar-kontrak` — fase 0–7 dan standar bukti kampanye audit.
- `audit-finding-patterns` / `solidity-invariant-verification` — katalog pola.
- `smart-contract-audit-tooling` — pemakaian slither/halmos di repo besar.

## Sumber

- https://book.getfoundry.sh/ — `forge test`, `--match-test`, `--fork-block-number`, `forge inspect`.
- https://github.com/a16z/halmos — simbolik EVM; opsi `--loop`, `--solver-timeout-assertion`.
- https://github.com/crytic/echidna — fuzz invariant; `--test-mode assertion`, `--seq-len`.
- https://github.com/crytic/medusa — fuzzer berbasis Go; `medusa init`/`medusa fuzz`.

## Verifikasi

- Jalankan `scripts/poc_scaffold.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/2-matriks-kelas-invariant-bukti-poc-yang-dit.md` — 2. Matriks kelas → invariant → bukti → PoC yang DITOLAK
