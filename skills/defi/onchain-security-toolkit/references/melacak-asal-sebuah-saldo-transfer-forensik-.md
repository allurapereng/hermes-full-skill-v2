# Melacak ASAL sebuah saldo / transfer (forensik yang tidak boleh ditebak)

## Melacak ASAL sebuah saldo / transfer (forensik yang tidak boleh ditebak)

Dipakai saat pertanyaan berbunyi "kok saldo wallet ini ada isinya?", "dari mana dana ini masuk?", atau saat perlu
membuktikan sebuah pembayaran benar-benar terjadi. **Jangan pernah menjawab dari `eth_getLogs` berjendela besar:**
node publik membalas **hasil KOSONG secara senyap** untuk rentang blok lebar (scan 5.184 kueri pernah menemukan 0
transfer padahal dananya ada) — kosong dari kueri besar bukan bukti "tidak ada transfer".

Urutan yang bekerja:

1. **Bisect ketinggian blok, bukan pindai rentang.** Baca saldo historis dengan `eth_call balanceOf(addr)`
   pada blok tertentu (`balanceOf` = `0x70a08231` + alamat dipad ke 64 hex), lalu bisect: blok bawah = 0, blok atas = ada,
   ~25 langkah sudah mempersempit jutaan blok ke satu blok. Butuh node **arsip** (mendukung `eth_call` pada blok lama).
2. **Konfirmasi silang pada ≥2 RPC** sebelum mempercayai hasil arsip; kalau satu RPC balas angka berbeda,
   node itu yang salah, bukan riwayatnya.
3. **Baru ambil log di jendela sempit** (`fromBlock = blok-2`, `toBlock = blok+2`, topics `Transfer` dengan
   `topic[2]` = penerima) → dapat `transactionHash`, lalu `eth_getTransactionByHash` untuk pengirim (`from`), nilai, gas.
   Jendela ±2 blok selalu terjawab; inilah alasan bisect lebih murah daripada pindai.
4. **Klasifikasi jalur pembayaran dari bentuk tx** — `transferFrom` (selector `0x23b872dd`) yang dijalankan
   alamat fasilitator dengan `from` bukan pengguna = **settlement gasless (x402/CDP)**, bukan setoran manual.
   Sebut jenisnya di laporan; "uang muncul entah dari mana" bukan jawaban.
5. Kalau saldo sekarang berbeda dari jumlah transfer masuk, **bisect penurunan berikutnya** dengan cara yang sama —
   selisih 0,001–0,1 USDC biasanya biaya/uji, dan itu harus disebut sebagai item terpisah, bukan dibulatkan hilang.

Pitfall yang terukur:
- **Waktu blok jangan diasumsikan.** Base sekarang ~**250 ms/blok** (bukan 2 s): mengubah selisih blok menjadi "hari"
  dengan asumsi 2 s membuat estimasi meleset ~8× dan menjadwalkan ulang scan ke jendela yang salah. Selalu ambil
  `timestamp` blok yang kamu temukan; itu satu-satunya sumber tanggalnya.
- **Gateway ber-rate-limit.** `base.gateway.tenderly.co` menjawab **429** setelah ribuan kueri beruntun; endpoint
  arsip lain (`base-rpc.publicnode.com`, `1rpc.io/base`, `base.drpc.org`, `mainnet.base.org`) tetap melayani
  `eth_call` historis. Laju ~1,5 dtk/kueri cukup untuk bisect dan menyilang-cek.
- **Alamat kita sendiri wajib dicek bentuknya** sebelum menyalahkan RPC: alamat EVM sah = `0x` + tepat 40 hex.
  Klaim "alamat invalid" dari sebuah API sering gejala konstraink input, bukan alamatnya rusak — verifikasi `len`
  dan regex dari salinan lokal sebelum melaporkan wallet bermasalah.

Resep perintah + contoh kasus lengkap (transfer masuk x402, keluarnya biaya uji kecil, koreksi asumsi blok):
`references/melacak-asal-saldo.md`.

