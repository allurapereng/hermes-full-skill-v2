---
name: formal-verification-tooling
description: "Use when proving Solidity with Z3/Halmos/Kontrol."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, solidity, formal-verification, z3, halmos, kontrol, certora]
triggers:
  - "buktikan properti Solidity dengan Z3 atau Halmos"
  - "fuzz tidak menemukan apa-apa, butuh bukti semua input"
  - "Kontrol/Certora untuk spesifikasi formal kontrak"
dependencies: [z3-solver, halmos, kontrol, certora-prover, foundry, coq]
metadata:
  hermes:
    category: defensive-security
    tags: [formal-verification, z3, halmos, kontrol, solidity]
    related_skills: [solidity-invariant-verification, smart-contract-audit-tooling, manual-review-engine]
---

# Formal Verification Tooling

Kapan fuzz tidak cukup: bukti untuk **semua** input, plus counterexample konkret bila properti salah.

Versi alat saat ditulis (2026-12): `halmos v0.3.3` (2025-07-31), `kontrol v1.0.255`,
`z3-solver` (pip), `coq` (apt), `foundry v1.11.0`. Certora memakai prover ber-lisensi/API key.

## When to use

- Fuzzing (Echidna/Medusa/Foundry) tidak menemukan apa pun tetapi Anda mencurigai bug.
- Perlu membuktikan properti berlaku untuk SEMUA input, bukan sampel.
- Perlu counterexample dengan nilai persis (mis. pembulatan salah pada satu batas).
- Memverifikasi pustaka matematika (rounding, overflow, presisi) atau aturan upgrade storage.
- Ingin menambah lapisan bukti sebelum laporan High/Critical dikirim.

Bukan untuk: mencari bug cepat pada repo besar (pakai `smart-contract-audit-tooling` lalu fuzz);
audit manual alur logika (pakai `manual-review-engine`); properti yang belum dirumuskan.

## Panduan memilih alat

```text
Butuh counterexample cepat?        → Z3 (detik)
Butuh kepastian matematis?         → Coq (jam, manual)
Butuh bukti semantik tingkat EVM?  → Kontrol / K Framework (jam)
Butuh spec + rule Solidity-native? → Halmos (menit, tanpa anotasi manual)
Butuh cloud prover + CVL rules?    → Certora Prover (butuh API key)
Butuh taint-flow antar-bahasa?     → CodeQL (bukan Solidity)
```

## Langkah kerja

1. **Rumuskan properti** sebagai persamaan/implikasi yang bisa dinegasikan (`P ⇒ Q`).
2. **Pilih lapisan**: arithmetik murni → Z3; kontrak EVM → Halmos; butuh model EVM penuh →
   Kontrol; butuh rule language + parametric rules → Certora.
3. **Encode dengan tipe EVM-exact**: `BitVec(256)` bukan `Int` (Int tidak overflow).
4. **Cek `unsat` = terbukti; `sat` = counterexample** — validasi apakah model itu reachable di
   kontrak (Z3 tidak tahu kontrol alur kontrak).
5. **Cross-validate** minimal dua alat pada properti sama; perbedaan hasil = area bug.
6. **Simpan skrip verifikasi** di repo (`formal/`) agar bisa dijalankan ulang di CI.

## Z3

```bash
pip3 install z3-solver
python3 - <<'PY'
from z3 import *
s = Solver()
amount, feeBps = Int('amount'), Int('feeBps')
s.add(amount > 0, feeBps >= 0, feeBps <= 10000)
fee = (amount * feeBps) / 10000
s.add(fee > amount)           # NEGASI properti
r = s.check()
print("PROVEN" if r == unsat else f"BUG: {s.model()}")
PY
```

```python
from z3 import BitVec, Solver, ULT
amt, bps = BitVec('amt', 256), BitVec('bps', 256)
s = Solver(); s.add(ULT(amt * bps, amt))   # overflow: UGT/ULT untuk unsigned
```

Jebakan Z3: `Int` = matematis (tanpa overflow) — jangan pakai `Int` untuk aritmetika EVM yang bisa
overflow, gunakan `BitVec('x', 256)`; pembagian Z3 bisa memberi counterexample yang tidak reachable —
selalu cek reachability; Z3 tidak bisa membuktikan reachability lewat kontrol alur kontrak.

## Halmos

```bash
pip install halmos
halmos --contract VaultTest --function check_totalAssets        # test stateless
halmos --contract VaultTest --function invariant_totalSupply   # invariant (v0.3+)
halmos --contract VaultTest --solver-threads 4 --solver-timeout 30
```

- v0.3.x: prefix `check_` (stateless) dan `invariant_` (stateful, `--invariant-depth`, default 2).
- Loop tak terbatas / `solver timeout` → naikkan `--solver-timeout`, potong loop dengan `vm.assume`.
- Halmos tidak menangani `vm.prank`/fork secara sempurna; pecah test menjadi fungsi kecil.
- Lihat `references/halmos-workflow-solidity-native-symbolic-exe.md`.

## Kontrol (K Framework + Foundry)

```bash
kontrol build
kontrol prove --match-test "test_TotalAssetsNeverExceedsDeposits" --use-boost <fork-url>
```

- `#Top` = terbukti; `#Bottom`/kegagalan = ada counterexample.
- Klaim reachability memakai sel `<k>` (klaim fungsional tidak didukung backend haskell).
- Versi pyk sering bentrok; bila Kontrol macet, pakai K langsung:
  `kompile X.k --main-module X --backend haskell` lalu `kprove spec.k --definition ./X-kompiled`.

## Coq (aritmetika)

```bash
apt-get install -y coq
```

Lemma yang sering dipakai untuk pembagian Solidity:

```coq
Nat.div_le_mono : forall a b c, c <> 0 -> a <= b -> a / c <= b / c.
Nat.div_mul      : forall a b, b <> 0 -> a * b / b = a.
Nat.div_mul_le   : forall a b, a / b * b <= a.
Nat.div_small    : forall a b, a < b -> a / b = 0.
```

Jebakan: `nia` tidak menangani `Nat.div` (pakai lemma eksplisit + `lia`); literal besar bisa
stack overflow (parameterkan); `Nat.div_le_mono` butuh `c <> 0` eksplisit (`assert (c <> 0) as H by lia`).

## Certora

```bash
certoraRun conf/eip1559.conf --rule totalSupplyIntegrity
```

- Rule ditulis di CVL (`rule`, `invariant`, `parametric rule`); config `.conf` memuat `files`,
  `contracts`, `verify`, `rule`/`rules`.
- Butuh `CERTORAKEY`; hasil tersedia di tautan prover (bukan hanya exit code).
- Pola encoding kontrak ada di `references/z3-solidity-patterns.md` / `references/z3-advanced-patterns.md`.

## Kriteria selesai

- [ ] Properti ditulis formal (implikasi/persamaan) dan dinegasikan dengan benar.
- [ ] Minimal satu alat memberi `unsat`/`#Top` **atau** `sat` dengan model yang diverifikasi reachable.
- [ ] Counterexample punya nilai konkret + bukti bisa dieksekusi di kontrak (bukan artefak solver).
- [ ] Skrip verifikasi bisa dijalankan ulang (reproducible, tercatat versi alat).
- [ ] Hasil lintas alat konsisten, atau perbedaan dijelaskan.

## Sumber

- Halmos releases (v0.3.3): <https://github.com/a16z/halmos/releases> (dibuka 2026-12-21)
- Halmos v0.3.0 invariant testing: <https://a16zcrypto.com/posts/article/halmos-v0-3-0-release-highlights> (dibuka 2026-12-21)
- Kontrol docs: <https://docs.runtimeverification.com/kontrol> (dibuka 2026-12-21)
- Certora CLI/conf: <https://docs.certora.com/en/latest/docs/prover/cli/conf-file-api.html> (dibuka 2026-12-21)
- `references/z3-solidity-patterns.md`, `references/z3-advanced-patterns.md`
- `references/halmos-workflow-solidity-native-symbolic-exe.md`
