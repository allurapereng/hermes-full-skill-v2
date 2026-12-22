---
name: token-launch-ops
description: "Use when launching or monitoring your own token."
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [memecoin, pumpfun, solana, launch, panel, monitor, metadata]
metadata:
  hermes:
    tags: [memecoin, pumpfun, solana, launch, panel, monitor, metadata]
    related_skills: [memecoin-launch-sniper, solana-newcoin-scanner, live-web-dashboard]
---

# Operasional peluncuran token sendiri

Kelas: membangun / merawat panel untuk **mendeploy dan mengelola koin milik operator sendiri**
(pump.fun / launchpad sejenis) — metadata, kesiapan rilis, ukuran dev buy, dan pemantauan
setelah live. Bukan untuk membeli koin orang lain (itu `memecoin-launch-sniper`).

## When to Use

- Operator minta panel "buat token baru" lengkap dengan wallet, logo, sosial, tombol dev beli/jual.
- Operator bertanya "apa yang bikin koin menarik / naik" dan ingin fiturnya masuk panel.
- Operator minta pemantauan koin sendiri: bonding, volume, holder, alert Telegram.
- Operator minta bot yang beli-jual sendiri supaya koin "kelihatan hidup" → lihat bagian Batas.
- Operator minta teks peluncuran (bio X, deskripsi token, lore, tweet) → `references/brand-copy.md`.

## Bentuk panel yang terbukti

Empat tab, satu proses Flask + PM2, satu port, diproksikan lewat pintu panel induk
(`live-web-dashboard` bagian "Panel induk 8080"):

1. **BUAT TOKEN** — wallet dev, nama/simbol/deskripsi, logo (unggah atau URL), X, web, Telegram.
2. **DAYA TARIK** — skor kesiapan 0–100 + brand kit + kalkulator dev buy.
3. **MONITOR** — koin yang dipantau, ambang alert, notifikasi Telegram.
4. **DOMPET / SETELAN** — saldo, mode uji/asli, RPC.

## Skor kesiapan (yang benar-benar dinilai calon pembeli)

Bobot yang dipakai dan alasannya — jangan diganti jadi "jumlah follower" atau metrik karangan:

| Komponen | Bobot | Cara menilai |
|---|---|---|
| Logo | 20 | **unduh** gambar, ukur `PIL.Image.size`; skor penuh kalau sisi ≥400 px dan rasio ≥0,85 |
| Deskripsi | 20 | jumlah kata ≥20, bukan HURUF KAPITAL semua |
| Akun X | 15 | format `@handle` atau `x.com/handle` |
| Website | 15 | `GET` sungguhan, skor penuh kalau status <400 |
| Telegram | 10 | format `t.me/...` |
| Nama | 8 | 3–32 huruf, bukan "test/coin/token" |
| Simbol | 7 | `[A-Z0-9]{2,8}` |
| Banner | 5 | opsional, gambar terbaca |

Aturan yang membuat skor ini berguna: **setiap komponen yang bisa diperiksa, diperiksa**
(logo diunduh dan diukur, web di-fetch). Skor yang cuma menghitung "field tidak kosong"
memberi 100 untuk koin yang logonya 100×30 px dan websitenya mati.

Keluarkan juga **brand kit** (simpan sekali, satu tombol mengisi form deploy) — operator
membuat beberapa koin dengan identitas yang sama.

## Kalkulator dev buy (kurva pump.fun)

```
vsol = 30 SOL · vtok = 1.073.000.000 token · fee 1%
masuk   = SOL × 0.99
vtok2   = (vsol × vtok) / (vsol + masuk)
token   = vtok - vtok2
harga2  = (vsol + masuk) / vtok2
mcap    = harga2 × 1e9
```

Selalu tampilkan **porsi supply** yang didapat dev, bukan cuma jumlah token: dev buy yang
menguasai >5% supply adalah alasan pertama orang menjauh. Angka mcap awal (±28 SOL) penting
supaya operator tidak kaget melihat "market cap $2.700" padahal isinya baru 0,5 SOL.

## Monitor koin sendiri — sumber data yang nyata

- **Harga / mcap / volume / likuiditas / jumlah beli-jual**: `GET https://api.dexscreener.com/latest/dex/tokens/<mint>`,
  ambil pair dengan likuiditas terbesar. Gratis, tanpa kunci. `pairs` kosong = belum terindeks
  (bukan nol) — tulis "belum terbaca".
- **Bonding %**: baca akun kurva pump.fun, PDA `["bonding-curve", mint]` pada program
  `6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P`. Layout: discriminator 8 byte, lalu lima `u64`
  (vtok, vsol, rtok, rsol, supply), `complete` di offset 48. `bonding = rsol/1e9/85×100`.
- **Koin yang sudah graduate melaporkan `rsol = 0`** → kalau tidak dikoreksi, panel menampilkan
  bonding 0% untuk koin yang justru sudah lulus. Paksa `bonding = 100` saat `complete` benar.
- **Konsentrasi holder**: `getTokenLargestAccounts` hanya mengembalikan **20 akun terbesar**.
  Labeli "top-10 dari 20 akun terbesar", jangan "jumlah holder" — total holder butuh indekser.
- **Alert**: satu cooldown per JENIS alert (30 menit), bukan satu cooldown global; kalau tidak,
  alert bonding menelan alert volume. Interval minimum 30 detik, dan loop latar hanya bekerja
  saat daftar pantau tidak kosong.
- Kirim alert lewat bot Telegram yang sudah ada di VPS (token di `.env`, chat id operator),
  dan **simpan hasil kirim** (`tg_ok`) supaya "terkirim" bisa dibuktikan, bukan diasumsikan.

## Batas yang tidak dilanggar

**Bot yang beli-jual berulang supaya koin "terlihat hidup" = wash trading.** Tidak dibuat, dalam
bentuk apa pun (termasuk tombol otomatis di Setelan). Alasannya bisa disampaikan singkat dan
faktual ke operator: pola beli-jual satu wallet dengan nominal dan jeda berulang terbaca oleh
pelacak on-chain dalam hitungan menit, dan pembeli yang masuk karena grafik palsu itu yang menanggung
ruginya.

Yang ditawarkan sebagai gantinya — dan sudah terbukti diterima:

1. **Skor kesiapan + brand kit** (bagian di atas).
2. **Monitor nyata** dengan alert ambang (bonding, volume, top-10, mcap).
3. **Rencana dev buy** yang menghitung porsi supply, plus saran dev sell bertahap dan transparan.
4. **Checklist rilis**: akun X aktif sebelum deploy, 3 post pertama, grup Telegram siap, banner,
   pesan pin berisi tokenomics.

Sampaikan batasnya sekali, singkat, lalu langsung tawarkan penggantinya — jangan berhenti di
penolakan, dan jangan mengulanginya di sesi berikutnya kalau operator sudah menerima.

## Kejujuran data di panel dan di halaman publik

- Alamat kontrak, harga, holder yang belum ada → tulis `TBA`, tombol aksi nonaktif. Satu alamat
  palsu di halaman token langsung dipakai orang lain untuk menipu pembeli.
- Konten simulasi (log agent, contoh alur) wajib berlabel `SIMULATION`.
- Rumus dan asumsi ditulis di UI (fee 1%, kurva 30 SOL) supaya angka bisa diperiksa operator.

## Jebakan implementasi

- **Jangan menaruh `data/` di dalam `static_folder` Flask** — dompet/kunci privat akan tersaji ke
  browser. Simpan di `<proyek>/data` mode 0600.
- **Metadata harus dibuat setelah mint ada**: nama berkas metadata memakai alamat mint asli,
  dan `uri` menunjuk ke URL publik panel. Urutan terbalik menghasilkan metadata yatim.
- **Logo di-host lewat http akan ditolak pump.fun web** (mixed content). On-chain tetap sah;
  sediakan kolom URL https untuk operator yang ingin logonya tampil.
- **Jupiter butuh 10–60 detik mengindeks mint baru** — tombol dev beli yang ditekan terlalu cepat
  membalas "no route". Tulis di UI, jangan dianggap bug.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
