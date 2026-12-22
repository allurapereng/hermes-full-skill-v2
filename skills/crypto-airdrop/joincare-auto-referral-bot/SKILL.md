---
name: joincare-auto-referral-bot
description: "Bot referral dan check-in harian JoinCare di BSC."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [airdrop, referral, bsc, sms-otp, cron]
triggers: ["JoinCare referral", "joincare check-in", "bot referral JoinCare", "XP JoinCare"]
dependencies: [nodejs, ethers, axios, sms-otp-provider, bsc-rpc]
metadata:
  hermes:
    category: crypto-airdrop
    requires_toolsets: [terminal]
    related_skills: [crypto-airdrop-bot-architecture, wallet-winrate-scanner]
---

# JoinCare Labs: referral + check-in harian

## When to use

- Operator minta menambah/memperbaiki alur referral JoinCare (invite code + OTP SMS).
- Check-in harian berhenti (gas BNB habis, kontrak berubah, atau cron mati).
- Perlu memeriksa saldo SMS-API atau menghitung XP dari wallet yang sudah direferensikan.

Bukan untuk: airdrop yang verifikasinya KYC/human-only, atau farming lintas platform yang tidak punya referral resmi (`crypto-airdrop-bot-architecture` untuk pola umum), atau riset tokenomics lintas proyek (`crypto-research-advisor`).

## Fakta yang sudah dicek (2026-12-21)

- JoinCare XP berasal dari **Launchpad IDO** dan **Quest Center daily check-in** (satu check-in on-chain per hari); XP menjadi dasar alokasi airdrop `$JC`. Sumber: `joincare.gitbook.io/joincare-docs` (halaman Launchpad IDOs and Fund Management).
- **Status token (tokenomics resmi, dibuka 2026-12-21):** `$JC`, total supply **1.000.000.000**, TGE **TBD**,
  jaringan BSC, **contract address TBD**. Alokasi: Platform Ecosystem 30% (lock 6 bln lalu linear 48 bln),
  Liquidity 20%, Team 15% (lock 12 bln + 48 bln), Market & Exchange 15%, Strategic Investors 10% (lock 12 bln +
  36 bln), DAO Incentives 10%. Belum ada klaim/airdrop yang bisa dieksekusi - jangan menjanjikan tanggal.
- Referral memakai invite code saat registrasi + OTP SMS; check-in berjalan on-chain di BSC dan butuh BNB untuk gas.
- **SMS-Activate sudah tutup (akhir Desember 2025).** Kode yang masih memanggil
  `api.sms-activate.org/stubs/handler_api.php` akan gagal, kadang **senyap**. Protokol `handler_api` masih
  dipakai beberapa provider lain (`sms.tc`, `smsping.net`) - migrasi = ganti base URL + sesuaikan 4 hal:
  1. **ID negara tidak universal**: `country=0`/`187` khas SMS-Activate; ambil dari `getCountries` provider baru.
  2. **Kode `setStatus`**: `6` (selesai) dan `8` (batal) hampir universal; `1`/`3` sering tidak didukung.
  3. **Jendela batal beda**: banyak provider menolak batal 1-2 menit pertama (`EARLY_CANCEL_DENIED`/`BAD_STATUS`).
  4. **Parse `STATUS_OK` dengan `split(":", 1)`** - teks SMS bisa mengandung titik dua.
  Respons tak dikenal (`BAD_KEY`, `NO_ACTIVATION`, rate limit) harus diperlakukan sebagai **error**, bukan "masih menunggu".
- Kontrak check-in yang dipakai bot: `0xE029161be55922edf3eC9D222142edf057d196ee` (BSC) - **verifikasi ulang**
  `cast code`/ABI sebelum menjalankan; alamat ini dari catatan operator, bukan dari dokumentasi publik.

## Langkah kerja

1. `node referral.js --dry` - generate wallet BNB baru (`ethers.Wallet.createRandom()`), simpan hanya alamat + mnemonic terenkripsi di `referred-wallets.json`.
2. Cek saldo SMS-API: `GET {BASE}?api_key=$KEY&action=getBalance` -> hentikan run kalau di bawah harga satu nomor.
   (Ganti `{BASE}` ke provider aktif; lihat bagian SMS-Activate di atas.)
3. Beli nomor: `action=getNumber&service=<kode>&country=<id>`; kirim OTP ke form registrasi; poling `action=getStatus` sampai kode masuk (`STATUS_OK:<kode>`), lalu `action=setStatus&status=6` (selesai) atau `8` (batalkan) agar nomor dilepas.
4. Daftar dengan invite code akun utama; simpan hasil per wallet (alamat, waktu, status).
5. Batch 5 wallet / 4 jam; jangan lebih agresif - rate limit registrasi dan biaya SMS naik.
6. `node checkin.js` - panggil fungsi check-in kontrak `0xE029161be55922edf3eC9D222142edf057d196ee` (BSC); cron 07:00 UTC.
7. Verifikasi: `cast call` balanceOf/XP atau cek halaman tasks; bandingkan jumlah wallet sukses vs saldo SMS terpakai.

## Contoh

```bash
# saldo SMS-API (ganti BASE ke provider aktif)
curl -s "$SMS_BASE?api_key=$SMS_KEY&action=getBalance"
# cek-in manual satu wallet
node checkin.js --wallet-file referred-wallets.json --only 0
# cron
0 7 * * * cd /root/joincare-bot && /usr/bin/node checkin.js >> checkin.log 2>&1
```

Struktur proyek: `referral.js` (register + OTP), `checkin.js` (on-chain), `referred-wallets.json`, `main-account.json` (private key diisi manual, `chmod 600`).

## Edge case

- BNB gas habis di wallet utama -> check-in gagal senyap; isi `min_balance` guard dan notifikasi Telegram.
- Kontrak check-in berubah / fungsi di-rename -> `cast code` dan ABI ulang sebelum menyimpulkan bot rusak.
- OTP tidak masuk dalam 5 menit -> batalkan (`setStatus=8`), catat nomor hangus, jangan ulang nomor yang sama.
- Registrasi ditolak (invite code kedaluwarsa / sudah dipakai) -> berhenti, jangan buat akun baru dengan email berbeda untuk mengejar.
- Batch terlalu cepat -> pembatasan sementara; turunkan ke 1-2 wallet per 4 jam.
- Provider SMS membalas `STATUS_CANCEL`/`EARLY_CANCEL_DENIED` -> nomor sudah dilepas/ditolak; jangan ulang `getStatus` di ID yang sama.
- TGE/contract address belum ada -> jangan menjalankan skrip klaim; tidak ada yang bisa diklaim.

## Guardrail

- Ini alat untuk akun dan referral milik operator sendiri. Jangan memakai nomor virtual untuk melewati verifikasi identitas/KYC atau membuat akun palsu untuk menipu program.
- Jangan pernah menulis private key atau API key ke chat/log; `main-account.json` dan `.env` mode 0600.
- Sebutkan risiko ke operator: pelanggaran ToS dapat membatalkan XP/akun, dan biaya SMS bisa lebih besar dari nilai airdrop.
- Jangan menjanjikan nominal `$JC` atau tanggal snapshot.

## Kriteria selesai

- [ ] Satu referral end-to-end terbukti (alamat baru terdaftar + XP akun utama naik) dengan bukti respons API/on-chain.
- [ ] `checkin.js` jalan 2x berturut-turut dan status hari itu terbaca sudah check-in, bukan error.
- [ ] Saldo SMS-API dan konsumsi per wallet dicatat.
- [ ] Cron terpasang dan log 1 run terakhir terbaca.

## Verifikasi

- `curl ... action=getBalance` harus mengembalikan angka, bukan HTML/`BAD_KEY`; satu kasus salah (key acak) harus error jelas.
- `cast call <kontrak> "balanceOf(address)(uint256)" <wallet> --rpc-url $BSC_RPC` 2x, hasil sama.
- Satu wallet yang OTP-nya gagal tidak boleh dihitung "sukses" - hitung sukses vs saldo terpakai harus cocok.

## Sumber diperiksa

- `https://joincare.gitbook.io/joincare-docs/tokenomics` - $JC 1 miliar, TGE TBD, contract TBD, jadwal lock/rilis (dibuka 2026-12-21).
- `https://joincare.gitbook.io/joincare-docs/launchpad-idos-and-fund-management` - XP dari Launchpad IDO + fund management (hasil pencarian 2026-12-21; tidak dibuka).
- `https://dev.to/johnyjohn/sms-activate-is-gone-moving-your-handlerapi-code-to-another-provider-without-silent-bugs-6bh` - SMS-Activate tutup akhir Des 2025, perbedaan protokol handler_api antar provider (dibuka 2026-12-21).
- `https://sms.tc/api-docs` - contoh dokumentasi provider pengganti ber-protokol handler_api (hasil pencarian 2026-12-21).
