---
name: airdrop-contract-money-hunter
description: "Use when hunting paid contract bugs or airdrops."
version: 1.3.0
author: Hermes Agent
license: MIT
tags: [crypto, airdrop, smart-contract, bug-bounty, flashloan]
triggers:
  - "cari uang dari airdrop"
  - "hunt bug kontrak dibayar"
  - "claim reward wallet"
dependencies: [python3, forge, slither, cast, curl, jq]
metadata:
  hermes:
    category: security
    tags: [crypto, airdrop, smart-contract, bug-bounty, flashloan]
    related_skills: [contract-mass-triage, contract-poc-gate, onchain-security-toolkit]
---

# AirDrop & Contract Money Hunter

Dua sumber uang dari dunia kontrak, dipisah tegas: **uang yang sudah jadi hak kita** (airdrop/reward
belum diklaim) dan **uang dari menemukan bug di kontrak yang MEMBAYAR** (program bounty/audit contest).

## When to use

- Operator menyuruh "cari uang dari kontrak/airdrop/wallet".
- Perlu cek apakah ada reward/airdrop belum diklaim untuk alamat yang kita kendalikan (EVM atau Solana).
- Perlu hunt bug kontrak dari program yang membayar (Immunefi, Sherlock, Cantina, HackenProof).
- Bukan untuk: mengeksploitasi kontrak hidup pihak ketiga yang tidak membayar (itu pencurian);
  memakai alamat/kunci milik orang lain; membuat akun ganda demi bonus referral.

## Batas yang mengikat (jangan dibengkokkan)

1. **Klaim hanya untuk alamat yang kita kendalikan.** Jangan pernah menyentuh dana pihak lain.
2. **Eksploitasi kontrak hidup pihak ketiga = DILARANG**, walau bugnya nyata: tidak ada yang membayar,
   dan itu pencurian (hukum pidana). Satu-satunya jalur sah: laporkan ke program yang membayar, dengan
   PoC di fork/local.
3. **Tidak ada mock-location/identitas palsu**, tidak ada botfarm akun. Akun ganda = diskualifikasi platform.
4. Recon hanya ke endpoint publik milik kontrak/platform; jangan menembus pagar auth atau captcha.

## Procedure

### A. Panen airdrop/reward yang jadi hak kita

1. Kumpulkan alamat: `/root/ladang-dana/creds/wallet-evm.json` (EVM), dompet Solana operator
   (mis. `F25UkUxs3QB1RT9DkzmRUBq6MUigkTrPwmKJWaKVLACn`, `GCwWQmcQuu5vzdS2ijVVjzMDjnD316ndMocXfsFyYT47`),
   `0x40019aeB0eD55914aa25429160a40691507434a0` (taskmarket), `0xf79b9b25240e5994e34792c922cdbc5b75513dce` (agentic).
2. **Merkl:** API v3 (`/v3/rewards?user=<alamat>`) sudah **dideprekasi**; endpoint terkini adalah
   keluarga `/v4/users/{address}/rewards/*`. Pindai dengan v4 bila tersedia; bila masih memakai v3,
   catat bahwa jawabannya bisa berhenti. Jeda **minimal 1 detik** antar alamat; HTTP 429 → backoff
   20-30 detik (jangan spam, IP bisa diblokir). Balasan `{}` = tidak ada reward (kontrol negatif yang baik).
3. **Discovery airdrop baru:** RSS `https://airdrops.io/feed/` (200). Catat nama, jaringan, tanggal
   tutup, syarat.
4. Untuk setiap reward/kampanye yang muncul: catat chainId, token, jumlah, apakah butuh `claim()` on-chain,
   lalu klaim **hanya kalau** alamat kita benar dan wallet punya gas.
5. Semua hasil ditulis ke `AIRDROP-HASIL.jsonl`; yang bernilai > 0 dikabari Telegram.

### B. Hunt bug kontrak yang membayar

0. **Inventaris target (Immunefi, tanpa login):** `python3 scripts/immunefi_program.py --tanpa-kyc --tulis`.
   Akun Immunefi kita sudah terverifikasi login (kredensial 0600 `/root/ladang-dana/creds/immunefi.json`).
   Daftar mentah: `IMMUNEFI-PROGRAM.jsonl`.
1. Ambil **scope resmi** program (Immunefi/Sherlock/Cantina/HackenProof): daftar alamat + repo + in/out of scope.
2. Untuk tiap alamat: tarik sumber terverifikasi — Sourcify **v2** (v1 dimatikan sejak 7 Juli 2026):
   `https://sourcify.dev/server/v2/contract/<chain>/<addr>?fields=all` → `sources[].content`
   (+ `proxyResolution`). `scripts/contract_scan.py` sudah memakai v2 dan menulis tiap sumber ke berkas
   `.sol`; tanpa sumber → tandai `perlu-sumber`, jangan mengarang pola dari bytecode.
   Program berbasis **repo** (scope penuh tautan GitHub, nol `0x…`) → klon `--depth 1` + pola/slither,
   alatnya di skill `contract-mass-triage` (+ `../contract-mass-triage/references/pola-bridge-cross-chain.md`).
3. Jalankan `slither <target>` (terpasang di `/usr/local/bin/slither`) + `scripts/contract_scan.py`
   (pola: withdraw tanpa access control, oracle trust, reentrancy, rounding, ini/init, upgrade tanpa guard).
4. Setiap kandidat WAJIB lewat gerbang: bisa dibuat PoC (forge/anvil lokal atau fork), ada kehilangan
   terukur, dan **masuk scope** program yang membayar. Kandidat tanpa tiga itu = catat di ledger,
   jangan dilaporkan.
5. PoC di fork/local saja (`forge test --fork-url`), tidak pernah transaksi nyata ke kontrak pihak lain.
6. Tulis laporan sesuai panduan platform (dampak jelas, langkah reproduksi, PoC, asumsi). Immunefi
   menekankan laporan yang tajam dan dampak terukur — lihat sumber di bawah.

## Contoh

```bash
# cek reward alamat sendiri (Merkl v4; v3 sudah deprecated)
curl -s "https://api.merkl.xyz/v4/users/<address>/rewards" | jq . | head -40

# tarik sumber terverifikasi Sourcify v2 (v1 mati) untuk alamat scope
curl -s "https://sourcify.dev/server/v2/contract/8453/<address>?fields=all" | jq -r '.sources[0].path'

# bukti bug hanya di fork lokal — tidak pernah tx nyata ke kontrak pihak lain
forge test --fork-url "$RPC_URL" --match-test testExploit -vvv
```

## Pitfalls / edge case

- **Sourcify v1 sudah dihapus** (404 "API v1 is removed") → hanya v2 yang jalan; jangan menulis ulang jalur lama.
- **Merkl v3 deprecated → v4**: `/v4/users/{address}/rewards/*`. Jangan menyimpulkan "tidak ada airdrop"
  hanya karena endpoint v3 tidak menjawab.
- **Merkl 429** setelah beberapa panggilan cepat → pace 1/detik, backoff 20-30 s.
- Endpoint klaim chain lain (Arbitrum/Optimism/ZkSync/Linea/Scroll) **belum terverifikasi** dari VPS ini —
  jangan mengklaim hasilnya; tandai `belum-diuji` sampai benar-benar dibalas 200.
- Blok Base sekarang **~250 ms** (bukan 2 s) → jendela blok jauh lebih lebar dari perkiraan lamamu.
- RPC Base yang punya arsip (untuk `eth_call` historis): `base-rpc.publicnode.com`, `1rpc.io/base`,
  `base.drpc.org`, `mainnet.base.org`, `base.gateway.tenderly.co` (yang terakhir mudah 429 bila borongan).
- `eth_getLogs` dengan jendela besar bisa balas **kosong tanpa galat** → pecah per 500-2.000 blok dan
  cross-check 2 RPC.
- Reward yang "kelihatan" dari dashboard protokol bukan bukti bisa dicairkan: wajib ada jalur `claim`
  yang dipanggil hidup dan tx hash-nya tercatat.

## Kriteria selesai

- [ ] Setiap alamat yang dipindai adalah milik kita; tidak ada kunci/alamat pihak lain disentuh.
- [ ] Setiap reward/klaim punya tx hash; setiap kandidat bug punya PoC yang lulus di fork.
- [ ] Kandidat tanpa bukti tidak dilaporkan; dicatat di ledger sebagai kandidat.
- [ ] Scope program diverifikasi (in-scope) sebelum laporan dikirim; format sesuai platform.
- [ ] Hasil ditulis ke `AIRDROP-HASIL.jsonl` / ledger; yang bernilai > 0 dilaporkan ke operator.

## Verifikasi

- `python3 scripts/airdrop_scan.py` → mencetak per alamat: jumlah kampanye, jumlah reward, bukti HTTP tiap sumber.
- `python3 scripts/contract_scan.py --chain 8453 --addr 0x...` → mencetak sumber terverifikasi (Sourcify)
  + daftar kandidat ber-`file:line` (atau menyatakan sumber tidak tersedia jujur).
- Aturan laporan: temuan uang hanya dianggap nyata bila ada tx hash (klaim) atau PoC lulus (bug).
  Selain itu: kandidat.

## Sumber

- Merkl — User rewards (endpoint v4): https://developers.merkl.xyz/integrate-merkl/user-rewards
  (dibuka 2026-12-21); endpoint v3 lama: https://docs.merkl.xyz/integrate-merkl/deprecated-v3-endpoints
  (dicari 2026-12-21).
- Sourcify — API docs (v1 dimatikan 7 Juli 2026, v2 `/v2/verify/{chainId}/{address}`):
  https://docs.sourcify.dev/docs/api/ (dibuka 2026-12-21).
- Immunefi — How to Submit Bug Reports That Get Paid:
  https://immunefi.com/blog/security-guides/how-to-submit-bug-reports-that-get-paid (dibuka 2026-12-21).
- Referensi internal: `references/flashloan-dan-batas-hukum.md`,
  `../contract-mass-triage/references/pola-bridge-cross-chain.md`.
