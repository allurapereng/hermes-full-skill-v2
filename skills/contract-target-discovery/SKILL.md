---
name: contract-target-discovery
description: 'Use when hunting contracts whose balance is grabbable.'
version: 1.6.0
author: Hermes Agent
license: MIT
category: crypto
tags: [web3, security, discovery, sourcify, rpc, flashloan]
triggers: [cari kontrak yang dananya bisa diambil, kontrak ber-saldo tanpa penjaga, target baru sebelum audit]
dependencies: [python3, duckdb, foundry, rpc]
metadata:
  hermes:
    category: crypto
    tags: [web3, security, discovery, sourcify, rpc, flashloan]
    related_skills: [contract-mass-triage, airdrop-contract-money-hunter, onchain-security-toolkit]
---
# Target Emergent — cari kontrak yang saldonya BISA dioper

Kriteria uang, bukan kriteria rapor: yang dikejar hanya kontrak yang **memegang saldo** DAN punya
fungsi pemindah dana **tanpa penjaga** yang mengirim ke `msg.sender` (atau `selfdestruct(msg.sender)`).
Dua syarat itu terpenuhi = saldo bisa dipindahkan ke wallet kita tanpa izin siapa pun.

**Hukum biaya (berlaku pada SEMUA alat di sini):** tiap transaksi harus punya alasan untung yang lebih besar dari
biaya gasnya — pagar nilai (kontrak memegang nilai nyata) + ambang laba (≥ 3–5× gas) diperiksa SEBELUM kirim.
Alat yang menembak tanpa pagar hanya memindahkan saldo gas ke rantai tanpa hasil, dan operator menilainya dari
tabel masuk/keluar, bukan dari jumlah percobaan.

**Hukum notifikasi:** operator hanya ingin diberi tahu saat UANG bergerak (tx terkirim, saldo kita naik). Kandidat,
`eth_call` lolos, dan buntu TIDAK dikirim ke chat — cukup ke ledger/berkas. Notif "kandidat" membuat sesi terasa
ramai padahal nol pendapatan.

## When to Use

- Diminta "cari kontrak yang ada bug-nya / bisa diambil dananya".
- Butuh daftar target baru ber-saldo sebelum audit dalam.
- Perlu menyapu kontrak baru sedunia tanpa API berbayar.

- Bukan untuk: memindai ratusan kontrak untuk laporan bounty (pakai `contract-mass-triage`), atau menguji di mainnet tanpa fork lokal.

## Sumber target (semua gratis, tanpa kunci)

1. **Sourcify dataset publik** — seluruh basis data kontrak terverifikasi dunia diekspor harian sebagai Parquet:
   daftar objek `https://export.sourcify.dev/?prefix=v2/`, ambil berkas `contract_deployments/*` dengan
   **LastModified terbaru** (JANGAN pakai nomor id terbesar — id besar bukan data terbaru), baca dengan duckdb
   `read_parquet`. Kolom penting: `chain_id`, `address` (BLOB → `'0x'||lower(hex(address))`), `contract_id`, `created_at`.
2. RPC gratis per chain: `https://chainid.network/chains.json` (2974 chain) → pilih endpoint publik yang hidup.
3. Sumber kontrak: Sourcify v2 `https://sourcify.dev/server/v2/contract/{chain}/{addr}?fields=all`
   (API v1 SUDAH DIHAPUS; v2 bisa 429 → jeda 2-3 detik, dan pakai dataset untuk volume besar).

## Jebakan

- Ekspor Parquet Sourcify bersifat **append-only**: berkas diurutkan `created_at`, hanya berkas terbaru tiap tabel yang masih tumbuh, dan berkas lama berubah hanya bila ada kontrak dihapus. Jangan memilih berkas berdasarkan id/nomor terbesar.
- Untuk kontrak tanpa sumber, `whatsabi` mengekstrak selector dari bytecode dan menyelesaikan proxy; ia melengkapi (bukan menggantikan) Sourcify v2 — pakai untuk triase awal, lalu tetap minta sumber ke Sourcify.
- `whatsabi` menyediakan lookup ABI ke Sourcify/Etherscan/4byte; hasil lookup bisa kosong untuk selector non-standar — selector tanpa signature bukan berarti fungsi tidak ada.

## Verifikasi

- `python3 scripts/pilih_selector.py --berkas <daftar> --rantai <id> --keluar SEL.jsonl` → fungsi bernilai yang benar-benar ada di bytecode, lalu `python3 scripts/tembak_sel.py --sel SEL.jsonl --maks 40`.
- `python3 scripts/cari_takeover.py --mode blok --blok 45 --rantai 1,56 --ambang 0.0006` → kandidat peringkat dengan skor kelas.
- `python3 scripts/uji_kendali.py <jsonl> --wallet <alamat>` → hanya yang `BISA-UPGRADE` dihitung kendali nyata.
- `python3 scripts/cari_oper.py --maks 1500 --ambang 0.0005` → mode dataset (volume; harapkan hasil tipis).
- Kontrol negatif: kontrak dengan `onlyOwner`/modifier akses pada fungsi yang sama wajib gugur di `pilih_selector.py`; bila lolos, daftar negatif regex bocor.
- Bukti akhir = `balanceOf(<wallet>)`/`eth_getBalance(<wallet>)` naik setelah tx; `status: 1` pada receipt bukan bukti dana pindah.

## Rujukan lanjutan

- `references/biaya-gas-penentu-apakah-hari-ini-bisa-jalan.md`
- `references/negatif-keras-yang-sudah-dibuktikan-jangan-d.md`
- `references/procedure.md`
- `references/pitfalls.md`
- `references/menembak-claim-drip-fungsi-tanpa-argumen.md`
- `references/kolam-target-dedup-permanen-jembatan-inventa.md`
- `references/jalur-uang-flash-loan-mesin-fl-scan-v2.md`
- `references/gerbang-nilai-kandidat-kelas-wajib-berdana-d.md`
- `references/memilih-fungsi-baca-bytecode-jangan-menebak.md`

## Sumber diperiksa

- `https://docs.sourcify.dev/docs/repository/download-dataset/` — ekspor Parquet harian di `export.sourcify.dev`; `contract_deployments` 6,9 GB / 64 berkas, urut `created_at` (dibuka 2026-12-21).
- `https://raw.githubusercontent.com/crytic/slither/master/docs/src/detectors/Detector-Documentation.md` — daftar detektor publik + severity/confidence (dibuka 2026-12-21).
- `https://github.com/shazow/whatsabi/blob/main/README.md` — ekstraksi selector dari bytecode, resolusi proxy, lookup ke Sourcify/Etherscan/4Byte (dibuka 2026-12-21).
- `https://docs.sourcify.dev/docs/repository/download-dataset` — ekspor Parquet harian, append-only, urut `created_at` (dibuka 2026-12-21).
- `https://docs.sourcify.dev/blog/apiv2-lookup-endpoints` — endpoint lookup API v2 (hasil pencarian 2026-12-21).
