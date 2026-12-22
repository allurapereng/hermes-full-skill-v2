# Detektor wallet FRESH (wallet sekali pakai / bot cuci koin)

Aturan operator: kalau pembeli **#1 atau #2** di koin layak-beli / pantauan adalah
wallet **BARU** yang **cuma beli koin itu saja** -> tandai BOT JAHAT + notif
Telegram.

**Disimpan atau tidak? TANYAKAN ke operator — jangan asumsi "otomatis masuk daftar".**
Bawaan yang berlaku sekarang: **JANGAN disimpan** ke daftar jahat otomatis
(`data/wallet-jahat-auto.json`), cukup ditandai di notif. Alasannya kelas data, bukan
selera: fresh itu kategori PALING BANYAK dan PALING RENDAH sinyalnya (umur 0-6 jam,
3-6 tx, 1 token) — sekali disimpan, dia menelan hampir seluruh isi daftar (kasus
nyata: 644 dari 857 entri = 75%) dan menenggelamkan sumber bernilai (pumpdump,
pembeli-awal koin jahat, scan-ca).
- Cek fresh TETAP hidup dan TETAP menggugurkan beli (fail-closed); yang dihapus cuma
  JALUR TULISNYA. Buktikan: `grep -c "<penanda-lama>" <file_orkestrator>` harus 0.
- Sebelum membuang kategori dari dataset: backup dulu, hitung pecahan per sumber
  sebelum/sesudah, lalu pastikan berkasnya **stabil** setelah beberapa menit hidup
  (bukti jalur tulis benar-benar mati, bukan cuma sekali tidak kepanggil).
- Deteksinya tetap diuji terpisah (`tools/uji_fresh.py`) supaya penghapusan
  penyimpanan tidak diam-diam ikut mematikan gerbangnya.

## Sinyal (2 syarat, keduanya wajib)
- **FRESH** = umur wallet `<= fresh_umur_jam` **ATAU** jumlah tx `<= fresh_maks_tx`.
- **SOLO**  = tidak pegang token lain: `mints` (mint unik yang dipegang, SPL +
  Token-2022) hanya berisi mint koin ini, atau kosong (sudah jual semua).

`FRESH and SOLO` -> jahat. Fungsi keputusan murni: `sniper/gates/fresh_wallet.py`
(`nilai()`), pembaca data: `sniper/chains/fresh.py` (`profil()`).

## Jebakan yang wajib diingat
- **Umur wallet hanya sahih kalau riwayatnya BELUM PENUH.** `getSignaturesForAddress`
  membalas dari yang terbaru; kalau halaman penuh (`jumlah_tx >= limit`), tx tertua di
  halaman itu baru berumur beberapa menit -> wallet aktif kelihatan "umur 0.0 jam".
  Karena itu `umur_jam` WAJIB di-set `None` saat riwayat penuh. Tanpa ini, tiap bot
  pump.fun (60 token, 11 tx terakhir menit ini) salah dilaporkan sebagai "baru".
- **Jumlah tx dibatasi limit** (`maks_tx + 1`), jadi artinya: `<= maks_tx` = sedikit,
  `== limit` = banyak. Jangan pakai `len(sig)` sebagai hitungan tx sebenarnya.
- **Gagal baca bukan bersih.** `profil()` balik `ok=False`; `nilai()` WAJIB balik
  `jahat=False` dengan alasan "gagal dibaca", bukan diam-diam dianggap aman.
- **Ambang menentukan siapa yang kena.** `maks_tx=10` terlalu ketat (wallet panenan
  tipikal punya 11+ tx sehingga lolos); `maks_tx=25` + `umur_jam=48` mulai menangkap
  kasus nyata. Angka ini di config, bukan di kode, supaya bisa disetel tanpa patch.
- **Cek lawan jenis filter lain**: wallet jahat "tukang rug yang sudah kabur" ketangkep
  lewat riwayat pembeli awal; wallet fresh ketangkep lewat umur/tx + kepemilikan token.
  Keduanya perlu, jangan hapus salah satu.

## Efisiensi (jangan bikin bot lambat)
- Daftar pembeli awal diambil SEKALI per koin dan dipakai bareng:
  `_pembeli_awal(mint)` (cache 1 jam) melayani cek pemegang-jahat dan cek fresh.
- Profil wallet: 1x `getSignaturesForAddress` + 2x `getTokenAccountsByOwner` per wallet,
  jadi ~3-6 panggilan per koin (sekitar 1-3 detik). Panaskan sejak koin masuk daftar
  tunggu mcap, bukan di detik putusan beli.
- Batasi jumlah koin yang diperiksa per sapu (`fresh_max_sapu`) supaya RPC gratis tidak
  kena 429.

## Uji
- Logika: `tools/uji_fresh.py` (10 kasus offline, termasuk riwayat penuh & batas umur).
- Nyata: `tools/bukti_fresh.py` (profil pembeli #1/#2 koin sungguhan; jalankan dengan
  angka dari `config/sniper.json`, bukan default, supaya verdictnya tidak menyesatkan).
