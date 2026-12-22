# Ekonomi gas, ledger on-chain, dan halaman pasar (merchant/facilitator/harga)

Tujuan: mengubah "berapa yang masuk?" dan "berapa harga yang benar?" dari opini jadi angka yang bisa
diperiksa pembeli. Dipakai setelah katalog hidup (>20 rute) dan wallet penjual punya riwayat.

## 1. Prinsip yang mengikat

- **Biaya gas settlement MASUK = nol bagi penjual.** Pembeli menandatangani dan membayar gas; log `Transfer`
  hanya menunjukkan pengirim. Karena itu harga tidak perlu menutup gas penerimaan — yang perlu ditutup hanya
  transfer KELUAR milik kita (menarik dana, mengisi wallet uji).
- **Jangan menyebut satu baris `buyer` sebelum menyaring wallet sendiri** dan sebelum tahu asal dananya.
  Alamat relay fasilitator yang mendanai wallet pertama kali BUKAN penjualan; labeli `facilitator relay`.
- **Angka yang dipublikasikan harus berasal dari rantai atau dari berkas data hasil sapuan**, bukan dari
  catatan aplikasi. Kalau bacaan gagal: tulis `tidak terbaca`, jangan `$0`.
- **Harga diposisikan terhadap persentil pasar, bukan perasaan.** Hitung ulang dari korpus sebelum mengubah.

## 2. Sapuan gas + ledger (resep)

1. Alamat tetap: USDC Base `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`, topik `Transfer`
   `0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef`.
2. `eth_getLogs` **wajib dipotong**: RPC publik menolak rentang besar. Batas terukur: `base-rpc.publicnode.com`
   50.000 blok, `1rpc.io/base` 100.000 blok, `base.drpc.org` balas 400 untuk filter panjang. Mulai 100k,
   turunkan ke 50k/25k bila ditolak, dan lewati jendela yang tetap gagal (satu jendela tidak boleh
   menghentikan seluruh sapuan).
3. Untuk kasus masuk: filter `topics=[TRANSFER, null, pad(payTo)]`. Untuk pengeluaran: `topics=[TRANSFER, pad(payTo)]`.
4. Gas per tx hanya ada di **receipt**: `gasUsed × effectiveGasPrice` (bukan `gas`). Ambil batch 25 receipt
   per request; simpan `status` untuk membedakan revert.
5. Konversi USD butuh harga ETH: `api.coinbase.com/v2/prices/ETH-USD/spot` lalu
   `okx.com/api/v5/market/ticker?instId=ETH-USDT` sebagai cadangan. Simpan harga yang dipakai di keluaran.
6. Keluaran satu berkas JSON: `{blok_akhir, eth_usd, masuk{n_tx,usdc,gas_eth,gas_usd},
   keluar{...}, per_pengirim[], tx_masuk[]}` — halaman situs membaca berkas ini, jadi angkanya bisa
   direproduksi siapa pun.

Satuan yang mudah salah: USDC 6 desimal (`/1e6`), gas 18 desimal; `effectiveGasPrice` di Base sering
satuan gwei kecil sehingga biaya per transfer bisa <$0,001 — jangan dibulatkan ke nol.

## 3. Membaca hasilnya (klasifikasi yang benar)

- `ours` = wallet penjual + semua wallet uji yang kita kendalikan.
- `facilitator relay` = alamat fasilitator yang terlihat mentransfer ke kita (mis. CDP). Bukan pendapatan.
- `buyer` = sisanya. Pendapatan produk = jumlah baris `buyer` saja.
- Sajikan **In / Out** terpisah dan tulis eksplisit: gas pada baris In dibayar pengirim, biaya kita = baris Out.
- Selalu bandingkan pendapatan `buyer` dengan gas kita sendiri, lalu tulis hasilnya apa adanya (bisa defisit).

## 4. Ekonomi satuan dan titik impas

Rumus yang dipakai di halaman harga (semua variabel dari sapuan):

```
gas_per_keluar = total_gas_eth_keluar / n_tx_keluar * eth_usd      # ~$0,0008 di Base
biaya_bulanan  = gas_per_keluar * jumlah_transfer_keluar_per_bulan  # 30 tx ~ $0,024
impas_penjualan = biaya_bulanan / harga
```

Terukur di lapangan: impas ≈ **8 penjualan/bulan @$0,003** atau **5 @$0,005**. Kesimpulan yang harus
disampaikan ke operator: **gas bukan penghambat; penemuan yang menghambat**. Jangan menaikkan harga untuk
menutup gas — tambah permukaan penemuan.

## 5. Halaman pasar (yang membuat kita terlihat setara pemain besar)

Bangun dari korpus katalog fasilitator (ratusan MB JSON array) **tanpa memuat seluruh berkas**: baca potongan
4 MB, cari `{` berikutnya, potong objek dengan penanda kurung berimbang (sadar-string), `json.loads` per objek.
Itu memberi hitungan yang sama dengan memuat penuh tapi hemat RAM.

- `/merchant/` + `/merchant/<payTo>.html` — peringkat merchant menurut jumlah resource, median harga, jaringan,
  sampel 3 resource. Sertakan halaman merchant KITA sendiri supaya pembandingnya jujur.
- `/facilitator/` + per fasilitator — hanya untuk fasilitator yang punya jejak yang bisa ditunjuk (tx/block).
  Kalau atribusi per-transaksi tidak terlihat di log, tulis itu; jangan mengarang.
- `/onchain.html` — ledger: rentang blok, In/Out, tabel per pengirim berlabel `buyer|ours|facilitator relay`,
  catatan bacaan jujur.
- `/harga.html` — tabel tier + posisi persentil + blok impas + **kalkulator JS** (slider panggilan/bulan dan
  porsi tier berat) yang menghitung revenue, cost, net, dan rasio "× lebih murah dari median".

Aturan tampilan: setiap tabel memakai angka yang bisa dilacak ke berkas data; chip keunggulan harga harus
menyebut median/p25 dan jumlah sampel, bukan "termurah" tanpa dasar.

## 6. Jebakan yang sudah menggigit

- **Sitemap bisa menyusut** saat dua pembangun menulis berkas yang sama: generator utama menulis ulang
  `sitemap.xml` dari nol, lalu penambah halaman pasar menyisipkan URL — kalau blok penyisip terhapus/terlewat,
  jumlah `<loc>` jatuh (158 → 94) tanpa galat. Setelah SETIAP rebuild, hitung `<loc>` dan bandingkan dengan
  perkiraan (beranda + halaman alat + server + merchant + facilitator + onchain + harga).
- **Nav 5+ tautan meluber di 390 px.** Bungkus nav di media ≤560 px (`flex-wrap`, tinggi auto) dan beri
  `word-break:break-all` pada alamat monospace; ukur luber (`scrollWidth - clientWidth`) sesudah perbaikan,
  bukan sebelum.
- **Produk yang slug-nya berkas statis** (mis. `delta.json`) menghasilkan URL `.php` 404 dan selalu gagal
  daftar → keluarkan dari katalog produk, perlakukan sebagai resource gratis.
- **Timer perapian hanya menyalin berkas yang disebut di `ExecStartPost`.** Menambah direktori baru (`merchant/`,
  `facilitator/`) tanpa menambah baris salin + `chown` membuat halaman baru tidak pernah sampai ke docroot.
- **Label `buyer` untuk transfer pendanaan** membuat pendapatan tampak 40× lebih besar. Selalu periksa alamat
  relay fasilitator lebih dulu.
