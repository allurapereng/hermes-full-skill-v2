# Bot tembak: kenapa koin EVM (Robinhood) tidak pernah ditembak

Gejala: `sinyal 142 · dibeli 0 · ditolak 142`, panel menampilkan
"harga masuk tak terbaca" 77x, "audit 7/14 di bawah batas 8/14" 56x.

## 1. Tidak ada sumber harga untuk rantai 4663 (penyebab utama)

`_kurva_masuk()` hanya tahu dua sumber: kurva pump.fun (Solana) dan
Dexscreener (`/tokens/v1/solana/...`). Robinhood chain **tidak punya kurva**
dan **tidak ada di Dexscreener**, jadi SEMUA koin EVM gugur di harga.

Perbaikan (dua sisi):
- **Scanner** (`/root/solscan/app/mesin.py::_tembak`) mengirim `harga` di
  payload `/masuk`; untuk koin non-Solana diambil dari `live.pasar_cepat()`
  (cadangan pool on-chain, ~0,3 detik).
- **Bot** (`/root/tembak/app/mesin.py::_kurva_masuk`) memakai `sig["harga"]`
  lebih dulu kalau `jaringan != solana`.
- **Pemantauan** (`_tick`): EVM dibaca lewat `harga.harga_evm_banyak()` →
  endpoint publik `http://127.0.0.1:8080/api/harga?mints=a,b,c` (30 koin/0,3 s).

## 2. Jebakan: posisi EVM menyimpan alamat POOL di kolom `curve`

Scanner mengisi `curve` untuk EVM dengan alamat pool. Dulu `_tick`
memasukkannya ke daftar kurva Solana → RPC Solana dipanggil dengan alamat EVM
→ `RuntimeError`, harga tidak pernah terbaca, `pct` selalu `0.0`, posisi
ditutup "0%" di menit 80. Syarat penyaring sekarang:

```python
kurva = [(p["mint"], p["curve"]) for p in uji
         if p.get("curve") and not p.get("punya_pool")
         and not str(p["mint"]).startswith("0x")]
```

## 3. Pagar umur harus cocok dengan kenyataan scanner

Diukur dari DB (2 jam): koin **Robinhood** pertama terlihat pada umur
**median 4 s** (p10 3 s), koin **Solana** median **29 s** (p10 19 s). Batas
`maks_detik_beli=3` untuk Solana karena itu MUSTAHIL dipenuhi — semua koin
Solana ditolak "bukan koin fresh". Setelan yang dipakai sekarang: Solana 60 s,
EVM 60 s (`maks_detik_beli_evm`).

## 4. Ambang audit bot vs gerbang scanner

Gerbang scanner `/setingan` → `audit_min_lolos = 7`, sementara bot punya
`audit_min = 8` → koin yang "lolos" di scanner gugur di bot (56 kejadian).
Samakan keduanya; kalau sengaja beda, tulis di panel supaya tidak terlihat
seperti bot rusak.

## 5. Endpoint `/api/harga` — dua jebakan waktu menulisnya

- `web/panel.py` memakai `ThreadingHTTPServer`, TAPI `asyncio` **tidak**
  diimpor di tingkat modul → `NameError` yang ditelan `except` sehingga
  jawabannya `{"harga": {}}`. Tambahkan `import asyncio` (dan kembalikan
  `galat` di JSON saat hasil kosong supaya bug seperti ini kelihatan).
- Panggil lewat `ThreadPoolExecutor` + `asyncio.run(...).result(timeout=10)`
  agar aman kalau kelak panel dipindah ke server async.

## 6. Bukti uji (19 Okt, mode UJI)

- Sebelum: 142 sinyal, 0 dibeli.
- Sesudah: RoDev (audit 7/14) TEMBAK $10 di umur 30 s dengan harga terbaca;
  ASCEND ditutup **+26,0%** (angka bergerak nyata, bukan 0%), AETHER -1,7%,
  Saega -22,8% (batas rugi). `galat` kosong, `tolak_alasan` kosong.
- Mode masih `mode_asli=0` (uang asli belum dinyalakan) dan saldo dompet 0 SOL.
