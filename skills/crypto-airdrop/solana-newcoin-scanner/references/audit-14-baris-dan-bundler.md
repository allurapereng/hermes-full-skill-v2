# Audit 14 baris + deteksi bundler, kunci likuiditas, pajak

## Empat baris yang diatur ambang angka

```
11. Dev Hold          (DEV)   dev_pct <= 3%  -> ✅   · >3% / tak terbaca -> ❌
12. Kunci Likuiditas  (LOCK)  LP terkunci/dibakar/ di kurva -> ✅ · <90% / tak terbaca -> ❌
13. Bundler           (BND)   bundler_n == 0 -> ✅  · >0 -> ❌
14. Pajak/Fee         (TAX)   fee_pct <= 3%  -> ✅  · >3% / tak terbaca -> ❌
```

`CEK_MAX = 14`, `AUDIT_URUT` + `KODE_CEK` di `web/panel.py` ikut ditambah,
`setingan.html` skala 0–14. Urutan baris audit **tidak boleh bergeser** — panel,
notifikasi, dan tangkapan layar memakai indeks yang sama. `CEK_MAX` WAJIB dinaikkan
saat menambah baris: `out[:CEK_MAX]` memotong TANPA galat.

Ambangnya konstanta di `app/tampilan.py`: `DEV_BAG_MAKS_PCT = 3.0`,
`LOCK_MIN_PCT = 90.0`, `FEE_MAKS_PCT = 3.0`. Bukti uji batas (jangan percaya
"kira-kira"): dev 3,00% ✅ / 3,01% ❌ · pajak 3,00% ✅ / 3,01% ❌.

## ATURAN: tidak terbaca = SILANG, bukan tanda tanya

Permintaan bos ku: *"jika memang tidak terbaca silang jangan tanda tanya"*,
*"audit ini tanda tanya jangan dianggap lolos"*, dan *"saya ingin terbaca dengan
nyata bukan mengada2"*.

- Keempat baris baru **tidak pernah** mengembalikan `None`. Tidak terbaca →
  `False` + teks penjelas (`"... · silang"`). Koin EVM untuk Bundler/LOCK →
  `"khusus Solana · tak diperiksa · silang"`.
- `blok_audit()` hanya menghitung `lulus is True`; yang salah sejak awal cuma
  TAMPILANNYA.
- "Nyata" artinya angkanya diukur dari RPC berlangganan sendiri, bukan dari
  ringkasan pihak ketiga. Saksi mata pernah menemukan **`lp_lock_pct = 100`
  padahal `lp_ratio = 0`** — nilai "mengada-ada" dari laporan pihak ketiga. Itulah
  alasan LOCK dan DEV sekarang diukur di rantai.

## Dev Hold: saldo di rantai, ambang 3%

- Sumber `topHolders` RugCheck hanya 10 teratas → dev kecil terbaca "tidak beli".
  Sekarang `sol_audit._saldo_dev(mint, pemilik)` memakai **`getTokenAccountsByOwner`
  lewat hulu berlangganan** (metode berindeks ini DITOLAK hulu publik; lewat
  QuickNode berhasil) → `dev_onchain=True` = angka memang dari rantai.
- `dev_pct` > 3% supply = ❌ silang; ≤3% = ✅; dev tidak beli = ✅
  (`"dev tidak beli · tanpa bag"`).
- Dev yang MENJUAL seluruh bag-nya kembali terbaca 0% → ✅ (aman), dan bila
  penanda riwayat tersedia teksnya `"JUAL SEMUA (bekas ...)"` → ❌.

## Pajak: epoch-aware + "tanpa perluasan" ≠ "tak terbaca"

Dua kesalahan nyata, keduanya sudah dibetulkan:

1. **Jadwal epoch.** `olderTransferFee`/`newerTransferFee` masing-masing punya
   `epoch`. Yang BERLAKU adalah jadwal yang epoch-nya sudah lewat — bukan yang
   terbesar. Ambil terbesar = koin sehat tersilang, dan koin yang pajaknya baru
   turun tetap dilaporkan tinggi. Field: `fee_aktif_bps` (+ `fee_jadwal_bps`).
2. **Perluasan tidak ada ≠ tak terbaca.** `TransferFeeConfig` hanya bisa dipasang
   SAAT mint dibuat. Syarat lama `not t22` menandai SEMUA koin pump.fun baru
   (Token-2022 tanpa perluasan pajak) sebagai "pajak tak terbaca · silang".
   Yang benar: mint benar-benar terbaca (`out["exts_ok"]`) + tidak ada
   `TransferFeeConfig` = **pajak 0% (bersih)** ✅.

SPL klasik tanpa perluasan juga 0%. Untuk koin EVM Robinhood: `tax_bps / 100`.

## Kunci likuiditas: ukur SENDIRI di rantai (`app/lp_lock.py`)

Jangan percaya `markets[].lp.lpLockedPct`. Jalur yang terbukti:

1. `getTokenLargestAccounts` → `getMultipleAccounts` untuk pemilik akun terbesar.
2. Tentukan jenis pemilik: dompet / akun kurva pump.fun / akun pool AMM
   (`owner == program PumpSwap`) → `lp_jenis` = `dompet` / `kurva` / `pool`.
3. Pada akun pool: **pindai jendela 32 byte** untuk menemukan mint LP, lalu
   VALIDASI kandidat benar-benar mint (buang mint koin sendiri + WSOL/USDC).
   Layout pool PumpSwap terukur: panjang data **301 B**, **mint koin offset 43**,
   **mint LP offset 107** (offset berbeda per versi program — jangan dihafal,
   pindai).
4. `getTokenSupply(LP)` → **supply 0 = LP dibakar habis = terkunci**.
   Terbukti pada koin Charizard: LP mint `CpQXo2…vpHz`, supply 0.

Putusan (aturan bos ku 19 Okt — **koin kurva = SILANG**):

| keadaan | hasil |
|---|---|
| `kurva` (belum ada kolam) | ❌ `"masih di kurva pump.fun · kunci LP belum terbaca · silang"` |
| `pool` + LP supply 0 (dibakar) | ✅ `"LP dibakar habis (supply 0) · kolam PumpSwap"` |
| `pool` + terkunci ≥ 90% | ✅ |
| `pool` + < 90% | ❌ |
| `tak_terbaca` / `tanpa_likuiditas` | ❌ |

Alasan aturan ini: kurva memang memegang likuiditasnya, tetapi itu **BUKAN
hasil pembacaan kunci LP** — permintaan bos ku: *"bagian audit lock lp maka
silang, centang jika sudah kebaca beneran"*. Karena itu syaratnya `jenis ==
"pool"` **dan** `pct` angka; sisa angka lama (mis. `lp_lock_pct 100` dari
laporan pihak ketiga pada baris `tak_terbaca`) TIDAK boleh lolos hanya karena
angkanya ada.

**Efek samping yang wajib diberitahukan:** koin yang masih di kurva kehilangan
1 poin audit (terukur: audit 7/14 → 6/14), dan saklar `wajib_lock` di bot tembak
menolak hampir semua koin rilis baru. Sampaikan, jangan sembunyikan.

### Putusan baris audit harus DIKIRIM ke bot, bukan cuma jumlah "x/14"

Jumlah audit saja tidak cukup untuk syarat "centang lolos wajib": koin bisa
lolos karena baris lain menambal. Kirim peta kode: `tampilan.ck_map(d)` →
`{"DEV":True/False/None, "LOCK":..., "BND":..., "TAX":...}` dari fungsi baris
out yang SAMA dengan notifikasi/panel (satu sumber kebenaran).

**JEBAKAN MAHAL: daftar putih `aturan.urai_sinyal()` membuang field baru.**
Field yang dikirim scanner tapi tidak terdaftar di sana dibuang DIAM-DIAM —
gejalanya bot menolak setiap koin dengan alasan yang sama ("Pajak/Fee belum ✅")
walaupun barisnya centang di panel. Setiap field baru dari scanner WAJIB
ditambahkan di `urai_sinyal`; nilai `ck` dinormalkan hanya True/False/None
(``"true"``/`1` tidak boleh lolos diam-diam sebagai centang).

## Deteksi bundler: HANYA penandatangan

`app/bundler.py`. Aturan bos ku: dompet beli serentak di slot yang sama dengan
jumlah sama persis = bundler; dompet yang beli di slot yang sama dengan pemilik
koin = silang.

**Jebakan paling mahal di fitur ini**: akun SISTEM juga bisa memiliki akun token
(Token-2022 `transferFeeConfigAuthority`, `withdrawWithheldAuthority`, akun kurva,
akun pasar). Di transaksi pembuatan mereka menerima token, jadi tanpa penyaring
mereka terbaca sebagai "pembeli" dan **setiap koin** ditandai bundler.

Terbukti: dua dompet yang ditandai pada koin BITE ternyata otoritas pajak token —
nol transaksi, saldo 0 SOL. Cara memeriksanya: `getSignaturesForAddress(w,
limit=1)` + `getBalance(w)`.

**Perbaikan permanen (cepat, tanpa panggilan tambahan)**: dari `getTransaction`
jsonParsed, ambil `message.accountKeys[].signer == true` dan hanya hitung pemilik
akun token yang ada di himpunan penandatangan itu. PDA tidak pernah
menandatangani, jadi semua akun sistem hilang dengan sendirinya.

Juga: `_sigs()` wajib mengembalikan **string** `signature`, bukan objek tanda
tangan.

### Bundler "tak terbaca" massal — TIGA sebab nyata (jangan ulangi)

Gejala: 11 dari 12 koin `ok=False` padahal kode tidak diubah.

1. **Kode batas laju hulu tidak dikenali sebagai kegagalan.** `-32007`
   (`"50/second request limit reached"`) tidak ada di daftar kode gagal
   (`-32603`, `-32005`, `429`), jadi galat itu dikembalikan APA ADANYA sebagai
   jawaban → pemanggil melihat "tak terbaca" padahal hulunya cuma penuh. Perbaikan:
   kenali juga `-32007` + pesan (`rate limit`, `too many`, `request limit`,
   `limit reached`, `throttl`), dan lakukan hal yang sama untuk batch (kalau
   SEMUA item bergalat batas laju → jeda + pindah hulu).
2. **Jawaban KOSONG ikut di-cache.** Cache hanya menyimpan hasil non-KOSONG.
   Daftar tanda tangan/pemegang kosong hampir selalu berarti hulu yang menjawab
   TERTINGGAL (koin baru belum terlihat), bukan koin tanpa transaksi. Dulu
   kekosongan itu disimpan lalu dipakai ulang selama TTL.
3. **Versi transaksi.** Koin baru memakai transaksi **versi 1**;
   `maxSupportedTransactionVersion: 0` ditolak hulu (`"Transaction version (1)
   is not supported"`) dan transaksinya hilang tanpa galat yang kelihatan →
   pakai **1**, dan ulangi sekali item yang gagal.

**Ukuran batch: 12, bukan 30.** Terukur: batch 30 transaksi memakan **4,5–5,5
DETIK** per koin karena kuota hulu habis lalu tumpah ke hulu publik yang lambat.
Dengan `MAKS_TX = 12` (dan `MAKS_HALAMAN = 2`) → **0,4 detik/koin**, 12/12 terbaca.
Bundle & sniping selalu di transaksi paling awal; 12 sudah menangkap semuanya.

Bukti bundler yang sah (koin `jew looping`): satu transaksi slot 458611544 dengan
**3 penandatangan yang masing-masing menerima token** → `"5 dompet dalam 1
tertransaksi"`; itu bundling betulan, bukan tebakan.

## Telinga WebSocket juga wajib hulu berlangganan

`app/telinga.py` dulu hanya memakai WS publik (`ConnectionClosedError`,
`TimeoutError`, `InvalidStatus` berulang → feed putus-putus). Sekarang
`QN_WS_URL` (`wss://<host>.solana-mainnet.quiknode.pro/<token>/`) didahulukan
(dibaca dari `.env`, dengan cadangan membaca berkas bila env tidak diset).
JOS (`/root/jos`) punya berkas `.env` SENDIRI — tanpa itu `_ws_berlangganan()`
mengembalikan "" dan JOS diam-diam tetap memakai WS publik.

## Fitur audit baru wajib ikut disegarkan & disimpan

Setiap angka baru yang muncul di baris audit WAJIB ikut disegarkan sapu audit
(`web/panel.py`, daftar `ubah`) dan disimpan ke kolom `koin` (`app/store.py`).
Tanpa itu nilainya beku di angka saat koin masuk (LP bisa dibuka kuncinya, pajak
bisa dinyalakan, dompet bundler muncul belakangan). Kolom yang ditambahkan:
`lp_jenis`, `lp_info` (+ `lp_lock_pct`, `fee_pct`, `bundler_n` yang sudah ada).
