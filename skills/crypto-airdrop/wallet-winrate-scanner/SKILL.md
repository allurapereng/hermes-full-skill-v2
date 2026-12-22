---
name: wallet-winrate-scanner
description: "Panel pemindai dompet dan winrate Solana/Robinhood."
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [crypto, solana, robinhood, wallet, winrate, panel]
triggers: ["pemindai winrate dompet", "panel wallet bintang", "dompet pembeli koin", "hitung winrate wallet"]
dependencies: [python3, pm2, solana-rpc, evm-rpc, coingecko]
metadata:
  hermes:
    category: crypto-airdrop
    requires_toolsets: [terminal]
---

# Panel WALLET — pemindai dompet + winrate (bukan tebakan)

## When to use

- Membangun/memperbaiki panel WALLET (pemindai dompet + winrate, Solana + Robinhood).
- Operator menanyakan daftar ⭐, ambang winrate, atau syarat jumlah koin.
- Hasil winrate mencurigakan (100% palsu) dan perlu dicek ulang terhadap sampel & biaya.

Proyek nyata: `/root/wallet` (PM2 `wallet`, port 8102, halaman `http://<ip>:8080/wallet`
lewat proksi di `web/panel.py` solscan). Jendela default 10 menit, pilihan 10/30/60.
Tombol **⭐ PINDAI BINTANG** = pindai ulang lalu tampilkan 100 teratas winrate ≥ 80%
(hanya rantai solana/robinhood).

Bukan untuk: memindai koin baru (`solana-newcoin-scanner`), membeli/menyaring token launch
(`memecoin-launch-sniper`), atau memeriksa keamanan token (`solana-token-safety-check`).

## Robinhood (EVM) — event kurva sudah memuat KEDUA angka
Node ini **tidak punya jejak** (`debug_traceTransaction` & `trace_transaction`
menjawab `null`), jadi PnL TIDAK bisa dihitung dari trace. Yang bekerja: kurva pons
mengeluarkan event dagang dengan ETH + token sekaligus.
```
BUY  0xec36bf571f136799e8dc0b0b8bea4b04d8bd3d43de838aab0d5fc21d4cbfc455
SELL 0x8113d738abdcb6b38357e9d53a54a7157861a09031b453651f0fe7fe151f59df
data BUY  = [eth_masuk, token_keluar, fee, 0]      (wei, 18 desimal)
data SELL = [token_masuk, eth_keluar, fee, 0]
dompet    = topics TERAKHIR (pada beli ber-router: topics[1]=router, topics[2]=pembeli)
```
Alur: alamat kurva dari `eth_call curve()` (selector `0x7165485d`) pada kontrak
token → `eth_getLogs(address=kurva, topics=[[BUY,SELL]])` → 1-2 panggilan per token.

## Solana — jsonParsed, hanya PEMBAYAR transaksi
`getSignaturesForAddress(mint, limit=150)` (RPC pribadi 8547) → batch `getTransaction`
(`jsonParsed`, `maxSupportedTransactionVersion:0`) → perubahan saldo token mint itu +
perubahan lamport PEMBAYAR (dikurangi `meta.fee`).
- **Hanya `accountKeys[0]` yang dihitung.** Semua pemegang dihitung = dompet penerima
transfer ikut tercatat dengan biaya 0 → winrate palsu 100%.
- Sisi harus BERLAWANAN: beli = token (+), SOL (−); jual = token (−), SOL (+).
- `null` dari proxy = lewati, jangan dianggap nol.
- `getSignaturesForAddress`: **limit maksimum 1000** (RPC publik membalas `Invalid limit; max 1000`
  untuk 1001). Riwayat lebih panjang = page dengan `before`, bukan satu panggilan raksasa.

## Syarat tambahan daftar bintang (aturan terbaru bos ku)
Masuk daftar ⭐ WAJIB **winrate ≥ `ambang` (default 50%) DAN sudah membeli ≥ 10 koin
BERBEDA** (`ledger.ambil_bintang(..., min_koin=10)`; `koin` = jumlah mint unik yang
pernah dibeli, BUKAN jumlah trade). Keduanya bisa diubah dari panel (kolom winrate ≥
dan min koin), nilai ikut dikirim ke `POST /wallet/api/pindai`.

Angka nyata (terukur):
- 60 menit: 1.745 trade · 282 dompet · 104 dompet ≥50% · **1 lolos** (64,7% · 10 koin · 17 trade).
- 180 menit: 3.303 trade · 422 dompet · 148 dompet ≥50% · **1 lolos** (50,0% · 15 koin · 22 trade).
- Tanpa syarat koin, 104-148 dompet lolos — jadi syarat 10 koin inilah yang menyaring hampir semua.
Pola yang konsisten: dompet pembeli banyak koin (13-23 koin) winrate-nya 14-27%; dompet
winrate tinggi hanya menyentuh 1-3 koin. Jangan melonggarkan filter diam-diam — tampilkan
kotak "dibuang (koin kurang)" supaya operator tahu angkanya.

## Jendela panjang WAJIB dipotong (eth_getLogs)
Satu kueri `eth_getLogs` untuk >~100 ribu blok ditolak node dan kegagalannya
SENYAP: terukur jendela 180 menit menghasilkan trade LEBIH SEDIKIT (419) daripada
60 menit (2.234). Potong per 20.000 blok dalam satu putaran (`while` bawah..atas).

## Hitung winrate (biaya rata-rata)
Satu JUAL = satu trade tertutup; menang bila hasil jual > biaya rata-rata bagian yang
dijual. **Jual tanpa dasar biaya DILEWATI** (token masuk sebelum jendela). Sisa token =
posisi terbuka. Debu ≤ 0,5% dianggap habis. PnL satuan asli (SOL/ETH) → USD dari
CoinGecko (gagal = tanpa USD, jangan 0).

## Jebakan yang sudah memakan waktu
0. **Sintaks JS halaman panel WAJIB dicek dengan `node --check` pada file yang DI-SERVE
   (curl + ekstrak `<script>`), bukan hanya API via curl.** Kasus nyata /cari: satu
   baris `esc()` berisi kutip rusak (`\"'\"`) membuat SELURUH blok `<script>` mati
   saat parse — tombol PINDAI tidak pernah berfungsi di browser padahal semua tes
   curl/API hijau. Gejala: "klik tidak melakukan apa-apa, tidak ada loading".
1. **Satuan wei** — `d_eth` dibagi 1e18 sebelum masuk ledger, kalau tidak PnL 1e18 ETH
dan semua dompet "menang".
2. **Block time Robinhood ≈ 0,105 s** (300 blok = 31 s), bukan 0,5 s; tetap UKUR dari
dua blok dan saring `ts >= t0` (tanpa ini trade 14 menit masuk jendela 10 menit).
3. **`fetch('api/data')` dari `/wallet` menuju `/api/data`** (path relatif membuang
segmen terakhir karena URL tanpa garis miring) → panel membaca API panel koin dan
menampilkan 0. Selalu `/wallet/api/...`.
4. **Dompet ada di topic TERAKHIR**, bukan topics[1].
5. **Jendela 10 menit itu sempit**: terukur 10 menit ≈ 500 trade / ~25 dompet / 4-12
bintang; 60 menit ≈ 1.900 trade / 130 dompet / 34 bintang. Jangan menjanjikan 100
dompet pada 10 menit — sediakan pilihan jendela dan sebut angka sebenarnya.
6. **Simpan `data/hasil.json`** dan muat saat start, kalau tidak panel kosong tiap restart.
7. **"terakhir" dari nomor blok = 1,6 miliar detik** — ubah ke waktu
ts_kepala − (kepala − blok) × detik_per_blok.

## Ukuran sampel: klaim winrate butuh n (Wilson)

Winrate dari 5–10 trade bukan bukti. Aturan panel: **jangan menampilkan peringkat winrate untuk dompet
dengan < 30 trade tertutup**; kalau ditampilkan, tulis `n` dan interval 95% (Wilson) di sebelah angkanya.
Alasan angka (dihitung dari rumus Wilson, `references` di Wikipedia "Wilson score interval"):

| Trade | Menang | Winrate | Interval 95% | Lebar |
|---|---|---|---|---|
| 10 | 8 | 80,0% | 49,0–94,3% | 45 pp |
| 17 | 11 | 64,7% | 41,3–82,7% | 41 pp |
| 30 | 15 | 50,0% | 33,2–66,8% | 34 pp |
| 30 | 30 | 100% | 88,6–100% | 11 pp |

`n=17, 64,7%` (contoh nyata di atas) masih cocok dengan winrate asli 41–83% — belum layak disebut
"dompet jago". Syarat `min_koin=10` menyaring lebih keras daripada winrate; jangan lepas salah satu
tanpa menulis alasannya. Ambang 30 ini soal pelaporan, bukan mengubah filter bintang yang sudah jalan.

## Cek cepat
```bash
curl -s http://127.0.0.1:8080/wallet/api/data | python3 -m json.tool | head -20
curl -s -X POST http://127.0.0.1:8080/wallet/api/pindai -H 'content-type: application/json' -d '{"menit":10}'
pm2 logs wallet --lines 40
```
Uji halaman lewat browser sungguhan: klik ⭐, tunggu "selesai", hitung `#tBintang tr`,
periksa kolom "terakhir" < jendela × 60 detik.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/panel-cari-cari-port-8104-pembeli-penjual-sa.md` — Panel CARI (`/cari`, port 8104) — pembeli/penjual satu koin
- `references/cari-v2-4-nov-2026-pindai-penuh-hanya-untung.md` — CARI v2 (4 Nov 2026) — pindai PENUH + HANYA UNTUNG
- `references/jendela-pindai-ambang-manual-dan-syarat-koin.md` — Jendela pindai, ambang manual, dan syarat koin SEUMUR HIDUP (aturan terbaru)
