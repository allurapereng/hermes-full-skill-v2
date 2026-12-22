# Akuntansi pemasukan & pemantau pembeli (kanal 402)

Untuk pertanyaan operator "berapa pendapatan kita": jawabannya harus dibaca dari rantai, bukan dari catatan
panel, dan bukan dari daftar peluang. Berkas ini berisi resep mengukurnya + cara memasang pemantau yang tidak
berbohong.

## 1. Corong mencatat ADANYA pembayaran, bukan nominalnya

Log penjual (baris `bayar`) memberi `rute`, `fasilitator`, `payer`, dan `tx`. Nominalnya HARUS dibuka dari
transaksi: banyak settle dijalankan lewat Multicall3, jadi `to` transaksi bukan wallet kita dan tidak ada
field nilai di akar — jumlahnya hanya muncul sebagai log `Transfer` di kontrak token.

```python
# ambil log Transfer yang PENERIMANYA wallet kita
rcp = rpc(base_rpc, "eth_getTransactionReceipt", [tx])
for lg in rcp["logs"]:
    if lg["address"].lower() != USDC_BASE.lower(): continue
    if lg["topics"][0] != "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef": continue
    if ("0x" + lg["topics"][2][-40:]).lower() == DOMPET: total += int(lg["data"], 16) / 1e6
```

- USDC/TIP-20 memakai **6 desimal**; jangan bagi 1e18.
- RPC Base: `mainnet.base.org` membalas 403 pada panggilan berulang dari IP datacenter, `1rpc.io` punya limit
  harian. Pakai `base-rpc.publicnode.com` / `base.drpc.org` dan selalu sediakan daftar cadangan.
- Verifikasi saldo dengan **beberapa RPC sekaligus** dan tuntut angkanya sama sebelum melaporkannya; satu RPC
yang mengembalikan error mudah terbaca sebagai "saldo nol".

## 2. Pisahkan uang LUAR dari uji-diri lewat berkas, bukan lewat kode

Wallet uji (seller + semua wallet pembeli-buatan) ditulis satu alamat per baris di sebuah berkas daftar
(mis. `dompet-uji.txt`). Kedua alat — penghitung pendapatan dan pemantau — membaca berkas yang sama. Menambah
wallet uji baru karena itu tidak perlu menyunting skrip, dan risiko "wallet uji dilupakan sehingga terhitung
sebagai pendapatan" hilang.

## 3. Bukti jalur PEMBELI LUAR = wallet kedua, bukan bayar-ke-diri-sendiri

Membayar ke diri sendiri membuktikan kode verifikasi jalan; ia TIDAK membuktikan jalur pembeli asing. Resep
pembuktian (murah, sekali jalan):

1. Buat wallet kedua (`viem/accounts.generatePrivateKey`, simpan 0600) — alamat harus benar-benar berbeda.
2. Danai dari wallet penjual (TIP-20 transfer, mis. 0,1 unit) — bukan menyunting alamat di kredensial.
3. Minta challenge dari sudut pembeli, bayar rute yang belum pernah dibeli dari wallet KEDUA itu.
4. Tuntut `200` DAN `payer` pada respons = alamat wallet kedua. Itu buktinya.
5. Tambahkan wallet kedua ke berkas daftar wallet uji (langkah 2 di atas) supaya tidak dihitung sebagai pendapatan.

## 4. Bentuk pemantau yang tidak berbohong

Loop tiap ~3 menit (log ditulis per permintaan; jeda 10 menit membuat kabar pembelian terasa lambat). Ringkasan
ditulis ke berkas SELALU (walau nol); notifikasi dikirim HANYA untuk uang masuk baru dari pihak luar:

- Lacak tx yang sudah dilihat di state JSON (kumpulan hash), bukan sekadar "baris terakhir" — log bisa tumbuh di
  tengah berkas.
- Pisahkan pembeli luar vs uji-diri lewat daftar wallet uji (bagian 2).
- **Putaran pertama jangan memuntahkan satu notifikasi per baris riwayat.** Riwayat sebelum pemantau hidup bukan
  kabar baru; kirim satu ringkasan pembuka, lalu senyap sampai ada yang benar-benar baru.
- Ambil nominal dari rantai (bagian 1) supaya pesan berbunyi "$0,004 masuk", bukan "ada aktivitas".
- Saklar berhenti berbasis berkas (`PANTAU-...-STOP`).
- Uji kanal notifikasinya dengan satu pesan uji sebelum mengklaim pemantau siap.
- **Canary jalur baca (wajib).** Ringkasan mencetak JUMLAH BARIS TERBACA di samping jumlah pelunasan; bila
  `baris terbaca == 0` padahal ukuran berkas besar, atau pembaca mengembalikan pesan galat (`larger than the
  maximum allowed…`, 401, potongan), itu **jalur baca rusak — bukan dunia tanpa pembeli**: berteriak, jangan
  melaporkan nol. Log yang tumbuh melewati batas baca panel adalah penyebab paling sunyi; pakai endpoint ekor
  ber-kunci. Uji canary-nya dengan sengaja menunjuk berkas besar sebelum mempercayai pemantau.
- **Jangan menebak nama medan respons.** Cetak tipe tiap kunci lebih dulu (`{k: type(v).__name__}` plus satu
  contoh untuk list) — medan yang salah nama mengembalikan daftar KOSONG yang membaca sebagai "tidak ada data",
  dan itu memakan dua putaran perbaikan. Pada endpoint ekor kita: isi baris ada di `baris` (list),
  `baris_dibaca` = jumlah (int), `dari_ekor` = bool, `ukuran_byte` = ukuran (int). Balasannya juga **selubung
  JSON** (`{ok, baris:[…]}`, tiap elemen = SATU baris log sebagai string), bukan JSONL baris-per-baris —
  parser yang membaca `splitlines()` lalu gagal mendapat 0 baris dari respons 500 KB yang sehat.
- **Bacaan yang SEHAT pun bisa buta JENDELA (dosa paling sunyi).** Pembaca ekor memotong di N baris
  (endpoint kita: `min(2000, n)` — meminta 60.000 tetap balas 2.000). Traffic segar mendorong pembelian yang
  nyata keluar dari jendela dalam hitungan jam: 12 pembelian luar dalam 4 menit terbaca sebagai
  `pembeli luar 0` karena sudah tergeser, dan laporan itu tampak sehat (200 + baris penuh + tanpa galat).
  Aturan: **jendela ekor atau UI apa pun BUKAN bukti "tidak ada pembelian"**; hitungan pembeli/pendapatan
  WAJIB dari agregat sisi-server atau dari rantai (bagian 5).
- **Notifikasi pembelian memuat robot/agen pembeli (UA)**, bukan hanya jumlah dan alamat: UA memisahkan agen
  sungguhan dari verifikator sekaligus menunjukkan pintu mana yang mendatangkan pembeli.
- **Probe katalog bukan permintaan.** UA seperti `uvd-bazaar-health`, `SettledProbe`, `PayAI-Bazaar`,
  `lumiere-paycheck-prober`, `x402-observer`, `GENESIS-Live-Demand-Radar` mengetuk rute kita tanpa membayar —
  tandai internal/abaikan supaya "aktivitas" tidak dibaca sebagai permintaan pasar.

## 5. Menghitung "berapa pembeli dari luar" — urutan yang tidak boleh dibalik

Pertanyaan ini paling mudah dijawab SALAH. Urutan yang benar:

1. **Muat berkas dompet-sendiri DULU** (bagian 2) — sebelum satu angka apa pun dihitung. Dua dompet uji kita pernah
   berbeda nama (`bayar.py` memakai satu wallet, `uji_*` memakai wallet lain), dan analisa lepas yang tidak membaca
   berkas daftar itu melaporkan wallet uji sebagai "pembeli terbesar" (terukur: $0,0880 → $0,0360 setelah disaring).
   Konsekuensi: setiap wallet uji baru **dituliskan ke berkas itu pada detik ia dibuat**, bukan saat ingat.
2. **Pembeli = topik-1 log `Transfer`** di mana topik-2 == wallet kita. `from` TRANSAKSI adalah relayer
   fasilitator: satu alamat relayer bisa memuat ratusan pembayaran, dan mengklasifikasi per-`from` membuat semua
   pembayaran kita tampak berasal dari 1–2 "pembeli besar" yang sebenarnya bukan pembeli.
3. **Sapuan rantai penuh untuk total**, bukan jendela corong dan bukan ledger lokal. Catatan lokal bisa KURANG
   baris: ledger kita mencatat 4 tx untuk satu wallet sementara rantai menunjukkan 12 tx dengan pola harga sama →
   total dari ledger salah separuh dan tidak ada galat yang menunjukkannya. Parameter yang terbukti: potongan
   **50.000 blok** per `eth_getLogs` (filter `address` USDC + `topics[0]` Transfer + `topics[2]` = wallet kita),
   ~2,6 juta blok (≈7 hari di Base, blok ~250 ms) selesai dalam ~50 kueri tanpa kegagalan; kalau satu jendela
   membalas `None`/kosong sementara jendela lain berisi, potong lebih kecil (5.000) — jangan simpulkan "tidak ada".
   Simpan hasilnya sebagai berkas bukti per alamat (tx, nilai, rentang blok) supaya jawaban bisa diaudit ulang.
4. **Saring tiga kelas terpisah, jangan digabung**: pembeli luar (uang nyata) · dust/kiriman 0 nilai (bukan
   pendapatan, sebut apa adanya) · milik sendiri (uji + semai). Angka yang dilaporkan: jumlah ALAMAT luar, jumlah tx,
   nominal, dan pemilik terbesar — plus penegasan bila satu dompet menyapu 12 rute sekaligus (pola verifier, bukan
   permintaan pasar).

Ledger lokal & corong tetap berguna untuk RUTE dan UA (pembeli mana membeli produk apa), tapi bukan untuk total uang.
Bila keduanya berbeda dengan rantai, laporkan semuanya dengan sebabnya — jangan pilih yang paling enak dilihat.

## 6. Pagar akuntansi (paling mahal kalau dilanggar)

- **Gagal-baca BUKAN nol.** Skrip yang mengembalikan `0`/`None` saat RPC gagal akan melaporkan "belum ada
  pendapatan" di tengah pemasukan nyata. Pisahkan secara eksplisit: `terbaca` vs `tidak terbaca`, dan cetak
  "TIDAK TERBACA — jangan dibaca sebagai nol" bila tak satu pun tx terbaca.
- **Jangan campur feed global dengan saldo akun.** Sebagian platform menerbitkan feed pembayaran SELURUH platform
  (total kumulatif terus naik tiap menit) — itu bukan saldo kita. Saldo akun hanya dari pembacaan saldo milik
  wallet kita sendiri.
- **Biaya uji adalah biaya.** Bayar-ke-diri-sendiri hanya kehilangan fee; jembatan antar-rantai kehilangan fee
  jembatan; uji-beli ke endpoint pihak lain kehilangan penuh. Laporkan pemasukan BRUTO dari pihak luar dan biaya
  uji secara terpisah, lalu satu angka net.
- **Tulis hasilnya sebagai angka + daftar per rute**, dan sebutkan bila sebagian besar pemasukan berasal dari satu
  dompet — "satu pembeli" bukan permintaan pasar.

## 7. Rekap sisi-server untuk pertanyaan "sudah ada yang beli belum?"

Prosedur yang menjawab pertanyaan itu dengan benar, urutannya tidak boleh dibalik:

1. **Rantai dulu.** Agregat catatan pembayaran on-chain per PENGIRIM, buang alamat sendiri, jumlahkan nilainya.
   Ini satu-satunya sumber yang punya nominal sekaligus tidak bisa dipotong: corong hanya mencatat ADANYA
   permintaan (`jenis=bayar` tak memuat harga), sedangkan catatan rantai memuat `from` + nilai tiap tx.
2. **Baru tanya jendela log** untuk konteks (rute, UA, fasilitator) — bukan untuk total.
3. Kalau dua sumber berbeda, laporkan keduanya dengan sebabnya (mis. corong menghitung 14 pelunasan luar,
   rantai 16 — sebagian pembayaran tak tercatat di corong), jangan pilih yang enak dilihat.

Resep rekap sisi-server (PHP, di hosting yang sama, gerbang kunci jalur-dalam yang sama seperti pembaca ekor):

- Baca berkas **berpotongan** (`fread` 1 MB + simpan ekor baris yang belum utuh) sampai EOF, hitung: total baris,
  `jenis=bayar`, `jenis=402`, agregat per `payer`, dan daftar pelunasan LUAR (buang daftar dompet-sendiri).
- Kembalikan `luar_n` + `luar_ekor` (10 terakhir) supaya pemantau bisa mengabarkan pembelian yang **sudah keluar
  dari jendela ekor** — inilah yang membuat pengawas benar-benar menangkap pembeli baru.
- Pemantau menyimpan `luar_rantai` (jumlah) di state; notifikasi dikirim saat angkanya NAIK, ambil nominal dari
  rantai, dan **seed dulu nilai lamanya** sebelum relaunch supaya penambahan kunci baru tidak memuntahkan
  notifikasi susulan.

Catatan lapangan yang mudah salah dibaca:

- **Alamat pengirim tx ≠ alamat pembayar di log `Transfer`.** Pembeli x402 memakai relayer gasless, jadi
  `eth_getTransactionReceipt(tx).from` adalah relayer (alamat ketiga) sementara yang membayar USDC adalah
  pengirim di log `Transfer`. Keduanya sah; rujuk `from` log Transfer untuk identitas pembeli.
- **Pembelian datang sebagai sapuan, bukan merata:** satu dompet membeli 12 rute berurutan dalam 4 menit.
  Karena itu "pembeli unik per jam" bukan metrik yang bermakna, dan jendela waktu pendek selalu menyesatkan.
- **Catatan publik katalog menambah satu kaki bukti** (`GET /v1/seller-record?wallet=` → `purchases.total`,
  `delivered`, `last_at`). Pakai untuk membuktikan pembeli LUAR saat corong dan rantai tak sepakat.

## 8. Atribusi per PRODUK ("produk mana yang paling banyak dibeli")

- **Total uang dari rantai, peta produk dari corong.** Gabungkan: sapuan rantai memberi `tx` + pengirim + nilai;
  baris corong memberi `tx` → `rute`. Tanpa gabungan itu jawaban hanya bisa "satu dompet membeli 12 tx" tanpa satu
  pun nama produk.
- **Corong berotasi.** Terukur: berkas 8.500 baris menyusut jadi 3 baris (`bayar_total: 1`) dan salinannya pindah ke
  `x402-funnel.jsonl.<stempel>`; pembaca ber-N-baris memotong, sehingga salinan itu terbaca seolah kosong. Karena itu
  tulis **ledger append-only sendiri saat settle** (`tx, payer, rute, harga, ts`) di luar berkas corong — jangan
  pernah menjadikan log yang berotasi sebagai satu-satunya sumber atribusi produk.
- Bila rute sebuah tx sudah hilang di semua salinan, katakan **tidak dapat dipetakan** + nominalnya. Tier harga
  (mis. $0,001) boleh menyempitkan dugaan, tapi tulis sebagai dugaan — jangan sebagai fakta.
- Pola pembeli-verifier yang berulang: **12 rute BERBEDA masing-masing 1 tx**, bukan beberapa pembelian pada satu
  produk. Jadi "produk terlaris" sering berupa seri 1-1, dan yang layak dilaporkan adalah KELAS yang paling sering
  dibeli (utilitas murah: gas, probe, rpc, ip, onchain), bukan satu produk unggulan.
