---
name: memecoin-launch-sniper
description: "Bangun bot snipe peluncuran memecoin Solana/EVM."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [crypto, solana, memecoin, sniper, mev, jito, pumpfun]
triggers: ["snipe peluncuran memecoin", "bot sniper pump.fun", "bundle jito", "token baru sekar"]
dependencies: [python3, solana-rpc, jito-block-engine, pumpfun-api, telegram-bot]
metadata:
  hermes:
    category: crypto-airdrop
    requires_toolsets: [terminal]
---

# Memecoin Launch Sniper

## When to use

- Membangun/menyesuaikan menjalankan bot yang membeli token **saat launch** di launchpad
  (pump.fun, Raydium LaunchLab / StonkFun, launchpad EVM).
- Diminta menilai/menyaring token baru sebelum dibeli, atau memasang alarm bot analisa Telegram.
- Butuh menimbang biaya MEV (bundle Jito, tip, prioritas) sebelum modal dikirim.

Untuk **mendeploy / mengelola koin milik operator sendiri** (panel launch, skor kesiapan,
dev buy, monitor bonding & alert), pakai skill `token-launch-ops` — bukan skill ini.

Bukan untuk: memindai daftar koin baru tanpa membeli (`solana-newcoin-scanner`), mengukur winrate
dompet (`wallet-winrate-scanner`), atau mengelola koin milik operator sendiri (`token-launch-ops`).

## Bot scanner Telegram pihak ketiga (@RickBurpBot, @tokenscan, sejenisnya)

Kalau operator minta bot ini "terhubung otomatis" ke bot analisa Telegram:

- **Bot Telegram tidak bisa mengirim pesan ke bot Telegram lain.** Ini aturan platform, bukan pilihan.
  Satu-satunya jalur adalah akun pengguna (Telethon/userbot) yang mengirim pesan ke bot itu dan membaca
  balasannya. Butuh akun Telegram operator login di VPS.
- Bot jenis ini balas dalam **hitungan detik** dan punya rate limit. Menjadikannya gerbang wajib
  berarti siap-siap melewatkan hampir semua koin dan berisiko akun operator dibatasi.
- **Penempatan yang benar: sebagai ALARM PARALEL, bukan gerbang pemblokir.** Beli tetap jalan atas
  gerbang on-chain yang instan; bot analisa dipanggil bersamaan, dan kalau dia menandai bahaya baru
  risk-exit. Alternatif: panggil hanya untuk token yang skornya pas-pasan, biar kuota hemat.
- Sebagian besar data bot analisa bisa diambil sendiri secara instan dan gratis dari on-chain
  (holder concentration, LP burn, mint/freeze authority). Pakai itu sebagai gerbang utama.

## Model MEV & rug (fakta Des 2026)

**Launchpad (pump.fun, halaman Fees 7 Des 2026).** Buat koin gratis (tanpa fee platform; hanya biaya
transaksi + deposit akun on-chain). Graduasi ke PumpSwap = **0,015 SOL** per koin, dipotong dari kurva
untuk pasangan SOL. Koin kini bisa dipasang dengan **SOL, USDC, atau Pair Asset lain** — sniper yang
mengasumsikan kuota selalu SOL akan salah menghitung harga awal. Fee creator/protokol/LP diambil dari
aset kutipan pool, bukan dari koin.

**Jalan masuk MEV (Jito, docs.jito.wtf).** Bundle = **maksimal 5 transaksi**, dieksekusi berurutan,
atomik, dan **dalam satu slot** (tidak bisa lintas slot); kalau satu gagal semua gagal. Revert
protection: `bundleOnly=true` (hanya sebagai bundle tunggal, dan `skip_preflight=true` selalu).
Tip minimum saja **tidak cukup** memenangkan lelang — setel juga priority fee. Endpoint bundle
menerima kunci `x-jito-auth` (UUID) atau query `uuid`. Klien siap pakai (npm, hasil pencarian
registry): `jito-js-rpc` 0.2.2, `@solana-mev-sdk/jito-client`, `@solana-mev-sdk/jito-tip-tx`.

**Peta rug yang harus masuk gerbang sebelum beli:** authority mint/freeze masih aktif; suplisitas
holder top-10 (bundle dev); LP belum di-burn/lock; penjualan dev dalam menit pertama; tax Token-2022
(transfer fee/hook). Angka yang dibaca dari chain harus disertai slot/waktu — data 5 detik bisa sudah basi
di jendela launch.

## Detail references
- `references/selalu-aktif.md` — Selalu aktif
- `references/referensi.md` — Referensi
- `references/gaya-penyerahan-ke-operator-ini.md` — Gaya penyerahan ke operator ini
- `references/analisa-koin-layak-beli-temuan.md` — berkas pendukung skill ini
- `references/analisa-manual-ca-dari-panel-dm.md` — berkas pendukung skill ini
- `references/analisa-website-coin-larp.md` — berkas pendukung skill ini
- `references/bad-wallet-detection-gaps.md` — berkas pendukung skill ini
- `references/blok-scan-tokenscan-publik.md` — berkas pendukung skill ini
- `references/cari-wallet-per-nominal-transaksi.md` — berkas pendukung skill ini
- `references/cepat-cek-jahat-single-flight.md` — berkas pendukung skill ini
- `references/copy-trade-wallet-mirror.md` — berkas pendukung skill ini
- `references/dev-ngeri-and-notif-consistency.md` — berkas pendukung skill ini
- `references/diagnosa-token-tidak-bisa-dijual.md` — berkas pendukung skill ini
- `references/early-detection-flow-signal.md` — berkas pendukung skill ini
- `references/entry-gate-floor-rise-and-liquidity.md` — berkas pendukung skill ini
- `references/execution-proof-before-funding.md` — berkas pendukung skill ini
- `references/fresh-wallet-detector.md` — berkas pendukung skill ini
- `references/gerbang-awal-pantau-dan-syarat-mustahil.md` — berkas pendukung skill ini
- `references/holder-and-dev-info-in-notif.md` — berkas pendukung skill ini
- `references/holder-info-onchain-and-notif-queue.md` — berkas pendukung skill ini
- `references/jahat-segera-dan-aturan-dump.md` — berkas pendukung skill ini
- `references/lane-naik-off-fokus-layak.md` — berkas pendukung skill ini
- `references/layak-beli-gate-backtest-1147.md` — berkas pendukung skill ini
- `references/layak-beli-scan-and-group-notif.md` — berkas pendukung skill ini
- `references/loosening-entry-gates-and-scan-list.md` — berkas pendukung skill ini
- `references/momentum-scanner-jalur-gratis-dan-uji-tembak.md` — berkas pendukung skill ini
- `references/momentum-scanner-prescreen-metadata.md` — berkas pendukung skill ini
- `references/notif-flood-dan-rate-cap.md` — berkas pendukung skill ini
- `references/onchain-buyer-forensics.md` — berkas pendukung skill ini
- `references/panel-tombol-scan-ca-ke-list-jahat.md` — berkas pendukung skill ini
- `references/per-source-gates-stonkfun.md` — berkas pendukung skill ini
- `references/pons-v2-robinhood-ear.md` — berkas pendukung skill ini
- `references/pumpdump-retro-and-recorder-caps.md` — berkas pendukung skill ini
- `references/pumpdump-wallet-tagging.md` — berkas pendukung skill ini
- `references/pumpfun-antirug-gate-verified.md` — berkas pendukung skill ini
- `references/pumpfun-solana-sniper-verified.md` — berkas pendukung skill ini
- `references/rh-pons-scan-dan-notif-dm.md` — berkas pendukung skill ini
- `references/rug-label-and-rejected-coin-visibility.md` — berkas pendukung skill ini
- `references/satu-notif-jahat-aman-dan-dobel-foto.md` — berkas pendukung skill ini
- `references/scan-jelek-likuiditas-tinggi.md` — berkas pendukung skill ini
- `references/scanner-stonkfun-tanpa-x.md` — berkas pendukung skill ini
- `references/telegram-freeze-dan-label-kuat.md` — berkas pendukung skill ini
- `references/telegram-panel-notif-and-mcap-gate.md` — berkas pendukung skill ini
- `references/telegram-user-login-from-vps-blocked.md` — berkas pendukung skill ini
- `references/telinga-cakupan-luas-gecko.md` — berkas pendukung skill ini
- `references/tema-tampilan-eye-notif.md` — berkas pendukung skill ini
- `references/wallet-blacklist-filter.md` — berkas pendukung skill ini
- `references/wide-network-scan-sources.md` — berkas pendukung skill ini
- `references/winrate-65-test-protocol.md` — berkas pendukung skill ini
- `references/winrate-backtest-and-ear-health.md` — berkas pendukung skill ini
- `scripts/uji_notif_nyala.py` — berkas pendukung skill ini

## Verifikasi

- Jalankan `scripts/uji_notif_nyala.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Urutan kerja (referensi)
- `references/urutan-kerja.md` — Urutan kerja
