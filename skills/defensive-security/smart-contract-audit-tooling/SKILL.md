---
name: smart-contract-audit-tooling
description: "Use when running Slither/Medusa/Aderyn pipeline."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, solidity, slither, medusa, echidna, aderyn, tooling]
triggers:
  - "jalankan pipeline alat audit Solidity"
  - "triage false positive Aderyn/Slither"
  - "atur Medusa vs Echidna dan baca coverage report"
dependencies: [slither, medusa, echidna, aderyn, foundry, semgrep]
metadata:
  hermes:
    category: defensive-security
    tags: [tooling, slither, medusa, echidna, audit]
    related_skills: [manual-review-engine, solidity-invariant-verification, formal-verification-tooling]
---

# Smart Contract Audit Tooling Pipeline

Skill tingkat-kelas untuk menjalankan rantai alat audit otomatis pada codebase Solidity: urutan alat,
apa yang ditangkap/dilewatkan masing-masing, jebakan konfigurasi, dan batas fundamental fuzzer.

Untuk *metodologi* (recon → review manual → laporan) lihat `manual-review-engine` dan
`defi-security-audit`. Skill ini lapisan **alat**.

Versi per 2026-12: `slither 0.11.6`, `medusa v1.5.1`, `echidna v2.4.0`, `foundry v1.11.0`,
`halmos v0.3.3`. **Aderyn sudah pensiun** (repo diarsipkan 2026-11-17, "Retired and no longer
maintained") — jangan pasang sebagai gerbang wajib; pakai Slither + fuzz.

## When to use

- Awal audit: menjalankan detektor statis + fuzzer pada repo Solidity dan butuh urutan yang benar.
- Perlu menilai temuan Aderyn/Slither: mana false positive, mana nyata.
- Perlu membandingkan Medusa vs Echidna atau membaca coverage report untuk mengarahkan review manual.
- Repo dengan dependensi eksternal (2+) dan butuh peta interaksi lintas protokol.

Bukan untuk: review manual alur logika (pakai `manual-review-engine`); pembuktian formal
(pakai `formal-verification-tooling`); menulis ulang invariant/harness (pakai
`solidity-invariant-verification`).

## Urutan alat yang disarankan

1. **Build bersih**: `forge build --sizes` — jika gagal, perbaiki dulu; alat lain akan bising.
2. **Statis**: Slither (detektor + printer) dan Semgrep dengan aturan sendiri.
3. **Fuzz stateful**: Medusa sebagai default, Echidna untuk cross-check.
4. **Simbolik**: Halmos/Kontrol bila properti butuh bukti, bukan sampel.
5. **Triage**: setiap temuan HIGH ditandai FP/nyata dengan alasan.
6. **Coverage**: periksa laporan coverage, arahkan manual review ke jalur buta.

```bash
# 1. Build bersih dulu (foundry)
forge build --sizes

# 2. Statis: Slither (detektor + printer)
slither . --config-file slither.config.json
slither . --print human-summary,inheritance-graph,function-summary

# 3. Statis tambahan (opsional): Semgrep dengan aturan Solidity sendiri
semgrep --config semgrep.yml --include "*.sol" .

# 4. Fuzz stateful: Medusa (default), Echidna (cross-check)
medusa fuzz --config medusa.json --test-limit 200000
echidna test/invariant/Handler.t.sol --contract Handler --config echidna.yaml

# 5. Simbolik (bila properti perlu bukti)
halmos --contract VaultTest --function invariant_totalSupply
```

## Medusa vs Echidna

```text
                    Echidna              Medusa
Kecepatan:          ~12K calls/sec       ~26K calls/sec (2x lebih cepat)
Workers:            1–4                  1–10 (default 10)
Coverage report:    ❌                   ✅ HTML + LCOV (keunggulan besar)
Format test:        prefix echidna_      prefix yang sama
Config:             YAML                 JSON
```

**Pakai Medusa sebagai default, Echidna untuk cross-validasi.** Berkas test yang sama jalan di keduanya.

```bash
medusa fuzz --config medusa.json --test-limit 100000 --seq-len 50 --workers 10
ls corpus/coverage/          # coverage_report.html + lcov.info
```

## Triage false positive Aderyn

Aderyn (±88 detektor) menghasilkan ~4 HIGH pada DeFi tipikal; **mayoritas FP**:

| Temuan | Kapan FP | Verifikasi |
|---|---|---|
| H-1: Locks Ether | proxy UUPS, tanpa `payable`/`receive()` | ada payable fn? tidak → FP |
| H-2: ETH without checks | isu dikenal (cek KNOWN_ISSUES.md) | duplikat? |
| H-3: Reentrancy | `ReentrancyGuardTransient` dipakai | Aderyn tak mengenali guard transient OZ v5.3 → FP |
| H-4: Unsafe casting | dibatasi desain | hitung nilai maks vs tipe maks |

**Aturan: jalankan Aderyn (bila masih ada di mesin) untuk kelengkapan, triase SEMUA HIGH manual.
Harapkan 0/4 nyata pada kode yang sudah diaudit.** Karena proyeknya diarsipkan, prioritaskan
Slither; jangan tambahkan Aderyn ke CI baru.

## Slither — jebakan praktis

- `slither .` butuh `foundry.toml`/`hardhat.config`; kalau gagal compile, pakai `--compile-force-framework foundry`.
- Detektor `reentrancy-*` sering FP pada guard OZ v5 (`ReentrancyGuardTransient`/`ReentrancyGuard`).
- `slither-config` bisa mematikan detektor yang berisik; simpan keputusan di `slither.config.json`
  supaya CI konsisten.
- Slither-MCP (Trail of Bits, 2025-11) tersedia untuk memanggil detektor lewat MCP pada tooling LLM.

## Semgrep kustom untuk Solidity — jebakan

- **`function $FUNC(...) ... { ... }` di pattern menyebabkan ParseError.** Pakai pattern level ekspresi.
- **`pattern-inside` dengan nama fungsi** hanya untuk nama persis, bukan wildcard.
- **Gaya yang bekerja:** cocokkan ekspresi (`$FEED.latestRoundData()`, `($A / $B) * $C`,
  `ecrecover($D,$V,$R,$S)`), bukan fungsi pembungkusnya.
- Uji rule pada kontrak yang sengaja rentan sebelum dipakai.

## Pola k-invariant AMM (nilai tinggi)

**Bug AMM paling umum:** lupa memperbarui `k = reserveA * reserveB` setelah reserve berubah.
Ditemukan 5 instance dalam satu kontrak latihan perp DEX:

- Setelah `openLong`/`openShort` (trade mengubah reserve)
- Setelah `closePosition` (kedua cabang)
- Setelah `liquidate` (kedua cabang)
- Setelah `addLiquidity`/`removeLiquidity`
- Constructor harus mencetak LP share awal (kalau tidak, LP pertama menguras pool — pola
  `MINIMUM_LIQUIDITY` Uniswap V2)

Echidna/Medusa menemukan ini <1000 panggilan fuzz dengan invariant
`poolReserveUsdc * poolReserveAsset >= k`. Review manual sering melewatkannya karena tiap fungsi
tampak benar saat dilihat sendiri.

## Coverage report = emas

Medusa menulis `corpus/coverage/coverage_report.html` + `lcov.info`:

- Jalur belum tersentuh → fokuskan review manual ke sana.
- Pastikan kampanye fuzz benar-benar mencapai fungsi kritis.
- Ini fitur paling jarang dipakai.

## Audit interaksi lintas protokol

Untuk protokol dengan 2+ dependensi eksternal:

```text
STEP 1: Petakan semua external call (memanggil siapa? dipanggil siapa?)
STEP 2: Daftar asumsi terhadap tiap dependensi
STEP 3: Patahkan tiap asumsi ("kalau ini berubah/upgrade/revert?")
STEP 4: Cek apakah mematahkannya menguntungkan (biaya vs laba)
STEP 5: Verifikasi pengaman ada (validasi, bound, circuit breaker)
```

### Verifikasi CEI (level bytecode)

```bash
cast disassemble $(forge inspect Contract deployedBytecode) | grep "SSTORE"  # tulis state
cast disassemble $(forge inspect Contract deployedBytecode) | grep "CALL$"   # panggilan eksternal
# offset SSTORE < offset CALL → CEI benar
```

## Jebakan

- Menjalankan fuzzer tanpa harness/invariant yang benar → "0 temuan" palsu; lihat coverage.
- `via_ir=true` membuat Halmos/Medusa lambat atau gagal; uji konflik ini lebih dulu
  (`references/via-ir-vs-halmos-medusa-conflict-critical.md`).
- Repo besar timeout saat compile → lihat `references/large-repo-compile-timeout-workaround.md`.
- Mempercayai keluaran alat sebagai temuan tanpa PoC — semua HIGH tetap harus ditriase.
- Memasang Aderyn sebagai gate CI padahal repo sudah diarsipkan.

## Kriteria selesai

- [ ] `forge build` bersih; daftar alat + versi tercatat.
- [ ] Slither dijalankan; setiap temuan ditandai FP/nyata dengan alasan.
- [ ] Fuzz campaign punya coverage report yang diperiksa; jalur belum tersentuh dicatat.
- [ ] Setiap temuan nyata punya PoC (`forge test`) atau alasan jelas kenapa tidak bisa.
- [ ] Keputusan konfigurasi tersimpan di repo (`slither.config.json`, `medusa.json`).

## Sumber

- Aderyn retired (arsip 2026-11-17): <https://github.com/Cyfrin/aderyn> (dibuka 2026-12-21)
- Medusa reports/coverage: <https://secure-contracts.com/program-analysis/medusa/docs/src/testing/reporting.html> (dibuka 2026-12-21)
- Medusa fuzz flags: <https://secure-contracts.com/program-analysis/medusa/docs/src/cli/fuzz.html>
- Trail of Bits, Medusa: <https://blog.trailofbits.com/2025/02/14/unleashing-medusa-fast-and-scalable-smart-contract-fuzzing>
- Slither-MCP: <https://blog.trailofbits.com/2025/11/15/level-up-your-solidity-llm-tooling-with-slither-mcp>
- `references/medusa-config-pitfalls-learned-through-8-fai.md`
- `references/critical-fuzzer-limitations-medusa-echidna.md`
- `references/cross-validation-methodology-highest-confide.md`
- `references/via-ir-vs-halmos-medusa-conflict-critical.md`
- `references/large-repo-compile-timeout-workaround.md`
- `references/speed-drill-framework-5-minute-contract-scan.md`
- `references/rounding-direction-audit-high-value-for-lend.md`
