# Permintaan pasar x402 & cara ditemukan (angka terukur)

Dipetik dari pengukuran publik beberapa indeks katalog x402 (puluhan ribu endpoint, jendela 30 hari) dan dari corong
milik sendiri. Pakai untuk MEMUTUSKAN produk & harga sebelum menulis kode — bukan untuk mengutip angka sebagai klaim
pasar hari ini (angka bergerak; yang stabil adalah polanya).

## 1. Sebaran uang

- Penghasilan **terkonsentrasi**: beberapa penjual teratas menyerap mayoritas; peringkat ke-10 hanya ratusan dolar
  sebulan. Konsekuensi praktis: kanal ini **tambahan**, bukan sumber utama — jangan janjikan sebaliknya.
- Rata-rata pembayaran **~2 sen**. Kategori dengan pembayar terbanyak: **token/wallet/market analysis** (puluhan ribu
  pembayaran, ratusan–ribuan dompet), disusul web-search/extraction, enrichment (perusahaan/orang), LLM inference,
  on-chain action. Barang jadi jarang dibeli; **jawaban** dibeli.
- Pembelian datang dalam tiga bentuk: (a) **banyak panggilan kecil** (model per-panggilan, menjangkau pembeli
  terbanyak), (b) **saldo dibeli sekali** (kredit/gift card, rata-rata dolar), (c) **pekerjaan** (bounty/audit,
  rata-rata belasan dolar per pembayaran — paling jarang tapi paling besar per transaksi).

## 2. Bentuk produk yang menang

| Kelas | Contoh | Harga | Catatan |
|---|---|---|---|
| Bacaan kecil komposabel | saldo native + ERC-20, block number, nonce, gas, metadata kontrak | $0,001–0,008 | kepadatan panggilan tertinggi; agen merangkai |
| Verdict | “apakah token ini aman / layak disentuh” | ~$0,02 | penjual dengan pembayar terbanyak; kelas teratas |
| Enrichment | perusahaan, orang, profil, sosial | $0,005–0,05 | pembayar sedang, repeat tinggi |
| Pekerjaan | audit/analisa/kontrak kerja lewat x402 | ~$15 | per transaksi paling besar, frekuensi rendah |

Aturan harga: **$0,001–0,01 = 38% katalog dan kepadatan panggilan terbaik**; di atas **$0,05** panggilan kolaps
kecuali produk benar-benar unik. Endpoint multiguna boleh dinaikkan ke harga kelas pemimpin hanya bila pembanding
langsung (penjual teratas di kelas itu) memang memakai harga itu.

## 3. Pengganda penemuan (yang paling sering diabaikan)

- **Bundle multi-rantai: 12–44×** panggilan median dibanding satu-rantai (satu-rantai ≈ 0,91×). Satu endpoint yang
  menjawab 10–15 rantai sekaligus mengalahkan banyak endpoint sempit.
- **Kata “real-time”: 3,14×**; kata **“x402”: 1,52×**.
- **Penjual ber-nama: +1,4–1,7×**. 99,9% katalog tidak menyebut nama — menyebut diri sendiri (mis. `hermes-agentic`)
  adalah pembeda murah.
- **Fokus 1,99×** vs **mega-fleet (10+ listing) 0,83×**. Lebih baik sedikit rute yang padat panggilan.
- **Klaim persentase (“99% uptime”) justru 0,42×** — merugikan; jangan tulis.
- **Segar (“dipanggil hari ini”) ≈ 20× median** → jaga trafik settled; listing tanpa settled 30 hari gugur dari indeks.

## 4. Membaca angka direktori tanpa tertipu

- **Trafik grader:** pemeriksa membayar 1× ke setiap rute. Pola `calls/payer ≈ 1` di host dengan banyak rute =
  uji/gerbang, bukan permintaan. Yang menandakan permintaan nyata: **≥3 panggilan per payer** pada rute yang sama.
- Selalu hitung **calls per payer**, dan buang rute yang hanya punya 1 panggilan per dompet sebelum menaikkan harga.
- Deskripsi harus berupa **use-case** (kapan agen memakainya). Metadata yang berbunyi seperti instruksi ke agen bisa
  disaring sebagai risiko prompt-injection oleh indeks.

## 5. Resep instrumen corong (wajib sebelum iterasi produk)

Skema satu baris per panggilan, ditulis dari pustaka gerbang bersama:

```json
{"ts":"…","jenis":"402|bayar","rute":"/x402/balance.php","ip":"…","ua":"…","ref":"…","harga":"2000","alasan":"X-PAYMENT header is required","payer":"0x…"}
```

- Catat **keduanya**: challenge (`402`) dan settle (`bayar`) — rasionya itu konversi per rute.
- Simpan `payer` dari respons settle; bandingkan ke alamat kita sendiri untuk memisahkan **uang luar** dari **uji-diri**.
- Pelapor berkala (mis. 6 jam) mengirim ringkasan: rute, `402`, `bayar`, pembayar unik, UA teratas; kirim hanya bila
  angkanya berubah (anti-spam).
- Buang duplikasi: satu panggilan bisa tercatat `402` dua kali (v1+v2) — hitung rute, bukan baris.

### Pohon keputusan iterasi

1. `402` tinggi, `bayar` nol → **jurang konversi**: deskripsi/harga/skema, atau bukti (contoh keluaran) kurang jelas.
2. `402` nol → **masalah penemuan**, bukan mutu data: tambah direktori, bungkus jadi paket toolkit/MCP yang agen sudah
   pakai, atau ganti nama rute agar mudah ditemukan.
3. `bayar` hanya dari alamat kita sendiri → **tidak ada pembeli**; jangan naikkan harga, tambah sebaran dulu.
4. Pembeli berulang muncul → baru naikkan harga/kualitas produk.
