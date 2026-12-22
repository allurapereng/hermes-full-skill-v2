---
name: solidity-invariant-verification
description: "Use when Scribble + Echidna/Medusa invariant fuzz."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, solidity, fuzzing, echidna, medusa, scribble, invariant]
triggers:
  - "tulis invariant Solidity lalu fuzz dengan Echidna/Medusa"
  - "instrumentasi kontrak pakai anotasi Scribble"
  - "k-invariant AMM dan totalSupply bocor saat fuzz"
dependencies: [echidna, medusa, scribble, foundry, solc]
metadata:
  hermes:
    category: defensive-security
    tags: [solidity, fuzzing, invariant, echidna, medusa]
    related_skills: [smart-contract-audit-tooling, formal-verification-tooling, manual-review-engine]
---

# Solidity Invariant Verification

Pipeline **Scribble (anotasi) → instrumentasi → Echidna/Medusa (fuzz properti)** untuk verifikasi
berbasis properti pada kontrak Solidity. Basis: metodologi Consensys Diligence.

Versi yang dipakai saat ditulis (2026-12): `scribble v0.7.10`, `echidna v2.4.0`, `medusa v1.5.1`,
`halmos v0.3.3`, `foundry v1.11.0`. Cek ulang dengan `echidna --version` / `medusa --version`.

## When to use

- Kontrak punya properti yang harus selalu benar (`k = reserveA*reserveB`, `totalSupply == Σ balance`,
  `fee ≤ batas`, `totalAssets == Σ assets`) dan perlu diuji di banyak urutan panggilan.
- Butuh harness stateful sebelum audit manual; mencari bug akuntansi/AMM yang lolos detektor statis.
- Ingin cross-validasi dua backend fuzz atas properti yang sama (Echidna vs Medusa).
- Ingin mengecek apakah anotasi `if_succeeds`/`invariant` Scribble masih valid setelah refactor.

Bukan untuk: pembuktian simbolik tanpa sampling (pakai `formal-verification-tooling`); audit alur
logika manual (pakai `manual-review-engine`); pipeline detektor otomatis (pakai
`smart-contract-audit-tooling`); audit ekosistem non-EVM.

## Langkah kerja

1. **Definisikan dulu, sebelum membaca kode (Step 0, gaya CD):**
   - **Actors**: user, operator, guardian, governor, oracle, keeper.
   - **Trust model**: siapa dipercaya untuk apa, batasnya di mana.
   - **Invariants**: properti matematis yang WAJIB selalu benar (tulis sebagai daftar bernomor).
   - **State machine**: diagram siklus hidup + checklist per transisi.
2. **Tulis harness** di `test/invariant/<Nama>.invariant.t.sol`: warisi target, hardcode konstruktor,
   pisahkan *action* (fungsi yang mengubah state) dari *property* (`invariant_*` claim).
3. **Tulis anotasi Scribble** pada fungsi sumber bila properti berlaku lokal (pre/post-condition,
   `if_succeeds`, `invariant`), lalu instrumentasi dengan `--arm`.
4. **Jalankan fuzz** Echidna atau Medusa dengan seed tetap dan `--test-limit` eksplisit.
5. **Lihat coverage** (Medusa: `corpus/coverage/coverage_report.html` + `lcov.info`), arahkan
   manual review ke jalur yang belum tersentuh.
6. **Shrink & buktikan**: simpan sequence penelepon yang gagal, ulangi dengan `--seed` sama,
   lalu jadikan test regresi Foundry.

## Perintah kunci

```bash
# 1. Instrumentasi anotasi Scribble (mode files + arm/disarm)
npx scribble src/Contract.sol --arm \
  --instrumentation-metadata-file .scribble.json \
  --path-remapping "@openzeppelin/contracts/=lib/openzeppelin-contracts/contracts/" \
  --base-path .
npx scribble src/Contract.sol --disarm \
  --instrumentation-metadata-file .scribble.json

# 2. Echidna: properti `echidna_*` / `invariant_*`, aksi terpisah
echidna test/invariant/Vault.invariant.t.sol --contract VaultInvariant \
  --config echidna.yaml --test-limit 50000 --seq-len 100 --corpus-dir corpus --seed 0x1234

# 3. Medusa: flag yang benar (config JSON)
medusa fuzz --config medusa.json --test-limit 100000 --seq-len 50 --workers 10

# 4. Coverage Medusa (default menulis corpus/coverage/)
ls corpus/coverage/ && python3 -m http.server 8000 --directory corpus/coverage

# 5. Versi alat
echidna --version; medusa --version; npx scribble --version
```

`echidna.yaml` minimal:

```yaml
testMode: assertion
prefix: invariant_
seqLen: 100
testLimit: 50000
shrinkLimit: 5000
corpusDir: corpus
```

## Pola invariant penting

- **AMM k-invariant (bug paling umum):** `k = poolReserveUsdc * poolReserveAsset` harus dicek
  **setelah setiap perubahan reserve** — `openLong/openShort`, `closePosition` (kedua cabang),
  `liquidate` (kedua cabang), `addLiquidity/removeLiquidity`.
- **LP share protection:** selalu `burn`/mint `MINIMUM_LIQUIDITY` ke alamat mati di konstruktor;
  tanpa itu LP pertama bisa menarik seluruh pool (pola Uniswap V2).
- **Akuntansi:** `totalSupply == Σ balanceOf`, `totalAssets == Σ userAssets + fees`,
  `totalX` dinaikkan setiap kali fee dipotong.

## Jebakan

1. **Echidna `property` mode**: `echidna_*` yang punya argumen → abort. Pisahkan aksi dari properti.
2. **Argumen konstruktor**: pakai kontrak pembungkus yang mewarisi target dengan argumen hardcode.
3. **Scribble + `via_ir`**: kontrak besar bisa >5 menit; uji pada harness terisolasi dulu.
   Sejak v0.6 anotasi tanpa `#` (mis. `/// if_succeeds ...`) diabaikan — pakai `/// #if_succeeds ...`.
4. **Batas fuzz Foundry harus menghormati asumsi kontrak**: jika saldo `uint104` dan ada blok
   `unchecked`, input yang membuat `balance + input > type(uint104).max` memicu
   `SafeCastOverflowedUintDowncast` — itu masalah BOUNDS tes, bukan bug protokol. Pakai
   `bound(x, 1, type(uint104).max / 4)` dan harga `≤ 1e20`.
5. **Medusa "no tests found"**: cek `fuzzing.targetContracts`/prefix; jika config masih bermasalah,
   fallback ke Echidna dulu lalu kembali.
6. **Sequence gagal tidak di-shrink**: jangan mengandalkan shrink default — set `shrinkLimit` dan
   simpan corpus; tanpa itu laporan hanya "ada kegagalan" tanpa langkah reproduksi.
7. **Kontes yang sudah tutup**: Sherlock `https://audits.sherlock.xyz/api/contests` mengembalikan
   JSON; Code4rena perlu scrape Playwright. GitHub `archived: true` = selesai, `has_issues: false` = tutup.

## Kriteria selesai

- [ ] Daftar invariant bernomor (minimal 3) tertulis sebelum fuzz dimulai.
- [ ] Harness jalan di Echidna **dan** Medusa (atau alasan tertulis kenapa satu backend tidak bisa).
- [ ] Kegagalan yang dilaporkan punya sequence penelepon + seed yang bisa diulang.
- [ ] Coverage report diperiksa; jalur belum tersentuh dicatat untuk manual review.
- [ ] Tidak ada temuan yang berasal dari bounds tes yang salah (dibuktikan dengan memperbaiki bound).

## Sumber

- Scribble CLI usage: <https://docs.scribble.codes/tool/cli-usage> (dibuka 2026-12-21)
- Medusa `fuzz` flags: <https://secure-contracts.com/program-analysis/medusa/docs/src/cli/fuzz.html> (dibuka 2026-12-21)
- Medusa reports/coverage: <https://secure-contracts.com/program-analysis/medusa/docs/src/testing/reporting.html> (dibuka 2026-12-21)
- Rilis Scribble: <https://github.com/ConsenSysDiligence/scribble/releases> (v0.7.10, 2025-04-09)
- Rilis Echidna: <https://github.com/crytic/echidna/releases> (v2.4.0, 2026-11-04)
- Rilis Medusa: <https://github.com/crytic/medusa/releases> (v1.5.1, 2026-03-11)
- `references/fuzzing-backends-echidna-or-medusa.md` — perbandingan backend
- `references/scribble-annotation-syntax-critical-most-err.md` — sintaks anotasi (sumber error tersering)
- `references/halmos-pitfalls.md`, `references/cd-finding-taxonomy.md`, `references/cd-report-template.md`
- `references/k-framework-direct-kompile-kprove-verified-w.md`, `references/novel-attack-combination-technique.md`
