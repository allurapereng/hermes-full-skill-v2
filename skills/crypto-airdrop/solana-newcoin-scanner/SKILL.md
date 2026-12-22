---
name: solana-newcoin-scanner
description: "Pindai koin baru Solana dan Robinhood mode EYE."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [crypto, solana, robinhood, scanner, panel, telegram]
triggers: ["scan koin baru solana", "scanner mode EYE", "kolom koin baru", "bot sniperrhsol"]
dependencies: [python3, pm2, solana-rpc, helius, telegram-bot]
metadata:
  hermes:
    category: crypto-airdrop
    requires_toolsets: [terminal]
---

# Solana / Robinhood new-coin scanner (mode EYE)

## When to use

- Menjalankan atau mengubah scanner koin baru Solana/Robinhood (proyek `/root/solscan`, `@sniperrhsol_bot`).
- Operator menanyakan kolom KOIN BARU / KOIN NAIK, ambang label, atau kenapa notif banjir.
- Sumber luar (GoPlus, honeypot.is, Dexscreener) tidak melayani rantai 4663 dan skor perlu dijelaskan per dimensi.

Proyek nyata: `/root/solscan` (PM2 `solscan`, venv sendiri, bot panel `@sniperrhsol_bot`).
Alur: 5 telinga -> gerbang 1 -> pengayaan paralel -> skor 1-100 + label -> notif eye.

Aturan mesin tembak (filter beli, trailing, kuota API): `references/bot-rule-engine.md`.
Saklar pusat /setingan + filter hemat token analisa/dexpaid: `references/kendali-saklar.md`.

Bukan untuk: membeli/mengeksekusi snipe (`memecoin-launch-sniper`), mengukur winrate dompet
(`wallet-winrate-scanner`), atau audit keamanan token satu per satu (`solana-token-safety-check`).

## Penilaian skor & acuan luar (rinci)
Skor = 4 dimensi berbobot (keamanan 30 / distribusi 25 / identitas 20 /
momentum 25) + keyakinan + batas atas untuk pola bahaya; hasilnya wajib
bisa dijelaskan (`rincian` per dimensi). Sumber luar untuk rantai 4663:
hanya shrine.trade + RDAP + fxtwitter yang benar-benar mengisi (GoPlus,
honeypot.is, Dexscreener, GeckoTerminal tidak melayani rantai ini).
Detail lengkap + jebakan pengukuran (bug `1 is True`, artefak top10 100%,
field yang tidak diteruskan `hood.audit`, pembuat berupa kontrak peluncur):
lihat `references/skor-dan-sumber-luar.md`.

## Angka lapisan di panel HARUS None kalau koin belum punya harga

Blok KETAHANAN di panel dihitung dari `punya_harga` (kini != None), tapi daftar ringkas
(dipakai untuk klik baris) memuat SEMUA koin. Kalau koin tanpa harga tetap diberi label
lapisan, jumlah koin di daftar klik BEDA dengan persentase di barisnya (contoh nyata:
~$0 tampil 515 tapi daftar klik 972). Aturan: label `lapis_liq/lapis_bp/lapis_skor/lapis_kat`
None bila `kini is None`; agregasi dan daftar klik jadi satu sumber kebenaran.

## Gerbang umur identitas (>3 bulan = TIDAK lolos)

- Domain ATAU akun X yang terdaftar >90 hari -> `sebab_gugur="domain_tua_3bulan"` /
  `"akun_x_tua_3bulan"`, diperiksa SEBELUM pengayaan berat (pakai `gerbang.cek_domain`/
  `cek_x` yang ber-cache, jadi murah untuk handle/domain yang berulang).
- **Umur tidak terbaca -> koin DILOLOSKAN.** Menuduh dari data kosong pernah membuang koin
  asli. Uji cepat: @elonmusk 6343 hari (TOLAK), @sharepadfun 0,1 hari (LOLOS), domain tak ada
  -> RDAP 404 -> umur None (LOLOS).

## Gerbang & label
- **Gerbang 1**: punya domain ATAU akun X. Pengecualian: DEX PAID lolos otomatis.
- 🔥 PRIORITAS = DEX PAID.
- ✅ KUAT BIASA = audit kuat (>=3 dari 4: mint off, freeze off, top10 <= 60%,
  holder >= 30) + domain & X fresh + skor > 84.
- 🟡 LAYAK BELI = (liq > ambang ATAU liq 0 & mcap 0) + skor > 84 + domain & X fresh.
- ⚪ BIASA = lolos gerbang tapi tak masuk 3 di atas.

## Rem notif (anti-spam)
Label BIASA hanya dikirim kalau skor >= `KIRIM_BIASA_MIN_SKOR` (default 55) dan
laju notif BIASA dibatasi `BATAS_NOTIF_MENIT` (default 12). `KIRIM_SEMUA=1` mematikan rem.

## Batas sumber & laju (terukur 21 Des 2026)

- `getSignaturesForAddress` di RPC publik: **limit maksimum 1000**; `limit:1001` dibalas
  `{"code":-32602,"message":"Invalid limit; max 1000"}`. Riwayat lebih dalam = beberapa panggilan
  ber-page memakai `before`, bukan satu panggilan besar.
- Helius (docs.helius.dev) menyediakan RPC + DAS API + gRPC streaming + webhook; kunci API per akun.
  Satu kunci dipakai beberapa proses paralel = 429; beri jeda antar-batch dan satu antrean per kunci.
- 429/403 dari sumber luar bukan "koin jelek": tandai `sumber_gagal`, jangan isi skor dengan nol
  yang tampak seperti nilai asli.
- Batch `getTransaction` maksimal 100 signature per panggilan di banyak penyedia; pecah sendiri
  supaya kegagalan satu batch tidak membuang seluruh halaman.

## Verifikasi cepat

```bash
cd /root/solscan
export PATH=/root/.hermes/tools/node-26.7.0-linux-x64/bin:$PATH
./.venv/bin/python tools/tes_telinga.py 90     # uji semua telinga
SOLSCAN_KERING=1 ./.venv/bin/python jalan.py   # uji tanpa kirim notif
./.venv/bin/python tools/scan.py <MINT>        # scan 1 CA di terminal
pm2 logs solscan --lines 60
```
Uji panel: kirim `/menu` dan `/status` ke bot dari akun user (lihat skill
`telegram-user-client`), bukan dari Bot API.

## Panel scaner: kolom KOIN BARU & KOIN NAIK
- kolom 1 **KOIN BARU** = SEMUA koin di jendela (tanpa filter), terbaru di atas;
- kolom 2 **KOIN NAIK** = diurutkan persentase naik terbesar;
- `set_calon`/`set_masa` tetap dipakai tombol klik statistik (1 = audit lulus).
- Judul memakai `stats.baru`/`stats.naik_n`, plus `stats.belum_diaudit_n` untuk
  memantau progres audit.

## Detail references
- `references/detail-references.md` — Detail references
- `references/kolom-rekomendasi-100k-prediksi-bukan-janji.md` — Kolom REKOMENDASI $100k (prediksi, bukan janji)

## Rujukan lanjutan

- `references/aturan-umur-di-belijual-tombol-reset.md`
- `references/jalur-cepat-harga-mcap-live-di-belijual.md`
- `references/panel-belijual-belijual-root-belijual-port-8.md`
- `references/angka-kurva-audit-jangan-percaya-angka-tahap.md`
- `references/sebelum-menyalahkan-ui-mesin-gerbang-yang-ma.md`
- `references/penanda-bahaya-lonjakan-instan-saat-rilis-sa.md`
- `references/panel-dexpaid-dexpaid-root-dexpaid-port-8111.md`
- `references/satu-jalur-audit-penilaian-semua-koin-kecepa.md`
- `references/panel-tembak-depan-publik-setelan-terkunci.md`
- `references/arsitektur-yang-terbukti.md`
- `references/warna-audit-permintaan-bos-ku-palet-final.md`
- `references/harga-mcap-awal-rilis-belijual-2.md`
- `references/catatan-operasional.md`
- `references/daftar-layak-beli-gerbang-rugi-bukan-skor-sa.md`

## Verifikasi

- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- Catat masukan, perintah, dan keluaran nyata (3 baris cukup) sebelum menyebut selesai.
- Bandingkan hasil dengan kontrol sejenis; selisih yang tak terjelaskan = belum sah.
