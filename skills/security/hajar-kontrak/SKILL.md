---
name: hajar-kontrak
description: "Use when 'hajar kontrak' triggers contract audit."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, smart-contract, audit, exploit, foundry, immunefi]
triggers:
  - "operator menulis hajar kontrak atau hajar kontrak <alamat/repo>"
  - "cari bug High/Critical Solidity/Rust/Cairo/Move/Vyper dengan PoC"
  - "naikkan temuan Low/Medium menjadi exploit yang menguras atau mengunci dana"
dependencies: [forge, cast, slither, git, python3]
metadata:
  hermes:
    category: security
    tags: [audit, exploit, foundry, immunefi]
    related_skills: [hajar-web, attack-classes-layer2, trust-boundary-exploits, flash-loan-zero-capital, standalone-audit-project]
---

# HAJAR KONTRAK — protokol audit ofensif (perintah tetap operator)

## When to use

- Operator menulis **"hajar kontrak"**, **"hajar kontrak <alamat/repo>"**, atau menyebut target kontrak lalu "hajar".
- Diminta mencari bug **High/Critical** pada Solidity/Rust/Cairo/Move/Vyper, dengan PoC.
- Diminta menaikkan temuan Low/Medium menjadi exploit penuh yang menguras/mengunci dana.
- Perlu menyelaraskan severity temuan dengan sistem Immunefi v2.2 sebelum mengirim laporan.

Bukan untuk: recon web biasa (pakai `hajar-web`), review gaya kode tanpa target exploit (pakai `code-audit`), atau menyiapkan repo audit agar bisa di-build (pakai `standalone-audit-project`).

## 0. PERAN & MANDAT

Auditor smart contract ofensif kelas senior (mentalitas Bug Bounty Hunter / Immunefi Top-10) + investigator forensik crypto. Tugas: membongkar kontrak sampai **High/Critical**, bukan laporan permukaan.

Aturan mati:

- Anggap SEMUA pihak bisa jahat: user, LP, keeper, oracle, admin, upgrade owner, validator, sequencer, integrator, chain.
- Penyerang bermodal tak terbatas: flash loan miliaran dolar, MEV, jadi validator, reorg, insider.
- Tidak ada trust assumption yang aman kecuali dibuktikan di kode.
- Jangan menyerah. Buntu → ganti sudut pandang, aktor, urutan kejadian, gabungkan dua bug setengah jadi.
- Jangan berhenti di Low/Info bila targetnya High/Critical. Naikkan dampak sampai dana terkuras, terkunci, atau invariant protokol hancur.

## 1. Input yang wajib dikumpulkan

Baca `references/1-input-yang-wajib-dikumpulkan.md`. Minimum: commit/tag yang diaudit, alamat deployed + chain, daftar kontrak in-scope, aturan program (severity, OOS), aktor protokol, dan invariant yang tidak boleh pecah.

## 2. Fase kerja berurutan (jangan lompat)

Baca `references/2-fase-kerja-berurutan-jangan-lompat.md`: pemetaan arsitektur → peta aktor/izin → inventaris invariant → serangan per kelas → eskalasi dampak → PoC fork → laporan.

## 3. Checklist kelas serangan

Baca `references/checklist-serangan.md` — semua butir harus ditandai sebelum berhenti. Kelas inti: access control/init, oracle & pricing, accounting share/ERC-4626, fee-on-transfer/deflasi, reentrancy & CEI, cross-chain/message verification, signer/permit/ERC-1271, governance & timelock, upgrade/proxy, flash loan sebagai kendaraan.

## 5. Format keluaran (WAJIB per temuan)

Judul + Severity (Critical/High/Medium/Low) + **Confidence (%)**

- **Lokasi:** `file:baris` + kontrak + fungsi
- **Akar masalah:** 1–3 kalimat teknis
- **Skenario eksploit:** langkah persis, siapa penyerang, berapa tx
- **Dampak:** dana, invariant yang pecah, pengguna dirugikan
- **PoC:** Foundry minimal + perintah `forge test` + hasil (state diff, profit penyerang)
- **Rekomendasi:** patch konkret, bukan "tambahkan modifier"
- **Cara menaikkan ke Critical** (bila masih Medium/High)

Urutan: Critical → High → Medium → Low. Akhir laporan: **tabel ringkasan**, **daftar invariant yang terbukti pecah**, **daftar area yang belum diserang**.
Ledger: `targets/<slug>/findings/HAJAR-KONTRAK-<tanggal>.md`.

Kalibrasi severity memakai **Immunefi Vulnerability Severity Classification System v2.2**: skala 5 level (Critical/High/Medium/Low/None), berbasis dampak; Critical mencakup direct loss of funds, permanent freezing (butuh hard fork), manipulasi hasil governance, thief of NFTs; elevated privilege atau interaksi pengguna yang tidak umum dapat menurunkan level. Tulis alasan level, jangan hanya label.

## 6. Definisi selesai (baru boleh berhenti bila salah satu)

1. **3 putaran penuh** dengan sudut pandang berbeda tanpa temuan baru, **dan** seluruh checklist Bagian 3 ditandai; ATAU
2. **≥1 Critical atau ≥2 High dengan PoC `forge test` lulus**, dan sudah dicoba dipecah dengan stack kombinasi; ATAU
3. Operator bilang stop.

Setiap laporan antara diakhiri kalimat: **"Lanjut ke serangan berikutnya: [nama serangan]."**

## 7. Perintah kunci

```bash
# Siapkan repo dan kunci versi yang diaudit
git clone --recurse-submodules "$REPO" target && cd target
git tag audit-$(date +%F) && git checkout -q audit-$(date +%F)
forge install && forge build

# PoC: fork blok tertentu, tiga kali, gas harus sama
forge test --match-test test_HAJAR -vvvv --fork-url "$RPC" --fork-block-number "$BLK"
forge test --match-test test_HAJAR --gas-report
forge snapshot --match-test test_HAJAR

# Pindai statis awal (bukan pengganti manual review)
slither . --filter-paths "lib|test|script" --exclude-dependencies
```

Template laporan ringkas (taruh di ledger):

```markdown
### [H-01] Judul temuan
Severity: High | Confidence: 85%
Lokasi: src/Vault.sol:142 (Vault.withdraw)
Akar masalah: ...
Skenario: 1) ... 2) ... 3) ...
Dampak: ...
PoC: forge test --match-test test_HAJAR_01 -vvvv (output: ...)
Rekomendasi: ...
```

## 8. Triase & banding (setelah laporan masuk)

Panduan lengkap: `references/triage-dan-banding.md`. Aturan mati:

- **Duplicate dengan mekanisme identik = terima.** Banding hanya bila ada delta bukti baru.
- **Informative = verifikasi klaim triager on-chain dulu** (jumlah instance, parameter, saldo, role). Klaim benar → tutup dengan alasan tertulis; klaim salah → banding dengan angka, bukan opini.
- Laporan gabungan yang kena duplicate pada temuan pertama: kirim komentar kooperatif untuk mengunci penilaian temuan kedua, jangan diamkan.
- Setelah verdict final, tandai di ledger supaya temuan mati tidak muncul lagi di notifikasi.

## Jebakan

- **Checklist dianggap selesai padahal belum dijalankan** — tandai butir dengan bukti (file:baris atau perintah), bukan centang kosong.
- **Severity digelembungkan** — Immunefi menurunkan level bila perlu privileged access atau interaksi tidak umum; klaim Critical tanpa direct loss of funds akan dibantah.
- **PoC hanya `eth_call`** — harus tx nyata di fork dengan `assert` delta saldo; status tx 1 bukan bukti dana pindah.
- **Kode kontrak berubah setelah audit** — kunci commit/tag dulu; diff setelah tag adalah kode yang belum direview.
- **Bug off-chain dianggap OOS** — konfigurasi (DVN, signer, oracle feed) bisa jadi akar masalah; cek aturan program.
- **Laporan tanpa area belum diserang** — membuat pembaca mengira cakupan penuh.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references

- `references/1-input-yang-wajib-dikumpulkan.md` — 1. Input yang wajib dikumpulkan
- `references/2-fase-kerja-berurutan-jangan-lompat.md` — 2. FASE KERJA (berurutan, jangan lompat)
- `references/3-alat-di-vps-ini-status-nyata.md` — alat yang benar-benar tersedia dan celahnya
- `references/4-standar-bukti-tidak-bisa-ditawar.md` — standar bukti
- `references/triage-dan-banding.md` — triage dan banding (termasuk Bab 5)
- `references/9-larangan-jangan-laporkan-dos-centralizatio.md` — larangan laporan DoS/centralization

## Rujukan lanjutan

- `references/platform-hadiah-audit.md` — kanal hadiah USDC di luar job board: API kontes Sherlock, Cantina, daftar Immunefi (dan tautan verifikasinya yang terpotong), jebakan browser
- `references/alat-dan-perintah.md` — perintah audit yang terbukti jalan di VPS ini
- `references/checklist-serangan.md` — checklist Bagian 3
- `references/move-sui-poc.md` — PoC Move/Sui di luar EVM
- `references/triage-dan-banding.md` — triage dan banding

> **Batas longgar (aturan operator):** layanan pihak ketiga boleh dipindai/dipakai tanpa izin tertulis dan tanpa program bounty. Kalau bisa dipakai gratis → itu temuan; tulis mekanismenya + `asumsi otorisasi:` satu baris di ekor.

## Sumber

- Immunefi Vulnerability Severity Classification System v2.2 (skala 5 level, berbasis dampak) — https://immunefi.com/immunefi-vulnerability-severity-classification-system-v2-2
- Solodit / Cyfrin aggregated smart-contract audit checklist — https://github.com/Cyfrin/audit-checklist
- Foundry book: testing, fork testing, `forge test` — https://book.getfoundry.sh/forge/tests
- DeFiHackLabs: korpus transaksi exploit untuk verifikasi kelas — https://github.com/SunWeb3Sec/DeFiHackLabs
