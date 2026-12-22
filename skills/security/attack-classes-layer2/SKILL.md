---
name: attack-classes-layer2
description: "Use when auditing EVM layer-2 attack classes (A-D)."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, evm, layer2, exploit, foundry, rollup]
triggers:
  - "audit kontrak EVM di Base/mainnet/L2 dengan TVL menengah"
  - "petakan kelas serangan A-D lalu buktikan profit di fork"
  - "pilih kelas serangan sebelum menulis PoC, hindari reentrancy/oracle spot dasar"
dependencies: [forge, cast, python3, jq]
metadata:
  hermes:
    category: security
    tags: [layer2, evm, exploit, foundry]
    related_skills: [flash-loan-zero-capital, hajar-kontrak, trust-boundary-exploits]
---

# Kelas Serangan Lapis Kedua (di luar reentrancy & oracle spot)

Pakai ini SETELAH kelas dasar. Aturannya: setiap kelas harus dibuktikan di fork dengan `assertGt(profit, 0)` — tanpa assert profit, itu masih hipotesis.

## When to use

- Audit kontrak EVM (Base/mainnet/L2) dengan TVL menengah, fork, atau kontrak baru yang diverifikasi.
- Sebelum memilih senjata: petakan kelas lewat `scripts/detect_kelas.py` (read-only), baru baca sumber pada kandidat.
- Target bounty (Immunefi dkk) — PoC-nya jadi laporan.
- Perlu memperhitungkan risiko spesifik L2: upgrade instan tanpa exit window, proposer yang bisa membekukan penarikan, dan forced inclusion yang tidak praktis (temuan survei 129 proyek L2BEAT 2022–2025: masing-masing ~86% dan ~50%).

Bukan untuk: kelas dasar reentrancy/oracle spot (pakai `flash-loan-zero-capital`); audit trust boundary 7702/ERC-4337/LayerZero (pakai `trust-boundary-exploits`); audit kode sumber tanpa target exploit (pakai `code-audit`).

## Profil risiko (tentukan lebih dulu; menentukan modal)

| Profil | Arti | Modal |
|---|---|---|
| **A — Atomic murni** | semua langkah 1 tx, revert = aman | gas saja |
| **B — Atomic + saldo sementara** | butuh 1 wei/token yang kembali di tx yang sama | gas + receh (bisa flash loan) |
| **C — Lintas blok** | butuh posisi bertahan | modal nyata / bundle multi-tx |
| **D — Grinding/off-chain** | butuh compute, bukan modal | nol (biaya compute) |

A & B bisa dijalankan hari ini. C & D mengubah peran dari pemburu bug menjadi operator.

## Procedure

1. **Petakan** dengan `scripts/detect_kelas.py` (owner/initialized/admin/ProxyAdmin, Chainlink stale+band, ERC-1271 palsu, permit, confirmAt(0x0) bridge, CREATE2 pre-fund).
2. **Pilih 1-2 kelas** dari `references/kelas-dan-peringkat.md` (urutan nilai: initialize/ProxyAdmin EOA, root 0x0 bridge, Chainlink stale, fee-on-transfer, rounding, merkle claim ganda, _safeMint reentrancy, CREATE2 pre-fund, governance flash loan, TWAP lintas blok).
3. **Baca sumber** kandidat (Etherscan/`cast disassemble`/heimdall bila tanpa source), tulis hipotesis + invariant.
4. **Diff ke upstream** kalau protokol mem-fork (Aave/Compound/Uniswap): tiap perbedaan = kandidat. Ini teknik paling produktif.
5. **PoC fork** blok terbaru; jalankan 3× di 2 blok berbeda; sertakan kontrol negatif se-kelas.
6. **Gerbang untung**: `profit > 3× (premium + fee + gas + bribe)`; kalau bukan kelas yang membayar pemanggil (lihat batas), PoC dikirim sebagai laporan.

## Bukti rekurensi korpus (hasil menjalankan ulang, bukan membaca)

29/29 PoC DeFiHackLabs diputar ulang LOKAL dan lulus. Sebaran kelas: **accounting share / ERC-4626 = 9/29 (paling produktif)** · oracle spot (UniV2 `getReserves`) = 6/29 · fee-on-transfer/deflasi = 6/29 · Curve `get_virtual_price`/callback = 2 · reward/stake = 3 · hook UniV4 = 1 · delegatecall/proxy = 1. Flash loan muncul di **18/29 — itu kendaraan, bukan akar cacat**. Konsekuensi: baca akuntansi share & fee-on-transfer lebih dulu, jangan berhenti di "ada flash loan".

## Aturan harness (wajib dua sisi)

Setiap PoC harus punya **dua kaki**: (A) mock TANPA guard HARUS berhasil (membuktikan alatnya benar) dan (B) kode NYATA in-scope HARUS diblok. Kalau sisi A juga gagal, itu salah alat — bukan target yang kuat. Jalankan `forge test` 3× dan bandingkan **gas identik** sebagai bukti determinisme; ulangi di blok fork kedua.

## Pipeline kecepatan & akurasi (dipakai mesin kelas-pabrik)

Tiga tahap, jangan pernah lompat dari tahap 1 ke "temuan":

1. **Sapu** `scripts/detect_kelas.py` — JSON-RPC batch; cek owner/initialized/admin/DOMAIN_SEPARATOR/latestRoundData/ERC-1271/confirmAt(0)/CREATE2 + slot EIP-1967 admin & impl. Untuk volume besar, pakai endpoint ber-key; RPC publik Base ~1200 req/60s.
2. **Verifikasi** — nilai berisiko (ETH+USDC yang dipegang kontrak), bukti selector `initialize*` **di bytecode**, `initialized()`, admin proxy tanpa kode (EOA) vs kontrak + `delay()`, sumber Sourcify v2 (`https://sourcify.dev/server/v2/contract/8453/<addr>` — **tanpa** `?fields=`, lihat pitfalls).
3. **Uji fork** — probe `initialize(address)` / `initialize()` / `(address,address)` / `(4x)` dengan `vm.prank` penyerang; **call SUKSES + owner berubah = baru boleh disebut temuan**.

```bash
# Tahap 1: sapu read-only (tidak pernah mengirim tx)
python3 scripts/detect_kelas.py --rpc https://base-rpc.publicnode.com \
  --alamat 0xAAA,0xBBB          # atau --berkas daftar.txt / --sampel N

# Tahap 2: bukti selector initialize ada di bytecode + baca state
cast code $TARGET --rpc-url $RPC | grep -o "8129fc1c\|d1f57894" | sort -u
cast call $TARGET "initialized()(bool)" --rpc-url $RPC
cast storage $TARGET 0xb53127684a568b3173ae13b9f8a6016e0190000000000000000000000000000 --rpc-url $RPC

# Tahap 3: fork test, tiga kali, dua blok
forge test --match-test testKelasA -vvvv --fork-url $RPC --fork-block-number $BLK1
forge test --match-test testKelasA -vvvv --fork-url $RPC --fork-block-number $BLK2
```

Hasil lapangan (2026-12-15, kontrak hidup Base): 800 alamat → 29 kandidat → **14 kandidat kuat** (nama dari Sourcify: Towns, StakingV2, Factory, GameManager, HashPowerFutures, 2 AdminUpgradableProxy berisi USDC 13,40 & 3,00) → **uji fork: SEMUA `initialize` revert** ⇒ renounced/terjaga, **bukan celah**. Pelajarannya: rasio kandidat→temuan dalam kelas ini kecil; yang menghemat waktu adalah tahap 3, bukan tahap 1.

## Verifikasi

- `detect_kelas.py` sudah uji-diri (kontrol positif): kontrak `initialize` terbuka → ditandai `KELAS-A owner()==0x0`; kontrak ERC-1271 palsu → ditandai `magic value`. Sapuan hidup 12 kontrak Base: 1 ditandai (temuan palsu alamat nol, sudah ditambal), sisanya bersih.
- PoC lulus 3× + kontrol negatif gagal.
- Bukti untung = delta saldo terukur, bukan status tx.
- Jalankan `scripts/detect_kelas.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Jebakan

- **Catch-all fallback** membalas data untuk selector acak → semua temuan view-class palsu; cek selector ada di bytecode.
- **RPC publik 429** dibaca sebagai "tidak menjawab" → false negatif massal; pakai key/arsip untuk sapuan besar.
- **Proxy dengan admin timelock** bukan otomatis temuan; baca `delay()` dulu.
- **Kelas C/D butuh modal nyata** — jangan mengklaim nol modal untuk serangan lintas blok.
- **Flash loan dianggap akar cacat** — cari accounting share/fee-on-transfer yang membuat pinjaman berbahaya.

## Kriteria selesai

- Satu kelas terbukti dengan `assertGt(profit, 0)` di fork, 3× stabil, dua blok.
- Kontrol negatif se-kelas gagal (kode nyata diblok).
- Ada catatan kandidat gugur + alasannya; tidak dihapus diam-diam.
- Laporan menyebut kelas, profil modal, preconditions, dan fix.

## Detail references

- `references/pitfalls.md` — Pitfalls
- `references/kelas-dan-peringkat.md` — urutan nilai kelas
- `references/alat-deteksi.md` — cara pakai dan batas `scripts/detect_kelas.py`
- `references/oracle-lanjutan.md`, `references/mev-governance-meta.md`, `references/math-state-token-nft.md`, `references/bridge-kripto-access.md` — kelas lanjutan

## Sumber

- "Ethical Risk Analysis of L2 Rollups" (129 proyek L2BEAT; 86% upgrade instan tanpa exit window; ~50% proposer bisa membekukan penarikan) — https://arxiv.org/abs/2512.12732
- "Economic Censorship Games in Fraud Proofs" (challenge period ~1 minggu; model game) — https://arxiv.org/abs/2502.20334
- "Hedge Funds on a Swamp: Analyzing Patterns, Vulnerabilities, and Defense Measures in Blockchain Bridges" (23 vektor serangan, 43 skenario) — https://arxiv.org/abs/2507.06156
- DeFiHackLabs, korpus PoC untuk replay lokal — https://github.com/SunWeb3Sec/DeFiHackLabs
