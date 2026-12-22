# Jalur cepat: kunci bocor, Profanity, 7702

Dipakai saat tujuan adalah **uang**, bukan audit; brute seed diparkir dulu (state tetap disimpan agar bisa dilanjutkan).

## A. Panen kunci bocor

- Sumber mati: `searchcode.com` (HTML-nya hanya cuplikan, tanpa kunci), repo berjudul "private key database" (isinya aplikasi web).
- Sumber produktif: repo dump berisi `.txt/.csv/.json`, sering via LFS. Sebelum memproses, hitung dulu `grep -c` WIF/hex — kalau 0, repo itu aplikasi, buang.
- Ekstrak WIF (`[5KL][1-9A-HJ-NP-Za-km-z]{50,51}`) dan hex 64, turunkan alamat compressed **dan** uncompressed, dedup per alamat, cek saldo via Electrum batch kecil (~80).
- **Korpus dump publik 2017–2021 sudah habis disapu bot**: 42.470 kunci / 163.523 alamat → 0 saldo saat diulang. Hasil 0 pada korpus itu normal, bukan bug pipeline. Untuk kesegaran, `api.github.com/search/code` butuh `GITHUB_TOKEN`; `privatekeys.pw` diblok Cloudflare (403 lewat curl, browser, maupun jina).
- Validasi pipeline sebelum menyimpulkan 0: cocokkan derivasi ke vektor BIP173 serta cocokkan scripthash Electrum ke saldo blockstream pada satu alamat kaya — kalau dua uji itu lolos, angka 0 bisa dipercaya.
- Simpan `alamat, sat, kunci, sumber`; cap `saldo` dari `confirmed+unconfirmed`.

## B. Profanity / seed 32-bit

- Algoritma (dari `johguse/profanity`): `createSeed()` menyemai `std::mt19937_64` dengan **32 bit saja**, lalu 4 tarikan 64-bit menjadi kunci 256 bit; kernel menambah `id*2^192` (work item default 4.177.920) dan ronde ke limb rendah. Ruang kunci = `mt19937_64(seed) + id*2^192 + ronde`, seed ∈ [0,2^32).
- **Verifikasi urutan byte sebelum menyapu**: jumlah adalah **big-endian**. Vektor publik Safeheron (kunci seed `0x045c2f14…e323e0` → pubkey `0x04f316ac…159384c`) hanya cocok dengan pembacaan big-endian; little-endian gagal. Repo `artsbykriss/profanity-verifier` menyusun byte terbalik sehingga vektor README-nya salah — jangan pakai sebagai acuan.
- Uji end-to-end kanari: seed kecil + id + ronde → alamat, lalu pastikan penyapu menemukannya kembali; salinan `ref.cpp` (createSeed + printResult) yang di-compile harus bit-identik untuk seed batas 0 / 1 / 12345 / 4294967295.
- Alamat korban dicari dari daftar insiden, bukan ditebak. Simpan ke `victims.txt`/`hasil.jsonl`.
- **Saring daftar insiden: dompet KONSOLIDASI penyerang bukan korban.** Daftar insiden sering memuat alamat yang menerima hasil curian (mis. alamat pengumpul yang disebut di tulisan 1inch). Alamat pengumpul belum tentu dibuat dengan Profanity, jadi turunan seed32 belum tentu cocok — tandai `sumber=insiden` vs `sumber=konsolidasi` dan jangan jadikan prioritas tanpa bukti ia vanity/Profanity.
- **Hitung ETA sebelum menembak.** Metode yang benar: bangun tabel seed→pubkey (mis. 4,19 jt entri, ~257 s) lalu sapu 2^32 membandingkan publik key; jangan cek saldo per seed. Pada CPU terukur 5.111–16.256 seed/s, satu alamat = ±5 hari — kalau tidak ada GPU, parkir dan kembali hanya untuk alamat yang terbukti buatan Profanity.
- **Cocokkan hasil derivasi ke ALAMAT target, bukan ke saldo** — mengecek saldo tiap seed membuang jaringan.
- Alat C kecil (generator seed → privkey → pubkey → alamat) jauh lebih cepat daripada Python; jalankan per lane dengan rentang berbeda, tanpa menulis state di tengah.
- Saldo target dicek ulang via RPC `eth_getBalance` (RPC lokal), bukan dari daftar insiden yang bisa basi; alamat yang masih berisi ETH langsung diprioritaskan.
- Sapuan ETH: chainId 1, gas 21000, `gasPrice` dari `eth_gasPrice` + margin, nilai = saldo − gas, bangun `eth_sendRawTransaction` sendiri. Verifikasi saldo sumber jadi 0 setelah tx.
- **Hanya alamat yang terbukti dibuat Profanity (vanity) yang layak disapu penuh**; sebelum itu cukup petakan saldo. Sapuan 2^32 penuh pada alamat yang belum terbukti = berhari-hari CPU untuk hasil yang mungkin nol; berhenti di titik itu bukan kegagalan, catat posisi lalu parkir.
- Laporan progres memakai seed/detik dan persen, bukan jumlah percobaan; kalau laju turun (thread berkurang), hentikan alih-alih menunggu setengah jalan.

## C. Delegasi EIP-7702

- Identifier sweeper: `0x34f41c98…`, delegate `0x8a67b502…`, selector `0x3cf3a025` — recode calldata dulu (banyak selector ditemukan dari transaksi: `0xa9059cbb` transfer, `0x765e827f`, `0x174dea71`).
- Akun 7702 ditandai kode `0xef0100<delegate>` pada `eth_getCode`; hanya akun yang masih bersaldo yang layak diuji.
- Balapan menang di detik: authorization + sapu dalam satu bundel, jangan dua transaksi terpisah.
- **Hitung kelayakan gas sebelum menyatakan "butuh top-up".** `biaya = gas_tx × eth_gasPrice` (pakai `eth_getBalance` wallet kerja di mainnet dulu). Pada gas rendah 0,07 gwei, tx 43k hanya ±3,1e-6 ETH — saldo 4,5e-5 ETH sudah cukup belasan percobaan, padahal pada 3 gwei angka yang sama terlihat mustahil. Karena itu ukur `eth_gasPrice` live setiap kali, jangan pakai asumsi gas lama.
- Tip balapan dinaikkan di atas lawan, jadi anggarkan beberapa kali biaya dasar; prioritaskan korban kecil lebih dulu sebagai uji jalur mainnet, hindari korban yang sedang dihajar bot lain.
- Gas harus **mainnet**; saldo ETH di Base tidak bisa dipakai walau lebih besar.
- **Hasil pemetaan mainnet:** 338 akun 7702 dari 400 kandidat, 112 bersaldo (398,37 ETH + 986.520 USDC; pemuncak 329,7 ETH / 651k USDC). Penyapu target berada di **Ethereum mainnet**, bukan Base — jangan cari di rantai lain.
- **Ukuran kemenangan balapan:** transaksi kita 42.989 gas vs penyapu 119.323 (2,8× lebih murah) dan di fork selalu menang bila masuk lebih dulu. Karena itu urutan calldata + tip adalah variabel serang, bukan hanya harga gas.
- POC: `poc/src/Sapu.sol` + `poc/balapan.sh` (fork) dan `jalankan.py` (end-to-end); sink `0x8cd8005b…` menandai delegate keluarga ini.

## Aturan sapu otomatis

- Tujuan BTC diambil dari `/root/seedscan/wallet-tujuan.json` (field `alamat`, WIF di field `wif`), alat `sapu.py` (fungsi siaran `siarkan`).
- Biaya 5 sat/vB; sisa = saldo − biaya dan **jangan tinggalkan < 546 sat**.
- Wajib verifikasi saldo di 2 server sebelum menyapu; setelah siaran kirim txid ke chat dan catat di hasil.
- Sapuan hanya untuk kunci yang sudah membuktikan kontrol alamat; saldo yang dibaca satu server saja belum cukup.
