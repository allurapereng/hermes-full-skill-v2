# Gaya penyerahan ke operator ini

## Gaya penyerahan ke operator ini

- **Perintah datang sebagai PAKET berpoin — baca sampai habis, balas per poin, baru kerjakan.**
  Satu pesan bisa memuat beberapa permintaan berbeda (pindah tujuan notif, tambah data di pesan,
  aktifkan modul keamanan, auto-tandai wallet). Bentuk kegagalan yang berulang: pesan panjang
  diringkas jadi satu kata / disangka perintah lain, atau dijawab "tidak ada perintah baru" —
  padahal isinya jelas. Jawab dengan daftar pendek: tiap poin → **bisa / tidak + apa yang akan
  diubah**, lalu tunggu GAS. Kalau satu poin di antaranya belum bisa dikerjakan, katakan poin mana
  yang jalan dan mana yang tidak — jangan menahan semuanya karena satu poin.
- **Jelaskan mekanismenya dulu, lalu BERHENTI.** Setelah operator bertanya "jelasin dulu", jangan
  sentuh kode sampai ada perintah eksekusi eksplisit. Yang diminta dalam penjelasan: alur runtime
  langkah demi langkah, dari mana dia memantau, dan rancangan fitur dashboard.
- Pisahkan laporan jadi **fakta terverifikasi / asumsi / blocker**. Angka tanpa hasil terminal tidak dihitung.
- **Jangan melempar keputusan teknis kembali ke operator kalau itu bisa dijawab riset sendiri
  (router mana, RPC mana, library mana). Yang BOLEH ditanyakan hanya aturan main trading miliknya
  (ukuran posisi, jam keluar, stop-loss) dan hal yang cuma dia punya (token bot, API key, chat id).
- **Ditanya "kamu bisa trade sendiri, bebas mau beli/jual kapan, yang penting profit?" → AUDIT
  KESIAPAN dulu, jangan dijawab dari perasaan.** Periksa dan sebut satu per satu: (a) jalur EKSEKUSI
  benar-benar tersambung — cari modul beli/jual (`swap`/`sendTransaction`) lalu cari LAGI apakah
  orkestrator memanggilnya; pola berulang = modul trader lengkap tapi belum dipakai di jalur
  beli/jual, jadi "deteksi & filter siap" bukan "eksekusi siap"; (b) flag `dry`/live + saldo NYATA
  dari baris log, bukan asumsi; (c) modal yang harus diisi dan ke alamat mana. Sampaikan juga angka
  harapan dari backtest sendiri (winrate + PnL) dengan batas sampel yang jujur, larangan menjanjikan
  profit, dan rencana bertahap (fase ukur N tembakan → baru naikkan nominal). Karena operator memang
  MENYERAHKAN aturan mainnya, tetapkan angka sendiri (ukuran/tembakan, TP/SL/trailing, batas rugi
  harian) beserta alasan dari data — baru minta GAS; jangan balik menawarkan pilihan.
- **Diperintah "uji dulu pakai saldo uji / buktikan kamu bisa sekarang" → JANGAN menjawab "harus ada
  duit dulu", dan jangan mengklaim sudah bisa hanya dari bacaan kode.** Seluruh rantai eksekusi bisa
  dibuktikan NOL biaya: koin asli dari telinga → gerbang asli → quote asli → bangun tx pakai FUNGSI
  PRODUKSI → `simulateTransaction` (`sigVerify:false`, `replaceRecentBlockhash:true`). Ditolak
  `AccountNotFound` / saldo kurang = BUKTI transaksinya SAH; cuma dana yang belum ada. Satu batas yang
  wajib disebut jujur: pengisian nyata (fill) tidak bisa dibuktikan tanpa dana — jangan pernah
  mengklaim fill dari hasil simulasi. Sekalian periksa jalur swap/quote anti-limit: endpoint swap yang
  kena `429` di host tunggal akan menggagalkan tembakan pertama yang sudah lolos gerbang. Resep lengkap
  (resep RPC, daftar host Jupiter, format kunci berkas wallet, uji mesin keluar offline + pemetaan
  TP%→pengali, bentuk tabel bukti): `references/execution-proof-before-funding.md`.
- **Operator mau rekap angkanya DIPUSH ke chat, bukan cuma nongol di file log.** Format yang dia minta:
  jatah tembakan terpakai/total, menang dan kalah dipisah, winrate, PnL, dan modal awal → modal sekarang
  dalam persen, dikirim berkala, plus tombol matiin di pesannya sendiri. Resep + cara membuktikan
  intervalnya ada di `references/telegram-panel-notif-and-mcap-gate.md`.
  **Wajib termasuk rincian PER KOIN**, bukan cuma total: koin mana yang untung berapa dollar dan berapa
  persen, koin mana yang rugi berapa dollar dan berapa persen. Hitung dari riwayat posisi tertutup
  (`realized_sol - entry_sol` × harga SOL untuk dollar, dibagi `entry_sol` untuk persen), urutkan dari
  yang terbesar, batasi ~10 baris per sisi supaya pesannya tidak kepanjangan.
  **Angka headline dan daftar per koin WAJIB satu jendela.** Jebakan yang sudah menggigit: headline
  dibaca dari state penghitung (yang NOL saat tombol reset / ganti hari) sementara daftar per koin
  dibaca dari SELURUH riwayat posisi tertutup — hasilnya pesan bilang "10 tembakan, menang 8 kalah 2"
  tapi daftarnya 18 koin. Operator membacanya sebagai bug. Samakan: ambil hanya N posisi tertutup
  TERAKHIR dengan `N = state.trades` (urut `closed_at`, potong ekor), jadi jumlah baris daftar =
  jumlah tembakan. Uji tanpa pasar: hitung ulang dan bandingkan `len(untung)+len(rugi)` vs `trades`.
- **Jangan menguji jalur produksi di atas state produksi.** Jalankan kode aslinya dengan state sementara
  (path state dipisah) dan buktikan terkirim dari respons API (`ok` + `message_id`), lalu cocokkan lagi
  file state produksi dengan log transaksi asli — supaya hitungan operator tidak kemasukan trade palsu.
- Kalau operator menyebut nama domain/proyek dari ingatan, verifikasi dulu dengan DNS sebelum
  menyimpulkan proyeknya mati.

