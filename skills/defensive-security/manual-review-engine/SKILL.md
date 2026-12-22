---
name: manual-review-engine
description: "Use when manual-review audit after tool triage."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, solidity, audit, manual-review, hypotheses]
triggers:
  - "audit manual setelah Slither/Aderyn selesai"
  - "cari bug logika dan ekonomi yang lolos detektor"
  - "latihan drill audit hipotesis per fase"
dependencies: [foundry, slither, python3]
metadata:
  hermes:
    category: defensive-security
    tags: [audit, manual-review, hypotheses, solidity]
    related_skills: [smart-contract-audit-tooling, solidity-invariant-verification, formal-verification-tooling]
---

# MANUAL REVIEW ENGINE — Hypothesis-First Audit

Review manual **setelah** matriks alat: alat memberi baseline dan titik masuk, mata manusia mencari
yang lolos — bug logika, ekonomi, dan lintas kontrak. Mesin hipotesis berjalan dalam 6 fase.

## When to use

- **Setelah** matriks alat (Slither, Aderyn, Mythril, Echidna, Halmos, Z3) selesai dan temuannya
  sudah ditriase — alat menangkap yang mudah dulu.
- Alat hanya memberi titik masuk; perlu hipotesis untuk apa yang TIDAK tertangkap.
- Ada kecurigaan bug logika/ekonomi/lintas kontrak yang butuh penelusuran state, bukan pola AST.
- Latihan: menjalankan seri drill dengan kerangka 6 fase.

Bukan untuk: menjalankan detektor pertama kali (pakai `smart-contract-audit-tooling`); membuktikan
properti secara formal (pakai `formal-verification-tooling`); membaca bytecode tanpa source
(pakai `onchain-contract-verification`).

## Alur yang benar (urutan firma top-tier)

```text
1. Jalankan matriks alat (Slither, Aderyn, Echidna, Halmos, Z3, dst.)
2. Triase temuan alat (buang false positive, 5–10 menit)
3. Temuan alat = TITIK MASUK → baca kode sekitarnya
4. manual_review.py → hipotesis untuk yang dilewatkan alat
5. Telusuri yang bertahan → PoC + hitung laba
6. Verdict
```

Kenapa alat dulu: alat murah, cepat, menyeluruh (±106 detektor dalam 30 detik); review manual mahal
(otak) dan disimpan untuk logika/ekonomi/lintas kontrak. Alat membuktikan cakupan; manual mengisi
celah. Temuan alat menunjukkan ke mana harus melihat lebih dalam.

## Alat

```bash
python3 /root/restore/hermes/tools/manual_review.py <file_atau_dir> \
  [--json report.json] [--slither slither.json]
```

- Path nyata di library ini: `/root/restore/hermes/tools/manual_review.py`
  (path lama `~/.hermes/superagent-v7/tools/...` **tidak ada** — jangan dipakai).
- Tanpa argumen file, skrip mencari `.sol` di direktori kerja dan mencetak laporan per fase
  (Phase 1 MAP THE MONEY … Phase 7 CROSS-CONTRACT).
- Keluaran JSON (`--json`) dipakai sebagai input triase, bukan bukti temuan.
- Seri drill: `/root/restore/hermes/tools/manual-review-drills/` (Drill1 YieldVault, Drill2
  LendingPool, Drill3 StakingVault, Drill4 VaultManager+PriceFeed, Drill5 EpochVault, Drill6
  Gov+Staking+Treasury, Drill7 ProtocolX, Drill8A/8B/8C, Drill19–22 PoC).

## TOP 20 POLA BUG (dari drill + fase v2)

| # | Pola | Severity | Fase | Deteksi |
|---|------|----------|------|---------|
| 1 | Accounting drift (totalX ≠ Σ X) | CRITICAL | 2 | Cek pemotongan fee di update totalX |
| 2 | Stale state (update tak dipanggil) | HIGH | 3 | Cari fungsi yang melewatkan settlement |
| 3 | Access control hilang | HIGH | 1 | Variabel diset di constructor tapi tak pernah dicek |
| 4 | Donation/inflation attack | HIGH | 2 | Akuntansi balanceOf + donate/receive |
| 5 | Spot oracle (tanpa TWAP) | HIGH | 9 | Flash loan → ubah reserve → baca harga |
| 6 | Flash-loan governance | HIGH | 10 | Stake + vote + unstake dalam 1 tx |
| 7 | Pelanggaran CEI | HIGH | 4 | External call sebelum state write, tanpa nonReentrant |
| 8 | Governance rug | CRITICAL | 10 | Admin bisa invest/kunci semua dana user |
| 9 | Epoch boundary skip | HIGH | 8 | harvest() tidak menyelesaikan epoch |
| 10 | Likuidasi hilang | MEDIUM | 5 | Lending tanpa fungsi liquidate() |
| 11 | Cross-contract reentrancy (A→B→A) | HIGH | 7 | Deteksi siklus di call graph |
| 12 | Multi-tx setup→exploit | MEDIUM | 8 | Setup menulis state, exploit membacanya |
| 13 | Oracle staleness (tanpa updatedAt) | MEDIUM | 9 | Chainlink tanpa cek timestamp |
| 14 | Governance tanpa timelock | HIGH | 10 | Proposal dieksekusi instan |
| 15 | ERC-4626 inflation (tanpa virtual shares) | HIGH | 11 | Serangan depositor pertama |
| 16 | Storage collision (tanpa __gap) | HIGH | 12 | Upgradeable tanpa gap/ERC-7201 |
| 17 | Re-initialization | HIGH | 12 | initialize() bisa dipanggil berkali-kali |
| 18 | Cross-chain message replay | CRITICAL | 13 | Tanpa nonce/pencatatan executed |
| 19 | Overflow suku bunga (unchecked) | HIGH | 14 | Aritmetika unchecked di hitungan rate |
| 20 | Arah pembulatan salah | MEDIUM | 15 | RoundUp di convertToShares (menguntungkan user) |

## Alur di dalam fase manual

```text
1. Triase temuan alat dulu (buang FP Slither/Mythril)
2. manual_review.py → hipotesis yang dilewatkan alat (30 detik)
3. Baca hipotesis → buang false positive (5 menit)
4. Yang bertahan → telusuri dalam + PoC (15 menit)
5. Cross-validasi dengan keluaran alat
6. Verdict
```

## Menambah konteks dari korpus publik

- **Solodit** (agregator temuan C4/Sherlock/Cyfrin): cari pola yang sama sebelum menulis laporan;
  akses lewat web atau MCP (`https://docs.solodit.cyfrin.io/llms-full.txt`).
- **Foundry invariant** untuk mengubah hipotesis menjadi test stateful:
  `forge test --match-contract Invariant` setelah menulis handler `invariant_*`.
- **Code4rena/Sherlock** laporan terbaru: baca 1 laporan diterima per hari untuk membangun pola.

## Jebakan

- Tingkat false positive 60–80% itu NORMAL. Jangan kirim tanpa PoC.
- Pola MasterChef (`accRewardPerShare`/`rewardDebt`) sudah terbukti aman — jangan buang waktu.
- "Governance bisa melakukan X" BUKAN alasan menolak temuan. Governance = vektor serangan.
- Selalu hitung LABA. "Mungkin bisa dieksploitasi" bukan temuan.
- Fungsi yang hilang (tanpa liquidate) ADALAH bug, bukan sekadar "pilihan desain".
- Skrip `manual_review.py` heuristik: keluarannya bisa salah; jangan pernah mengutipnya sebagai bukti.
- Path alat lama (`~/.hermes/superagent-v7`) sudah tidak ada — gunakan `/root/restore/hermes/tools/`.

## Latihan harian

- 07:00 — baca 1 laporan C4/Sherlock yang diterima, rekonstruksi serangan di kepala.
- 09:00 — audit 1 kontrak dengan kerangka 6 fase.
- 12:00 — bandingkan temuan manual vs alat.
- 15:00 — drill ulang (berwaktu, kalahkan rekor sebelumnya).
- 18:00 — perbarui pustaka pola.

## Kriteria selesai

- [ ] Temuan alat sudah ditriase dan daftar FP disimpan.
- [ ] Setiap temuan manual punya hipotesis → jejak state → PoC Foundry yang lulus.
- [ ] Laba dihitung (nilai aset × jumlah yang bisa diambil − biaya gas).
- [ ] Temuan yang ditolak punya alasan tertulis (bukan "kelihatannya aman").
- [ ] Cakupan: fase yang dijalankan dan yang dilewati dicatat.

## Sumber

- Solodit docs (agregator temuan): <https://docs.solodit.cyfrin.io/llms-full.txt> (dibuka 2026-12-21)
- Foundry invariant testing: <https://getfoundry.sh/guides/invariant-testing> (dibuka 2026-12-21)
- Metodologi baca protokol (recon → threat model → fuzz): <https://hackenproof.com/blog/smart-contract-audit-methodology-guide> (dibuka 2026-12-21)
- `references/16-phase-framework.md` — kerangka 16 fase
- `references/bridge-light-client.md` — pola audit light client bridge
