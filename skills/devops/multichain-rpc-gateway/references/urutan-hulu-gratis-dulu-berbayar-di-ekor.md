## Urutan hulu: GRATIS dulu, BERBAYAR di ekor (kebijakan pemilik)

Hulu disusun per rantai di `hulu.json`: `{url, kelas: gratis|bayar, headers?}`. Server mengurutkan `gratis`
selalu di depan dan `bayar` di ekor, apa pun urutan berkasnya. Hulu berbayar hanya tersentuh kalau seluruh hulu
gratis gagal (masing-masing sudah dicoba + disimpan mati 30 dtk).

- Hulu berbayar butuh header: Tatum `x-api-key` (base/eth/arb/op/polygon/bsc/avax/solana: `<chain>-mainnet.gateway.tatum.io`,
  arbitrum = `arbitrum-one-mainnet`, avalanche = `avalanche-mainnet`); QuickNode menaruh token DI JALUR URL
  (`https://<nama>.quiknode.pro/<token>/`).
- Jangan cetak nilai kunci; baca dari `/root/.secrets/tatum.key` dan `/root/solscan/.env` saat menyusun `hulu.json`.
- Uji jalur berbayar tanpa menyentuh produksi: `RPC_PAKSA_BAYAR=1 RPC_PORT=8589 python3 server.py` (instance kedua,
  hanya hulu bayar). Matikan dengan PID eksplisit, bukan pola.
- Alasan angka: gratis base `getBalance` p50 32,4 ms vs Tatum 56,0 ms → berbayar BUKAN lebih cepat, jadi wajar jadi cadangan.
- `/chains` menampilkan kelas tiap hulu supaya urutan prioritas bisa diperiksa dari luar.

