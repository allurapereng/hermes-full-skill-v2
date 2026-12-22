# Jawaban "mana yang lebih cepat" (terukur di VPS ini)

## Jawaban "mana yang lebih cepat" (terukur di VPS ini)
- **preflight (`simulateTransaction`) = 475 ms** -> `skip_preflight = 1` menghemat
  hampir setengah detik per transaksi. Ini penghematan terbesar.
- **CU dinamis: 191 ms vs 196 ms** (dengan vs tanpa) — praktis TIDAK ada
  bedanya, jadi biarkan ON (lebih aman terhadap batas CU).
- **KIRIM GANDA** (`kirim_ganda = 1`, `rpc_tambahan`): transaksi yang SAMA
  ditembakkan ke beberapa endpoint sekaligus, yang tercepat menang. Rantai
  menyaring duplikat berdasarkan tanda tangan, jadi tidak mungkin beli dua kali.
  Terukur: drpc 30 ms · mainnet-beta 54 ms · publicnode 84 ms · proksi pribadi
  8547 344 ms. Proksi 8547 dulu memakai `httpx.post()` baru tiap panggilan
  (jabat tangan TLS ulang) -> sekarang klien keep-alive bersama, panggilan baca
  turun dari 492 ms ke 334 ms.
- Jalur beli hangat: quote 79 ms + swap 119 ms + tanda tangan ~0 ms ≈ **198 ms**
  siap kirim.

### MENGAPA "BELI BISA, JUAL TIDAK BISA" (pelajaran uang asli — jangan diulang)
1. **`getTokenAccountsByOwner` TIDAK bisa dipakai sebagai sumber saldo.** Diuji di
   VPS ini: `api.mainnet-beta` menjawab benar tapi kena 429 kalau sering,
   `publicnode` menolak ("Indexed requests require a personal token"), `drpc`
   menolak di paket gratis, dan **proksi pribadi 8547 menjawab KOSONG TANPA
   GALAT**. Bot membaca "kosong" sebagai "saldo nol" -> `jual()` langsung
   berhenti dengan "tidak ada token untuk dijual" padahal tokennya ada.
   **Perbaikan: baca ATA langsung (`getAccountInfo`) untuk mint tertentu** —
   bukan metode berindeks, jadi proksi 8547 (cepat, lokal, koneksi hangat)
   sanggup menjawabnya. Indeks token hanya cadangan.
2. **"TIDAK TERBACA" != "NOL".** Semua fungsi baca mengembalikan bendera
   terbaca. Kalau tak terbaca: jangan menjual, jangan menghitung PnL, jangan
   menyimpulkan posisi kosong.
3. **HASIL TRANSAKSI DIBACA DARI DALAM TRANSAKSI ITU SENDIRI, bukan dari selisih
   saldo dompet.** `getTransaction` (`jsonParsed`) memberi `meta.preBalances`
   /`postBalances` (SOL dompet) dan `meta.pre/postTokenBalances` (unit token) —
   angka PASTI, tidak bisa basi. Selisih saldo sebelum/sesudah hanya CADANGAN:
   saldo "sebelum" yang basi pernah membuat jual RUGI 6,7% (biaya 0,050259 SOL,
   hasil jual 0,046912 SOL) tercatat **untung +82% (+$4,13)** di panel.
   Turunan aturan ini:
   - **Dasar untung/rugi = BIAYA NYATA saat masuk** (`usd_masuk` dari arus rantai),
     bukan `ukuran` yang diniatkan (slippage + pergerakan harga membuat keduanya
     beda) dan bukan `ukuran x pct` (taksiran).
   - **Persentase dari arus SOL** (`sol_keluar/sol_masuk - 1`), bukan dolar: bebas
     fluktuasi harga SOL, jadi angka lama tetap bermakna besok.
   - Simpan `usd_masuk`, `sol_masuk`, `sol_keluar` per posisi (ALTER + daftar
     `KOLOM` di `store.py`); baris lama dibetulkan dengan membaca ulang
     `sig_beli`/`sig_jual` mereka.
   - **Jebakan pembungkus: `dompet._rpc()` mengembalikan `result` LANGSUNG** (tanpa
     bungkus `jsonrpc`). Mencari `r["result"]` membuat pembacaan arus SELALU
     kosong tanpa galat — gejalanya persis "transaksi tidak ada".
4. **Setiap koin menahan sewa ATA ~0,00204 SOL (~$0,22).** Setelah jual habis,
   tutup ATA-nya (`tutup_ata()`, instruksi CloseAccount indeks 9) — untuk
   tembakan $4 itu 5% dari nilai tembakan.
5. **Jupiter: dua host + tahan 429.** `lite-api.jup.ag` bisa menjawab 429 terus
   sementara `api.jup.ag/swap/v1` menjawab 200 tanpa kunci. Satu host kena batas
   laju tidak boleh mematikan transaksi. Pantau nilai posisi dengan harga
   **Dexscreener** (gratis) supaya kuota Jupiter hanya dipakai untuk transaksi;
   quote Jupiter baru diminta saat benar-benar menjual.
6. **Aturan jual wajib tahan diri:** posisi tanpa `unit_raw` dilewati (token
   tidak ada di dompet), nilai `None` = tahan (bukan -100%), dan setelah jual
   GAGAL beri cooldown 6 detik supaya tidak menghajar kuota tiap 1,2 detik.

### "KOIN BAGUS TAPI TIDAK KEBELI" — PERIKSA URUTAN INI
1. **Proses PM2 masih memuat KODE LAMA.** Ini penyebab nomor satu. Patch di
   disk TIDAK berlaku sampai `pm2 restart <nama>`; CLI/uji manual memakai kode
   baru sementara bot yang jalan masih kode lama. Gejalanya halus: skala audit
   tidak cocok (`7/9` di log bot padahal panel menampilkan `x/10`) atau PnL
   jual tercatat "$0,00" walau transaksinya sukses. **Selalu** cek `pm2 jlist`
   (`pm_uptime`) setelah mem-patch, lalu restart proses yang terdampak.
2. **Koin dibuang gerbang sebelum sampai ke bot.** Gerbang umur identitas
   (X/domain > 3 bulan) menulis `sebab_gugur` dan `return` — tidak diaudit,
   tidak dikirim. Kalau panel tidak menampilkan alasan gugur, koin tampak
   "layak beli" padahal tidak pernah sampai. **Panel WAJIB menampilkan chip
   GUGUR + alasannya**, dan sediakan saklar untuk meloloskannya.
3. **Batas audit tidak mungkin dicapai.** Batas audit minimal harus
   dibandingkan dengan audit TERTINGGI yang benar-benar masuk — kalau batas 7
   sedangkan tertinggi yang masuk 6, bot tidak akan pernah menembak. Simpan
   audit tertinggi (`audit_maks`) dan tampilkan di kotak "kenapa tidak
   ditembak".
4. Detail kecil: `kendali.json` menyusun ulang berkas dari daftar kunci yang
   dikenal — **saklar baru harus ditambahkan di TIGA tempat** (BAWAAN, `muat()`,
   `simpan()`); kalau lupa di `simpan()`, nilainya hilang setiap disimpan dan
   pembacanya selalu melihat nilai lama.

### RULE YANG BERLAKU PADA ATURAN BELI/BUANG (bot tembak)
- **Audit >= batas = TEMBAK, tanpa veto syarat lain.** Syarat per-koin (LP, X,
  website, holder, DEX PAID) hanya berlaku kalau audit TIDAK terbaca. Dulu
  syarat diperiksa lebih dulu, sehingga satu kolom "data holder tak terbaca"
  membatalkan koin audit 8/10 — koin terkuat justru tidak pernah dibeli.
- Tier ukuran mengikuti audit: `audit >= audit_ukuran_maks` (bawaan 9) -> paling
  besar ($10), `audit >= audit_ukuran_besar` -> $ besar, `audit >= audit_min` ->
  $ kecil, di bawah `audit_min` -> dibuang.
- **Menambah tier ukuran WAJIB disertai menaikkan batas kerasnya.** Tier $10 untuk
  audit 9-10/10 tidak akan pernah terpakai kalau `maks_per_tembakan` masih $5 —
  penolakannya terjadi di UJUNG eksekusi (`_pengaman`), sesudah semua logika lolos,
  jadi di panel ia hanya tampak "koin bagus tapi tidak dibeli". Setelah mengubah
  tier: naikkan `maks_per_tembakan`/`modal_maks` (`server.py` memvalidasi
  `ukuran_wajib`/`ukuran_audit_tinggi`/`ukuran_audit_maks` terhadap batas itu) lalu
  uji `aturan.putuskan()` untuk 10/10, 9/10, 8/10, 7/10, 6/10 sekaligus.
- **Syarat NAIK — kolom isian manual di panel** (`naik_min_beli`, 0 = mati): koin
  harus sudah naik sekian persen sejak rilis baru boleh dibeli. Kenaikan TAK
  TERBACA -> JANGAN beli (tidak bisa dipastikan naik). Diperiksa SEBELUM cabang
  tier audit, jadi koin ber-audit tinggi pun tetap tidak dibeli kalau belum naik.
- **Gerbang utama = WAJIB punya akun X ATAU website** (aturan terbaru bos ku,
  MENGGANTIKAN gerbang terbuka lama). Koin tanpa keduanya tidak diaudit, tidak
  dikirim ke bot, dan **tidak disimpan/dicatat sama sekali** — `stat["gugur"] += 1`
  lalu `return`; JANGAN `simpan_koin_tenang(..., sebab_gugur=...)`, karena baris
  gugur menumpuk di basis data dan di daftar panel. Data koin gagal gerbang yang
  sudah tersimpan dibuang dengan satu DELETE (`WHERE lolos_g1=0 OR lolos_g1 IS NULL`).
  Jalur gugur lain yang setali: jaringan/kategori mati, koin terlalu tua, umur
  identitas > 3 bulan — semuanya cukup menaikkan penghitung lalu `return`.
- Saklar `identitas_tua` (umur X/domain > 3 bulan) HIDUP TERUS. Dengan saklar itu
  hidup, panggilan umur RDAP/X (1-3 detik per koin) DILEWATI total — bukan cuma
  diabaikan — jadi ini sekaligus penghemat waktu di jalur koin baru.
- Kalau panel menampilkan "audit tertinggi yang masuk X/10 - batas bot Y" dan
  X < Y, bot TIDAK AKAN PERNAH menembak: turunkan batasnya atau beri tahu user
  angkanya, jangan biarkan dia menebak.

