# RPC pribadi yang cepat + gerbang sumber (pembangunan ulang 16 Okt)

## Angka sebelum → sesudah (terukur di VPS ini, bukan perkiraan)

| Ukuran | Sebelum | Sesudah |
|---|---|---|
| 8 permintaan JSON-RPC lewat proksi 8547 | 2.821 ms (satu-per-satu) | **388 ms** (satu batch) |
| 6 permintaan terpisah | ~350 ms/panggilan | **129 ms/panggilan** |
| Koin per 5 menit dari telinga | 17.474 (jupiter 5.598 + gecko 3.819 ikut) | **~350-660** (hanya pump/stonk/robinhood) |
| Beban VPS / RAM | 0,79 / 1,75 GB | **0,12 / 1,64 GB** |
| Basis data scanner | 115,6 MB (dan pernah 580 MB WAL) | **0,1-2,0 MB** |

## 1. Batch JSON-RPC: SATU perjalanan untuk BANYAK permintaan

Gejala: `_proses()` di `web/sol_proxy.py` dulu menjawab batch dengan loop
`[_proses(p) for p in isi]` sehingga 8 permintaan = 8 perjalanan ke hulu.
Perbaikan (WAJIB ada): `_kirim_batch(daftar, segar)` — periksa cache per butir,
kirim sisanya sebagai SATU batch ke endpoint tercepat, lalu sebar hasilnya ke
cache. Kalau hulu menolak batch, baru jatuh ke jalur paralel (8 utas).
Semua pembacaan borongan (penghitung pemegang, sapuan harga) jadi ~7x cepat.

## 2. `JEDA_UPSTREAM`: 0,35 → 0,12 detik

Endpoint menjawab 54 ms, tapi pembacaan terasa 350 ms — sebabnya jarak minimum
antar panggilan ke endpoint yang sama. Jangan setel >0,15 s: itu SENDIRI yang
jadi leher botol, bukan hulu.

## 3. LENGKET ke endpoint tercepat (jangan pindah-pindah)

`_pilih()` dulu selalu mengembalikan urutan tetap, jadi panggilan selalu mencoba
endpoint pertama walau paling lambat. Sekarang: lacak latensi bergerak per
endpoint (`_catat_lat`), urutkan dari tercepat, dan **pakai terus** endpoint
tercepat selama 2 menit (`_TERBAIK`) — berpindah endpoint = jabat tangan TLS +
pemanasan baru. `/status` menampilkan `latensi_ms`, `panggilan_endpoint`, `terbaik`.

## 4. Gerbang sumber: buang telinga yang menyedot koin PASTI gugur

Aturan bos ku: Solana **hanya pump.fun + stonkfun**, Robinhood **hanya pons +
pons v2**. Tanpa gerbang ini, telinga Jupiter/GeckoTerminal/Dexscreener menyetor
~9.500 koin sampah per 5 menit (pair "<apa> / SOL") yang PASTI gugur di gerbang
identitas — kuota RugCheck/audit terbakar, panel kotor.

Konstanta di `app/cfg.py`: `SUMBER_SOLANA_OK = ("pumpfun","pump.fun","pumpportal")`,
`KATEGORI_SOLANA_OK = ("pump.fun","pumpfun","launchlab","stonkfun")`,
`KATEGORI_ROBINHOOD_OK = ("pons","pons v2","pons curve","ponscurve")`.
Telinga yang lolos: `PumpFunTelinga` (websocket) + `PumpPortalTelinga`
(`wss://pumpportal.fun/api/data`, JSON, keyless) + `StonkfunTelinga` +
`RobinhoodTelinga`. Dua sumber pump.fun perlu: websocket RPC publik sering putus
("InvalidStatus"/"TimeoutError") dan tiap putus kita kehilangan koin detik pertama.
Koin kembar dari dua sumber dibuang oleh pendeteksi kembar mesin (hitungan `dup`).

## 5. Identitas dari metadata, bukan menunggu Dexscreener

Koin berumur detik belum dikenal Dexscreener, jadi identitas harus dibaca dari
metadata koin (`uri`): GET URI-nya, ambil `twitter` + `website`.
**Jebakan `_handle()`**: metadata sering menyimpan tautan TULISAN
(`https://x.com/akun/status/123456`); asal ambil potongan terakhir menyimpan
NOMOR tulisannya, bukan nama akun → potong dulu di `/status/`.
Koin tanpa X DAN tanpa website → gugur, **tidak disimpan** (aturan bos ku).

## 6. Lingkup reset data (permintaan "reset dari awal")

`pm2 stop solscan anazmedia` → tunggu ~8 s → `PRAGMA busy_timeout=60000` +
DELETE tiap tabel (`hidup`,`jejak`,`koin`,`robin_meta`,`wallet_jahat`) dengan
coba-ulang 4x → `wallet_checkpoint(TRUNCATE)` → `VACUUM` → start ulang.
Tanpa stop, DELETE kena `database table is locked` (panel menulis `hidup` terus).

## 7. Jebakan kecil yang memakan waktu

- Nama fungsi kendali: `kendali.setel(jaringan, nilai)` / `balik(jaringan)` —
  TIDAK ada `set_robinhood`.
- `/api/data` panel mengembalikan `stats` (`total`, `lolos`, `gugur`, `baru`,
  `naik_n`, `audit_lulus_n`, `hidup`, `rasio`) — daftar koin **tidak** ada di
  kunci `koin`/`naik`; jangan simpulkan "panel kosong" dari kunci itu.
- Saklar notifikasi Telegram: `POST /api/tele {"on": true|false}` di panel 8080.
- Skrip uji yang memakai pipa (`| tail`) menyembunyikan kode keluar perintah
  penting — jalankan tanpa pipa kalau hasilnya dipakai untuk menyimpulkan.
