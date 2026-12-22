---
name: contract-mass-triage
description: 'Use when scanning many contracts for payable bugs.'
version: 1.2.0
author: Hermes Agent
license: MIT
category: security
tags: [security, smart-contract, triage, immunefi, flashloan]
triggers: [scan banyak kontrak, cari celah kontrak massal, triage kontrak sebelum audit]
dependencies: [python3, slither, sourcify, git]
metadata:
  hermes:
    category: security
    tags: [security, smart-contract, triage, immunefi, flashloan]
    related_skills: [airdrop-contract-money-hunter, contract-poc-gate, onchain-security-toolkit]
---
# Contract Mass Triage — saring ribuan kontrak, tinggalkan yang bernilai

Tujuan: dari lautan kontrak on-chain, saring dengan murah (bytecode + sumber terverifikasi) supaya hanya
kandidat ber-`file:line` yang layak dikerjakan PoC-nya. Uangnya datang dari **laporan ke program yang membayar**
(Immunefi/Sherlock/Cantina/HackenProof), bukan dari memindahkan dana.

## When to Use

- Perlu memindai banyak kontrak (ratusan/ribuan) untuk mencari celah bernilai.
- Sebelum hunt manual: mau tahu kontrak mana yang layak dibedah lebih dalam.
- Operator menyuruh "scan semua kontrak / cari celah di mana saja".

- Bukan untuk: mengeksekusi atau memindahkan dana kontrak pihak ketiga; skill ini hanya triage baca-lapor dengan PoC di fork.

## Batas yang mengikat (ditanam di dalam skrip)

- Skrip ini **hanya membaca dan melaporkan**. Tidak ada kode di sini yang menandatangani transaksi ke kontrak pihak ketiga.
- PoC dijalankan di **fork lokal / testnet**; dana tidak pernah dipindahkan dari kontrak orang lain.
- Laporan hanya untuk program yang **mencantumkan kontrak itu di scope**.

## Procedure

1. **Kumpulkan target massal** (murah, tanpa auth):
   - DeFiLlama `https://api.llama.fi/protocols` → kolom `address` + `chain` (ribuan kontrak TVL tinggi).
   - Sourcify **v2** (v1 sudah DIHAPUS, jalur lama balas 404 "API v1 is removed"):
     `https://sourcify.dev/server/v2/contract/<chain>/<addr>?fields=all` → `sources[].content` + `proxyResolution`.
     Tulis tiap `sources[]` ke berkas `.sol` supaya pola/slither bisa jalan; cache metadata (tidak berubah).
   - Papan program berbayar: `scripts/immunefi_program.py` (rekan skill `airdrop-contract-money-hunter`) untuk tahu alamat mana yang **in-scope**.

   **Bentuk scope menentukan jalur.** Banyak program besar berbasis **REPO**, bukan alamat (halaman scope memuat
   ratusan tautan GitHub dan nol `0x…`) — di situ `immunefi_scope.py` pulang 0 dan itu bukan kerusakan. Jalurnya:
   `git clone --depth 1 <repo scope>` → pola + `slither` pada repo. Program berbasis alamat → pakai ekstraktor alamat.
2. **Saring bytecode** (paralel, tanpa sumber): deteksi proxy (EIP-1967), `DELEGATECALL`/`SELFDESTRUCT`, opcode `CALL` tanpa cek balasan,
   pemakaian `SSTORE` liar, dan panjang kode mencurigakan. Tandai kontrak yang menarik.
3. **Ambil sumber terverifikasi** untuk yang lolos; jalankan pola (withdraw tanpa guard, oracle mentah, rounding, init tanpa penjaga,
   upgrade tanpa guard) + `slither` untuk yang punya `.sol`.
4. **Peringkat**: kandidat dengan (dana besar × pola berisiko tinggi) di atas.
5. **Gerbang sebelum dilaporkan**: in-scope program berbayar · PoC jalan 3× di fork + kontrol negatif · kehilangan terukur (angka).
   Tanpa tiga itu: catat di ledger, jangan kirim.

## Pitfalls

- Bytecode di balik proxy **bukan** logika sebenarnya → resolusi slot implementasi EIP-1967 (`0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc`).
- Kontrak tanpa sumber terverifikasi tidak bisa dinilai pola teks → jangan pura-pura punya temuan dari bytecode saja; tandai `perlu-sumber`.
- Menyaring "semua kontrak di dunia" tidak mungkin (jutaan alamat) → yang benar: saring dulu dari daftar TVL/aktivitas teratas, bukan menebak alamat acak.
- Rate limit: Sourcify/API jangan dihajar; jeda 1 detik dan cache hasil (metadata tidak berubah).
- **Pola "tanpa guard" wajib mengenali modifier akses** (`auth`, `onlyOwner`, `onlyRole`, `onlyGovernance`, `onlyAdmin`,
  `restricted`, `require(msg.sender …)`) di daftar negatif regex. Tanpa itu, fungsi ber-`auth` dilaporkan sebagai
  "withdraw tanpa guard" dan kandidat palsu menutupi yang asli.
- Kontrak scope bridge/cross-chain sering memakai `immutable` untuk alamat counterpart — itu **pengaman**, bukan
  temuan: delegatecall ke target sembarang tidak bisa membelokkan alamat immutable (hanya storage).
- Checklist kelas bridge (auth dua arah, aliasing, invariant supply escrow, permit nonce): `references/pola-bridge-cross-chain.md`.
- Scope Immunefi bisa berbasis **aset/repo**, bukan alamat: halaman Wormhole mendaftar Guardian Nodes, EVM (kecuali Circle Bridge), Solana, dsb. Hasil ekstraktor alamat = 0 adalah sinyal scope repo, bukan kerusakan skrip.
- `slither` melaporkan `severity` + `confidence` terpisah (mis. `abiencoderv2-array` High/High). Jangan menaikkan severity sendiri; kutip keduanya di laporan.
- Daftar detektor publik berubah antar versi Slither — pin versi di bukti agar nama check di laporan bisa direproduksi.

## Verifikasi

- `python3 scripts/scan_massal.py --sumber defillama --maks 50` → 50 kontrak teratas dengan risiko bytecode.
- `python3 scripts/scan_massal.py --addr 0x... --chain 1` → sumber terverifikasi + kandidat `file:line`.
- `python3 scripts/immunefi_scope.py <slug> --tulis` → alamat in-scope per chain (0 hasil = scope berbasis repo; lanjut klon).
- Kontrol negatif: kontrak yang fungsinya ber-modifier `onlyOwner`/`onlyRole` tidak boleh muncul sebagai `withdraw tanpa guard`; bila muncul, daftar negatif regex bocor.
- Laporan sah hanya bila ada PoC lulus 3× di fork + kontrol negatif + angka kehilangan + alamat in-scope.

## Sumber diperiksa

- `https://raw.githubusercontent.com/crytic/slither/master/docs/src/detectors/Detector-Documentation.md` — nama check, severity, confidence tiap detektor (dibuka 2026-12-21).
- `https://getfoundry.sh/forge/testing` — aturan suite test Forge, isolasi call, table testing (dibuka 2026-12-21).
- `https://immunefi.com/bug-bounty/wormhole/scope` — contoh scope berbasis aset (Guardian Nodes, EVM, Solana) tanpa daftar alamat (dibuka 2026-12-21).
- `https://github.com/DefiLlama/api-docs/blob/main/llms-free.txt` — sumber daftar protokol untuk panen alamat (hasil pencarian 2026-12-21).
