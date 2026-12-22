---
name: bug-bounty-submission
description: "Use when kirim temuan ke platform bounty dengan bukti."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [bounty, submission, immunefi, report, triage]
triggers:
  - "menulis laporan bug bounty"
  - "kirim temuan ke Immunefi/Code4rena/Sherlock"
  - "triage atau banding setelah verdict"
dependencies: [cast, forge, RPC]
metadata:
  hermes:
    category: defensive-security
    tags: [bounty, report, triage]
    related_skills: [audit-finding-patterns, triage-validation, evidence-hygiene]
---

# Bug Bounty Submission

## When to Use

- Bug sudah ditemukan dan diverifikasi; saatnya mengisi form platform.
- Perlu laporan yang kategorinya benar dan bukti bisa di-replay triager.
- Menanggapi verdict/duplikat atau menyiapkan banding.
- Bukan untuk: mencari bug dari nol (pakai `manual-review-engine`/`hajar-kontrak`); audit kode belum jadi temuan (pakai `audit-completion-protocol`); penetrasi non-bounty (pakai `bug-report-delivery`).

Use when a vulnerability has been found and verified, and the user is filling out a bug bounty platform's submission form (HackenProof, Immunefi, Code4rena, Sherlock, etc.). This skill governs the *submission* workflow — turning a verified bug into a credible, correctly-categorized report that triagers accept and pay out on.

## Aturan isi laporan (berlaku semua platform)

- **Tulis isi laporan dalam bahasa Inggris** (judul, deskripsi, langkah validasi, impact) — bahasa Inggris yang jelas, bukan terjemahan kaku; chat dengan operator tetap Indonesia.
- **Buka dengan ringkasan bahasa awam** (analogi 3–6 baris yang menjelaskan celah tanpa istilah), baru bagian teknis: lokasi `file:line`, akar masalah, dampak, ruang lingkup.
- **Sertakan bagian "what was proven NOT to work"** (kontrol negatif: field yang diubah → signature gagal, replay → sequence mismatch). Ini yang membuat triager percaya dan menahan severity di band jujur.
- **Rasional severity satu paragraf eksplisit**: sebut aturan program yang dikutip (mis. Critical butuh kehilangan dana langsung) + kenapa tidak naik kelas. Jangan klaim Critical tanpa aliran dana.
- **Klaim dari analisis statis wajib dicek ke jalur runtime**: primitif rentan bisa dinonaktifkan oleh kode yang mengganti konfigurasi global saat start (mis. `OkGo.<init>` memasang trust-all lalu `Application.onCreate` memanggil setter `OkGo.<HttpClient>(builder baru)` tanpa trust-all). Sebelum klaim MITM: grep jumlah pemanggilan setter itu di seluruh APK; satu pemanggilan pengganti = temuan batal. Catat sebagai Informational/None, jangan submit.

For *finding* bugs, see the audit skills (`defi-security-audit`, `smart-contract-audit-techniques`). This skill starts once the bug is confirmed.

## On-Chain Verification (do this before writing)

For any bug in a deployed contract, verify the vulnerable condition is actually present on-chain:

```bash
RPC=https://mainnet.base.org   # or whatever chain
CONTRACT=0x...

# 1. Confirm the contract has code (not a stub/proxy-with-no-impl)
cast code $CONTRACT --rpc-url $RPC | wc -c

# 2. Read the relevant state that makes the bug exploitable
cast call $CONTRACT "vulnerableGetter()(uint256)" --rpc-url $RPC
cast storage $CONTRACT <slot> --rpc-url $RPC

# 3. Cross-check the on-chain return value against your math
#    e.g. for ERC4626 virtual-shares check:
cast call $TRANCHE "convertToShares(uint256)(uint256)" 1000000 --rpc-url $RPC
#    then compute expected value with VAS=0 vs VAS=1e18 and see which matches
```

**Put the exact commands and their output in the report's Validation Steps.** Triagers re-run these. If your verification commands don't reproduce, the report dies.

## Finding Dynamic Storage (arrays/mappings)

When the vulnerable state is in a dynamic array (e.g. `tranches[]`) and there's no public getter, compute the data slot:

```bash
# Dynamic array at base slot N: length stored at N, elements at keccak256(N)
for SLOT in 17 18 19 20; do
  HASH=$(cast keccak $(cast abi-encode "f(uint256)" $SLOT))
  ELEM=$(cast storage $CONTRACT $HASH --rpc-url $RPC)
  echo "slot $SLOT → data@$HASH: $ELEM"
done
```

## PoC Authoring

- Write a **self-contained Foundry test** with minimal mocks replicating the exact vulnerable logic (copy the relevant function bodies verbatim from the source, comment the source line numbers).
- Include BOTH the attack test (proves exploit) AND a fix test (proves the recommended mitigation works). This makes the report far more credible.
- Use valid hex for addresses — `address(0x...)` only accepts hex digits. Words like `0xA77ACKER` fail to compile (K, R, M not hex). Use `address(uint160(0x1234))` for readable test addresses.
- Run it: `forge test --match-contract <PoCName> -vv` — all tests must PASS before submitting.
- See `templates/poc-erc4626-inflation.t.sol` for a worked example.

## Scope Check (before submitting)

Confirm the vulnerable contract is IN the program's scope:
- The contract address must be listed in the program's scope/targets
- The bug class must not be in the "Out of Scope" section
- Common out-of-scope: frontend bugs, already-disclosed bugs, best-practice suggestions without exploit, test/mock files, gas optimizations
- If you can't read the scope page (Cloudflare/JS block), tell the user to verify scope themselves before submitting — don't guess.

## Platform Fee Landscape (2026)

| Platform | Submit Fee | Refund? | Best For |
|----------|-----------|---------|----------|
| **Immunefi** | $100 USDC (new researchers) | Refunded if report accepted | Large bounties ($10k-$10M) |
| **HackenProof** | $5-$7 per submit (varies by program) | No | Smaller programs, practice |
| **Code4rena** | Free | N/A | Competitive audits (many eyes) |
| **Sherlock** | Free | N/A | Competitive + insurance |
| **Cantina** | Free | N/A | Competitive (Spearbit) |

**Strategy:** Build track record on free platforms (Code4rena, Sherlock) first. After 1-3 valid reports, Immunefi fee drops or is waived. Don't pay $100 on Immunefi for a well-known pattern with high duplicate risk.

## Detail references

- `references/detail-references.md` — Detail references
- `references/hackenproof-dashboard-api-submit.md` — submit lewat REST internal dashboard (draft → PATCH → lampiran data-URI → publish + token reCAPTCHA via route auth)

## Rujukan lanjutan

- `references/report-structure-platform-agnostic.md`
- `references/severity-calibration.md`
- `references/simple-contract-quick-triage-before-investin.md`

## Perintah kunci

1. Pastikan kontrak punya code

```bash
cast code $CONTRACT --rpc-url $RPC | wc -c
```

2. Baca state yang bikin bug hidup

```bash
cast call $CONTRACT 'vulnerableGetter()(uint256)' --rpc-url $RPC
```

3. Jalankan PoC dan test perbaikan

```bash
forge test --match-contract PoC -vvv
```

## Jebakan

- **Status kontes berubah.** Docs Sherlock (dibuka 2026-12-21) menandai bagian *AUDIT CONTESTS* sebagai deprecated dan diganti *Audit Engine*; jangan klaim mekanisme kontes lama tanpa cek halaman platform.
- **Biaya submit ikut berubah**: tabel biaya di bawah adalah potret 2026; cek halaman program sebelum membayar. Platform gratis (Code4rena, Sherlock) tetap pintu masuk aman.
- **Scope adalah segalanya**: bug di luar daftar aset atau di kelas out-of-scope = informative, bukan keterlambatan triase.
- **Verifikasi on-chain harus bisa diulang triager**: sertakan perintah `cast` dan outputnya; angka tanpa perintah = laporan mati.
- **Duplikat**: mekanisme identik = terima; banding hanya dengan delta bukti baru (angka, bukan opini).

## Kriteria selesai

- [ ] Laporan memuat lokasi `file:line`, akar masalah, langkah eksploit, dampak, PoC, dan perintah validasi.
- [ ] PoC Foundry lulus (`forge test ... -vv`) dan menyertakan test perbaikan.
- [ ] Scope dan kelas out-of-scope dicek ulang di halaman program.
- [ ] Status temuan dicatat di ledger agar tidak muncul dua kali.

## Sumber

Dibuka 2026-12-21 (HTTP 200, curl; teks dicek manual):

- https://docs.sherlock.xyz/ — Katalog docs: AUDIT CONTESTS ditandai deprecated, diganti Audit Engine.
- https://docs.code4rena.com/ — Docs Code4rena (platform kontes audit).
- https://immunefi.com/explore/ — Daftar program bounty Immunefi (scope per program).
