# Hulu berlangganan QuickNode

## HEMAT KREDIT: urutan hulu & jeda per-metode (aturan bos ku, 19 Okt)

Urutan di `web/sol_proxy.py` (Solana) DAN `web/rpc_proxy.py` (Robinhood):
**CACHE -> hulu PRIORITAS (lokal/gratis) -> QuickNode PALING AKHIR.** Yang tetap
berbayar lebih dulu hanya `BAYAR_DULU` (getLatestBlockhash/sendTransaction/
simulateTransaction/getRecentPrioritizationFees; EVM: eth_sendRawTransaction/
eth_getTransactionCount/eth_gasPrice/eth_estimateGas).

- `PANTUL_KOSONG`: jawaban KOSONG dari hulu prioritas memicu naik hulu berikutnya
  (berakhir di QuickNode). Tanpa ini bundler buta & muncul "belum ada pemegang token".
- **Jeda batas laju WAJIB per (hulu, metode), bukan per hulu.** Satu 429 yang
  menjeda seluruh hulu 90 detik mematikan hulu gratis bergantian -> 89% lalu lintas
  jatuh ke berbayar. Pakai `JEDA_LIMIT=12s` + `JEDA_LIMIT_METODE=20s` untuk 429;
  `JEDA_SALAH=90s` hanya 403/401/5xx/gagal jaringan.
- HTTP 400 di jalur batch: badan JSON-RPC ber-`error` -> `_salah()` + `continue`
  (hulu tak mendukung: drpc "chain is not available on free plan", publicnode
  "Request blocked"); selain itu -> `break` (pecah satu-per-satu).
- Batch `getTransaction` dipotong 12; batch lain (`getMultipleAccounts` 100 akun
  kurva) JANGAN dipotong.
- Hasil terukur: Robinhood QuickNode 7/189 (3,7%). Solana 173 -> 74,5 panggilan/menit.
  Sisa terbesar: `getMultipleAccounts` dari pemantau harga bot tembak saat ada posisi.

## Pagar DOBEL & UMUR audit (msg 1250/1265)

- Audit berat HANYA untuk koin `t_rilis <= cfg.UMUR_AUDIT_MAKS` (60 detik) dan
  `t_audit IS NULL`. Koin lebih tua tetap tampil di panel TANPA audit.
- `audit_sapu` memakai `t_lihat < now-15s` (`JEDA_DOBEL_AUDIT`) DAN memeriksa ulang
  `t_audit` dari DB sedetik sebelum panggilan RPC. Tanpa keduanya, sapu panel
  BALAPAN dengan audit `mesin` -> satu koin diaudit 2x (kredit dobel).
- Antrean `_ULANG` menyimpan dict `{mint, creator, t_rilis}` dan mengulang hanya
  selama koin masih <= 60 detik.
- Bundler: ambil hanya transaksi di SLOT PALING AWAL (field `slot` dari
  `getSignaturesForAddress`) + 1 slot sesudahnya, maks 12. Uji 10/10 terbaca.

## Batas umur beli PER RANTAI (bot tembak)

Deteksi koin EVM jauh lebih lambat dari Solana, jadi satu batas umur yang sama
membuat SEMUA koin Robinhood gugur sebagai "bukan koin fresh". Setelan terpisah:
`maks_detik_beli` (Solana) dan `maks_detik_beli_evm` (bawaan 60). `aturan.putuskan()`
memilih dari `jaringan`/`evm`. Bukti: CA 0xBb9f… (Tilla, audit 9/14) TOLAK di umur >3s
sebelum perbaikan, TEMBAK $15 di umur 2-45 detik sesudahnya.

## Jual-beli BOT TEMBAK memakai RPC berbayar (permintaan bos ku 19 Okt)

Setelan bot: `rpc_kirim` (URL pengirim, ada di panel `/tembak` → SETINGAN) +
`rpc_tambahan` (cadangan untuk `kirim_ganda`, satu transaksi ditembak ke beberapa
endpoint sekaligus — rantai menyaring duplikat berdasarkan tanda tangan).
`app/dompet.py` punya `rpc()` sendiri yang DAHULU memakai `setelan.rpc_kirim`,
baru `TEMBAK_RPC`, baru proksi lokal — supaya pembacaan saldo ikut jalur
berbayar, bukan cuma pengirimannya.

Cara mengukur jalur KIRIM dengan aman (tanpa mengirim uang): ambil transaksi
LAMA yang sudah final via `getTransaction` `encoding: base64` (taruh di
`maxSupportedTransactionVersion: 0`; kalau hasilnya `null`, coba lewat hulu lain
— proksi kadang tak mengembalikan base64), lalu `sendTransaction` byte yang sama
ke tiap kandidat. Tanda tangan yang sudah terpakai tidak mungkin dieksekusi dua
kali, jadi pengukurannya gratis dan nyata.

Angka terukur dari VPS ini (median 4–5 panggilan):

| hulu | kirim tx | blockhash | baca akun |
|---|---|---|---|
| drpc.org | 27 ms | 27 ms | 26 ms |
| **QuickNode (berbayar)** | **42 ms** | **32 ms** | **31 ms** |
| proksi lokal 8547 | 44 ms | 120 ms | 44 ms |
| mainnet-beta | 77 ms | 48 ms | 87 ms |
| publicnode | 106 ms | 88 ms | 90 ms |
| solanatracker | 218 ms | 199 ms | 189 ms |

Pilihan yang dipasang: `rpc_kirim` = endpoint berbayar, `rpc_tambahan` =
`https://solana.drpc.org,https://api.mainnet-beta.solana.com` (buang proksi lokal
dari daftar kirim — proksi toh meneruskan ke hulu berbayar, jadi hanya menggandakan
beban). Bukti sesudah pasang: pemanasan melaporkan "pengirim tercepat 30 ms" dan
`tercepat` = hulu berbayar. Catatan: log lama menunjukkan kirim lewat proksi
publik memakan **3.676 ms** untuk transaksi yang sama.` (API + kuota di panel)

RPC publik Solana/Robinhood membatasi keras dan mati-matian (429/403, websocket
`InvalidStatus`). Jalan keluarnya langganan. Semua di bawah ini diukur nyata di
VPS ini, bukan dari dokumen.

## 1. Kunci API ≠ endpoint

`QN_...` (kunci API platform) BUKAN URL RPC. URL dibuat dulu lewat Admin API:

```
GET  /v0/account/info          -> nama paket & status langganan
GET  /v0/usage/rpc             -> credits_used / credits_remaining / limit / overages
GET  /v0/chains                -> slug rantai + jaringan (solana = slug "sol")
POST /v0/endpoints             {"chain":"sol","network":"solana-mainnet"}
                               {"chain":"robinhood","network":"robinhood-mainnet"}
     -> data.http_url / data.wss_url / data.id
GET  /v0/endpoints/{id}/rate-limits
GET  /v0/endpoints/{id}/logs   -> HTTP 401 (butuh kewenangan lain; jangan diandalkan)
```

Header: `x-api-key: <QN_...>`. Base `https://api.quicknode.com`. Rantai
**Robinhood (Arbitrum Orbit) juga tersedia** — berguna untuk proksi 8546.

Akun ini: paket **Build**, kuota **80.000.000 kredit/tahun**, `interval: yearly`,
`subscription.status: incomplete` (endpoint tetap hidup; status itu soal
pembayaran/verifikasi di dasbor — beri tahu bos ku, jangan diabaikan).

## 2. Simpan & pakai

- URL + kunci disimpan di `.env` (mode 600): `QUICKNODE_API_KEY`, `QN_SOL_URL`,
  `QN_ROB_URL`. **Jangan pernah** ditulis ke kode, log, atau chat.
- `web/sol_proxy.py` (8547) & `web/rpc_proxy.py` (8546) dijalankan PM2 **tanpa**
  pemuat `.env`; masing-masing punya `_env(k)` kecil yang membaca berkas itu.
  Tanpa ini hulunya tidak pernah masuk kolam.
- Token QuickNode ada di JALUR URL (`/<token>/`), jadi setiap tampilan wajib
  lewat `_nama(url)` (host saja). `url.split("//")[-1][:34]` yang lama memotong
  di tengah jalur dan **membocorkan token ke `/status` & log**.

## 3. Empat jebakan yang terbukti

1. **Batas 50 rps dihitung PER ITEM, termasuk tiap item di dalam batch.**
   Kiriman 120 permintaan sekaligus = 120 permintaan → 429 → hulu berlangganan
   dijeda → lalu lintas jatuh ke hulu publik. Obat: potong batch (≤40) DAN
   pasang ember-token `_kuota_qn(n)` (≤40 item/detik, tunggu maks 0,25 s; kalau
   penuh, permintaan dialihkan ke hulu cadangan — jangan sampai scanner lambat).
2. **HTTP 400 = permintaannya salah, bukan endpointnya.** Menghukum endpoint di
   sini membuat SEMUA hulu kena jeda sekaligus. Lewati tanpa hukuman.
3. **Hulu bisa "kelaparan" permanen.** Urutan lama = `gagal` menaik; sekali
   gagal sesaat, hulu berlangganan TIDAK PERNAH kembali 0 karena hulu publik
   selalu dipilih lebih dulu (terukur: 60 panggilan berturut ke hulu publik
   padahal QuickNode sehat). Obat: hulu berlangganan selalu di depan selama
   sehat (`_skor`/`_pilih`) + hukuman usang (>120 s) dilupakan.
4. **Jangan percaya urutan pilihan; buktikan dengan hitungan.** Yang dilaporkan
   panel = hulu dengan hit TERBANYAK (`dipakai_terbanyak` dari `_JML`), bukan
   `terbaik` (tebakan urutan yang bisa basi).

## 4. Kuota di panel STATUS

`web/qn_kuota.py`: `ambil()` (baca API, simpan 60 s) + `pakai_cepat()` (tanpa
jaringan, untuk panel). `web/status_server.py` menjalankan utas latar
`_segar_kuota_tiap(5 menit)` supaya penyegaran panel tiap 5 detik tidak
membanjiri API. Kartu **🔑 API TOKEN (QUICKNODE)** di `web/setingan.html`
menampilkan sisa/terpakai/persen + tabel hulu berlabel **KUNCI PRIBADI** vs
**NON-PRIBADI**, dan satu baris kesimpulan: kalau yang melayani bukan kunci
sendiri, panel menyebut host non-pribadi itu beserta peringatan 429/403.

Catatan: `credits_used` di API QuickNode ada **jeda beberapa menit** — angka 0
sesaat setelah trafik itu normal, bukan berarti pemakaian tidak tercatat.

## 5. Cara membuktikan hulu benar-benar dipakai

```
curl -s http://127.0.0.1:8547/status   # -> stat.dipakai_terbanyak, stat.panggilan_endpoint
curl -s http://127.0.0.1:8546/status
```
Uji beban yang benar: pakai parameter BERBEDA tiap panggilan (mis. alamat acak
untuk `eth_getBalance`, `getBalance` alamat berbeda) — kalau memakai method
ber-TTL, panggilan ke-2 dan seterusnya dilayani cache dan hitungan hulu tidak
naik (sempat menyesatkan: "20 panggilan" tapi hulu hanya +3).
