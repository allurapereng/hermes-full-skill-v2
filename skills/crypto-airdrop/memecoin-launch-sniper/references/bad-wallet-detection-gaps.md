# Lubang deteksi wallet jahat (dan cara menutupnya)

Tiga pelajaran yang terbukti dari uji live, semuanya bisa bikin notif BOT JAHAT
TIDAK muncul padahal koinnya berbahaya.

## 1. Filter yang cuma lihat PEMEGANG SEKARANG itu buta pada pelaku yang sudah kabur
Tukang rug hampir selalu **sudah jual** sebelum koinnya kita periksa. Jadi cek
pemegang (`getProgramAccounts`) selalu balas "bersih" untuk koin yang paling
berbahaya. Bukti nyata: koin yang justru MELAHIRKAN 11 wallet jahat pertama
(FIX6900, DEAR, TRIBUTE) semuanya balas "bersih" dari cek pemegang.

**Penutup lubang:** baca RIWAYAT transaksi koin -> ambil N pembeli paling awal ->
bandingkan dengan daftar jahat. Jejak tetap ada walau pelakunya sudah keluar.
Hasil uji: FIX6900 #1 kena, DEAR #1&#2 kena, TRIBUTE #1&#2 kena.
Implementasi: `_cekJahatPembeli()` + `detektif.pembeli_awal(mint, jumlah=10)`,
cache per koin 1 jam (`pembeli_cek_ttl_sec`), maksimal 2 koin per sapu
(`pembeli_cek_max`) supaya RPC tidak jebol.

## 2. RPC gratis tidak stabil -> JANGAN pernah lapor "bersih" saat gagal baca
Mint yang sama bisa balas **84 akun** lalu **0 akun** dalam hitungan menit
(indexed request kena batas per-metode / butuh token). Kalau kode menganggap
hasil kosong = bersih, koin berbahaya lolos tanpa notif.

**Aturan:** bedakan "bersih" vs "tidak tahu". Gagal baca -> `ok=False` +
catatan, dan **jangan** cache hasil gagal selama TTL penuh (pakai 15 detik supaya
cepat dicoba lagi). Jangan pula anggap `dapat=0` sebagai bersih: kalau supply > 0
tapi pemegang nol, itu indikasi RPC bohong -> lempar error, bukan bersih.

## 3. Sediakan sumber pemegang CADANGAN yang bukan RPC terindeks
Urutan sumber lapis DALAM:
1. `getProgramAccounts` di beberapa RPC + retry (`api.mainnet-beta.solana.com`
   masih paling sering jawab; `publicnode`/`drpc` balas `Indexed requests require
   a personal token`).
2. **Cadangan: RugCheck** `/v1/tokens/{mint}/report` -> `topHolders[].owner` +
   `pct`. Bukan RPC terindeks, jadi tetap jalan saat (1) ditolak.
   Konversi ke satuan modul: `raw = pct/100 * supply * 1e6`.
3. Kalau semua sumber gagal -> `ok=False` (fail-closed di jalur beli).

## 4. Cek pembeli awal HARUS dipanaskan sejak koin masuk daftar tunggu, bukan saat mau beli
Cek riwayat pembeli awal makan **4-13 detik** (10 tx terawal + jeda anti-429).
Kalau baru dijalankan di detik putusan beli, dua hal buruk terjadi: jendela masuk
kelewatan, atau gerbangnya dilonggarkan demi kecepatan. Solusinya **panaskan lebih
dulu** (fire & forget) begitu koin masuk daftar tunggu mcap -- saat itu koin toh
sedang menunggu jendela mcap (mis. 120 detik). Saat putusan beli tiba, hasilnya
tinggal dibaca dari cache hit (0 detik).

Tiga jalur memakai SATU cache yang sama (`_jp_hasil`, TTL `pembeli_cek_ttl_sec`):
1. panaskan (`_pembeli_panas`) dipanggil di loop tunggu mcap -- sekali per koin;
2. putusan beli (`_pembeliJahat` -> `[JAHAT-PEMBELI-BATAL]`) -- fail-closed seperti
   cek pemegang, jadi koin TIDAK pernah kebeli walau pelakunya sudah kabur;
3. sapu 120 detik untuk koin pantauan.

Jangan pernah mengganti gerbang ini dengan "timeout lalu lanjut beli" -- itu
fail-open dan menghapus gunanya. Kalau cek gagal baca, perlakukan sama seperti
`[JAHAT-RAGU]`: tahan dulu, jangan beli.

## 5. Uji gerbang dengan KOIN KANDIDAT, bukan cuma koin lama
Bukti bahwa gerbangnya punya gigi: jalankan cek ke koin-koin paling baru di
daftar layak-beli (mis. 4 koin teratas `lolos.json`) lalu hitung berapa yang
dibatalkan. Hasil nyata dari uji ini: 2 dari 4 kandidat dibatalkan karena satu
wallet panenan (`2UcS1C7PoEodaZ4h...`) muncul sebagai pembeli paling awal -- wallet
itu juga dikonfirmasi dari panen koin lain, artinya lintas-koin, bukan kebetulan.
Tanpa uji ini, "gerbang aktif" cuma klaim.
- Pemegang penuh: `getProgramAccounts` 2 program (`Tokenkeg...`, `TokenzQd...`),
  `dataSlice offset 32 length 40` -> 32 byte pertama = owner, 8 byte = saldo raw.
- Lawan angka dari pihak ketiga: RugCheck `risks[]`, `lpLockedPct`, `topHolders[]`
  (epoch `insider` flag). Cocokkan dengan hitungan sendiri.
- Uji positif WAJIB pakai koin yang benar-benar melahirkan wallet jahat, bukan
  koin acak — kalau cuma koin acak, "bersih" tidak membuktikan apa-apa.
