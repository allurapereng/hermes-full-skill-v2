# Mengukur pemasukan nyata (pembeli LUAR) — bukan aktivitas katalog

Pertanyaan pemilik yang harus dijawab dengan angka: "berapa pembelian dari orang luar dalam N jam terakhir".
Jawaban yang salah paling umum: menghitung semua settlement (padahal mayoritas uji/penyemaian sendiri) atau
menghitung permintaan `402` sebagai penjualan. **402 = penemuan, bayar = pendapatan.**

## Dua sumber wajib, harus cocok

1. **Corong server** (`/home/databotm/logs/x402-funnel.jsonl`; kalau `/home/databotm` tidak ada, `lib-x402.php`
   jatuh ke `sys_get_temp_dir()/x402-funnel.jsonl` — cari dengan `find / -name x402-funnel.jsonl`).
   Baris memuat: `ts`, **`kind`** (`"bayar"` / `"402"`), `internal`, `rute`, `ip`, `ua`, `fasilitator`, `tx`, `payer`.
   Jangan memfilter pakai `jenis`/`waktu`/`price` — kuncinya `kind`, dan `price` sering kosong pada baris bayar,
   jadi nilai dolar harus diambil dari on-chain.
2. **On-chain** Base: `eth_getLogs` USDC `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`,
   topic0 `Transfer`, topic2 = payTo di-pad 64 hex.

Kalau keduanya sama → angka sah. Kalau beda → sebutkan bedanya, jangan pilih yang lebih enak.

## RPC yang benar-benar melayani `eth_getLogs`

Jangan pakai RPC publik pertama yang muncul di dokumentasi untuk memindai log. `https://mainnet.base.org`
menjawab `eth_blockNumber` normal tetapi MEMBATASI log: `{"code":-32011,"message":"request limit reached"}`
bahkan untuk rentang 1.000 blok — hasilnya `0 transfer` yang tampak seperti "tidak ada pemasukan", bukan galat.

Urutan yang bekerja: uji satu rentang kecil (200 blok) pada beberapa RPC dulu dan pilih yang mengembalikan
`result` (bukan `error`), baru pindai penuh per 5.000 blok. Pada pengukuran nyata `https://base-rpc.publicnode.com`
melayani `getLogs` penuh; kandidat lain: `base.drpc.org`, `1rpc.io/base`, `base.llamarpc.com`.
Selalu cetak `error` mentah bila `result` kosong — "nol" tanpa membedakan galat vs kosong adalah laporan palsu.

## Jendela waktu dihitung dari TIMESTAMP BLOK

Base **bukan** 2 dtk/blok; 6 jam ternyata ±108.000 blok (≈0,2 dtk/blok), bukan 86.400. Jangan konversi jam→blok
dengan asumsi. Cari blok awal dengan binary search: `eth_getBlockByNumber(n).timestamp` sampai
`timestamp < now - jam*3600`, baru pindai `getLogs` per 4.000 blok (rentang besar dibalas kosong secara senyap
oleh sebagian RPC).

## Dompet yang WAJIB dikecualikan

`payTo` penjual + dompet uji + dompet penyemaian. Tanpa daftar ini, 21 dari 22 "pembayaran" adalah diri sendiri
dan laporan akan berbunyi seperti ada pendapatan padahal tidak. Tandai tiap baris `LUAR` / `diri` sebelum menjumlah.
Nilai per transaksi = `int(log.data,16) / 1e6` (USDC 6 desimal), bukan field harga di corong.

**Saldo `payTo` yang naik BUKAN pendapatan.** Menyemai katalog (membayar tiap resource sekali agar terindeks)
memindahkan dana dompet-pembayar → `payTo`; saldo penerima naik ratusan milidetik dolar sementara kekayaan bersih
berkurang sebesar biaya. Ukuran yang benar selalu dua angka berdampingan: `masuk total` vs `masuk dari LUAR`
(pada satu pengukuran: $1,48 masuk, hanya $0,016 dari luar, sisanya perpindahan antar dompet sendiri).

## Format jawaban yang diminta pemilik

```
<b> jam: 402=<n> · bayar=<n>
  oleh kita: <n> · oleh LUAR: <n>
  nilai luar: $<x>
  detail: <waktu UTC> <rute> $<harga> <payer> ua=<UA> tx=<hash>
```
Sertakan perbandingan 24 jam / 72 jam kalau hasilnya kecil, supaya jelas itu bukan jendela yang salah pilih.
Kalau nol: tulis **honest zero**, jangan membulatkan "ada aktivitas" menjadi "ada pemasukan".

## Bacaan yang berguna dari data ini

- Rasio `402` : `bayar` dalam ribuan : satu = masalah PENEMUAN, bukan harga. Periksa UA yang meminta 402:
  `uvd-bazaar-health`, `lumiere-paycheck-prober`, `SettledProbe`, `x402-observer` = crawler indeks, bukan pembeli.
- UA pembeli yang benar-benar membayar bisa membuka kanal baru: router pihak ketiga (mis. `agentic-router`)
  membayar tanpa kita daftar → layak dikejar jalur pendaftarannya.
- Produk yang dibeli berulang oleh pembeli luar = sinyal kuat; produk yang hanya muncul di 402 = kandidat
  perbaikan contoh parameter/deskripsi, bukan otomatis tambah harga.

## Alat siap pakai

`scripts/audit_pembeli_luar.py` — memindai corong + on-chain sekaligus, mencetak hitungan luar vs diri,
menolak menjumlah kalau daftar dompet sendiri belum diberikan.
