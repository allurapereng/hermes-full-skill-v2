---
name: fomo-tracker
description: "Lacak dompet dan profil FOMO di panel /fomo."
version: 1.2.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [solana, tracker, panel, privy, whale]
triggers: ["fomo panel", "track wallet FOMO", "profil FOMO", "whale tracker"]
dependencies: [python3, pm2, privy-session, solana-rpc, dexscreener-api]
metadata:
  hermes:
    category: crypto-airdrop
    requires_toolsets: [terminal, browser]
    related_skills: [solana-newcoin-scanner, belijual-panel, solana-token-safety-check]
---

# Pelacak FOMO / dompet (panel `/fomo`)

Proyek: `/root/fomo` (pm2 `fomo`, port 8105, proksi `/fomo` di `web/panel.py` solscan).
Dua mode: **DOMPET** (jalan tanpa login) dan **PROFIL FOMO** (butuh token sesi).

## When to use

- Operator minta melacak aktivitas satu dompet atau profil FOMO (trades/whales).
- Panel `/fomo` menampilkan baris aneh (`TUKAR ? $0.0`, jeda melar, CA saja) dan perlu diperbaiki.
- Mode PROFIL gagal login dan perlu dibedakan dari bug.
- Menambah kolom kontrak tampilan (nama koin, CA salin, TELAT, jeda).

Bukan untuk: scanner koin baru Solana (`solana-newcoin-scanner`), panel gerbang beli (`belijual-panel`), atau cek keamanan token (`solana-token-safety-check`).

## Login FOMO hanya Apple/Google (bukan salah kita)

- `POST https://auth.privy.io/api/v1/passwordless/init` -> **403 `Login with email not allowed`**.
- `POST https://auth.privy.io/api/v1/siwe/init` (dompet) -> **403 `Login with wallet not allowed`**.
- Tombol "Start trading" melempar ke `appleid.apple.com`. OAuth hanya Apple/Google/GitHub/Twitter. Karena itu agen tidak bisa mendaftarkan akun sendiri - harus sesi milik operator.
- Ini konsisten dengan desain Privy: **metode login diatur per aplikasi** (email/wallet/SIWE/OAuth diaktifkan di dashboard). Dokumen Privy "Configure login methods": semua SDK klien menuntut minimal satu metode aktif, dan email/SMS/wallet/SIWE diaktifkan di halaman **Authentication** dashboard masing-masing app. Jadi 403 "… not allowed" = metode itu tidak diaktifkan untuk app FOMO, bukan bug jaringan. Sumber: `docs.privy.io/basics/get-started/dashboard/configure-login-methods`.
- Token bisa diambil dari cookie `privy-token` (bukan hanya localStorage) - cookie ini berisi access token yang sama dan langsung bisa dipakai.
- Cek juga: Privy mendokumentasikan OTP email/SMS kedaluwarsa **10 menit**; kalau alur login menyertakan OTP, jangan retry memakai kode lama.

## Bentuk data activity -> trade

- `activityType: "swap"` = trade; **`"transfer"` = setor/tarik, WAJIB dibuang** (dulu muncul sebagai baris `TUKAR ? $0.0` yang mengacaukan feed).
- PnL per trade dihitung dari riwayat activity yang sama (harga rata-rata beli per mint, diproses dari tertua -> terbaru). **Jangan lewatkan `pnl_hitung()` milik server**: di sana `d_tok` selalu positif sehingga semua baris dianggap BELI dan PnL hilang - trade ber-flag `dari_fomo` harus di-`continue`.

## Kontrak tampilan panel (permintaan operator)

- Tiap baris trade WAJIB menampilkan **nama + simbol koin**, bukan potongan CA saja.
- **CA penuh** ditampilkan utuh dan **klik = salin** (konfirmasi "CA disalin"); jangan pakai tautan explorer di kolom CA.
- Kolom **TELAT** per baris (detik) + kotak **jeda rata-rata (min-maks)**.
- Jeda hanya dihitung untuk transaksi yang lahir SESUDAH pemantauan mulai (`ts >= STATE["mulai"]`). Trade hasil penelusuran awal diberi `jeda = None` (arsip) - kalau ikut dihitung, angkanya melar 40 detik.
- Nama koin dari DB scanner (`/root/solscan/data/solscan.db`, tabel `koin`), cadangan Dexscreener `latest/dex/tokens/<mint>`, di-cache per mint. **DexScreener membatasi 60 request/menit** per endpoint (referensi API, 2026-12-21) - panggilan per render akan habis dan memberi 429; cache per mint + TTL wajib.
- Mode yang belum berfungsi harus DITANDAI di UI (mis. opsi "- BELUM BERFUNGSI" + kotak status mode), bukan disembunyikan.

## Langkah kerja

1. Tentukan mode: DOMPET (alamat langsung) atau PROFIL (butuh sesi operator).
2. Untuk mode dompet: `POST /fomo/api/set` dengan `mode`, `target`, `interval`, lalu `POST /fomo/api/jalan {"on":true}`.
3. Cek `/fomo/api/data`: hitung baris `swap`, pastikan jumlah `transfer` yang dibuang tercatat.
4. Untuk nama koin: resolve dari DB scanner -> fallback Dexscreener -> cache; jangan panggil API per render.
5. Tambah/perbaiki kolom UI, lalu verifikasi lewat DOM (`document.body.innerText`) - bukan hanya "patch sukses".

## Contoh

```bash
curl -s http://127.0.0.1:8080/fomo/api/data | python3 -m json.tool | head -20
curl -s -X POST http://127.0.0.1:8080/fomo/api/set -H 'content-type: application/json' \
  -d '{"mode":"dompet","target":"<alamat>","interval":4}'
curl -s -X POST http://127.0.0.1:8080/fomo/api/jalan -H 'content-type: application/json' -d '{"on":true}'
```

## Edge case

- Profil FOMO 403 saat login -> sesi operator belum ada/kedaluwarsa (atau metode login dimatikan di dashboard Privy app itu); jangan coba buat akun baru.
- Swap dengan dua leg (SOL->token->SOL) -> pastikan tidak dihitung dua trade; kelompokkan per tx signature.
- Mint tidak ada di DB scanner dan Dexscreener timeout -> tampilkan `nama tidak diketahui`, jangan CA saja.
- `STATE["mulai"]` di-reset -> jeda semua baris lamanya ikut terhitung; simpan `mulai` dan arsipkan baris lama.
- Dompet dengan ribuan activity -> batasi jendela waktu, jangan fetch seluruh riwayat tiap siklus.
- Dexscreener 429 -> tandai `nama tidak diketahui` sementara, jangan retry beruntun (60 req/menit).

## Guardrail

- Hanya sesi dan data milik operator; jangan mengekstrak token sesi dari perangkat lain, jangan membagikan cookie/token.
- Jangan menampilkan atau mengirim token sesi ke chat/log.
- Jangan membuang baris tanpa jejak: catat jumlah yang difilter.
- Jangan menampilkan angka PnL yang belum ditutup (uPnL dicampur realisasi).

## Kriteria selesai

- [ ] `/fomo/api/data` memuat baris swap dengan nama + simbol, CA penuh, dan TELAT.
- [ ] Baris `transfer` terbukti dibuang (jumlah tercatat), tidak muncul `TUKAR ? $0.0`.
- [ ] Jeda dihitung hanya untuk tx pasca-`STATE["mulai"]`; baris arsip `jeda=None`.
- [ ] Perubahan UI terverifikasi via DOM, bukan hanya di kode.

## Verifikasi

- Hitung di respons: jumlah `swap` + jumlah `transfer` yang dibuang = jumlah activity mentah.
- Satu dompet dengan activity < 1 jam: `jeda` hanya untuk tx setelah `mulai`; baris sebelumnya `None`.
- Uji satu mint tanpa nama di DB: harus fallback Dexscreener -> cache; matikan jaringan -> `nama tidak diketahui`.
- Cek DOM (`document.body.innerText`) memuat nama+simbol dan tombol salin CA, bukan hanya respons API.

## Sumber diperiksa

- `https://docs.privy.io/basics/get-started/dashboard/configure-login-methods` - metode login diaktifkan per app di dashboard; SDK menuntut minimal satu metode; OTP 10 menit (dibuka 2026-12-21).
- `https://docs.dexscreener.com/api/reference` - batas 60 request/menit per endpoint (dibuka 2026-12-21).
- `https://docs.privy.io/authentication/user-authentication/login-methods/wallet` - login wallet/SIWE terpisah dari email (hasil pencarian 2026-12-21; tidak dibuka).
