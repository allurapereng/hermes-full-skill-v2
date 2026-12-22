# Selalu aktif

## Selalu aktif

- **Kalau operator minta "jadi pembeli pertama", jujur dulu:** di launchpad model pump.fun, dev buy
  ada DI DALAM transaksi pembuatan token. Pembeli pertama mutlak tidak ada. Target realistis = pembeli
  pertama di luar dev, dan itu pun harus dilandasi bahwa gerbang verifikasi memakan 1–3 detik.
- **Ada trade-off yang tidak bisa dilawan gratis:** verifikasi berlapis vs kecepatan. Tawarkan tiga posisi
  (verifikasi dulu / beli cepat lalu verifikasi paralel / hibrida beli kecil) dan minta operator memilih
  menang yang mana — itu keputusan trading, bukan keputusan teknis.
- **RPC gratis ada batasnya.** Sebut sekali konsekuensinya, lalu tawarkan tier gratis dari penyedia
  (daftar tanpa bayar, kuota jauh lebih longgar) sebagai alternatif yang tetap nol biaya. Jangan menolak
  permintaan "gratisan" — kerjakan, tapi beri tahu konsekuensinya.
- **Tiap sumber koin harus gagal SENDIRI-SENDIRI.** Satu telinga kena blokir tidak boleh menghentikan
  telinga lain atau menyetop bot: bungkus dengan backoff, log alasannya, lanjut dari sumber yang masih
  hidup. Tanda sumber jatuh ke bot-checkpoint WAF (kelas Vercel): balasan `403` yang datang SANGAT cepat
  (~30 ms) disertai header `x-vercel-mitigated: challenge` / `x-vercel-challenge-token` — itu tembok WAF,
  BUKAN endpoint mati dan BUKAN bug kode. Bedakan dari `404`/`530` (route memang hilang) dan `403`
  berbadan JSON (penolakan aplikasi). Saat ketemu jenis WAF: jangan belanja sesi di jalan yang sama —
  pindah feed/jalur on-chain, dan laporkan ke operator sebagai BLOCKER lengkap dengan header buktinya.
- **Biaya ATA itu titipan.** Tiap token butuh akun token sendiri (rent ~0,00204 SOL) yang kembali hanya
  jika akunnya ditutup. Jadwalkan sweep akun token kosong, kalau tidak tiap trade menyangkutkan rent.
- **Token-2022 ≠ SPL Token.** Baca `baseTokenProgram` dan `transferTaxBps` dari feed launch; kalau
  programnya Token-2022, transfer tax-nya muncul di sisi beli DAN sisi jual — masukkan ke model biaya.
- **Panel tombol: notifikasi HARUS lewat pengirim terpisah dari menu.** Kalau notifikasi memakai fungsi
  kirim yang mencatat `msg_id`, refresh panel (biasanya 30 detikan) akan meng-edit pesan notif jadi menu
  — operator melihat "notif hilang" padahal pengiriman sukses. Pisahkan `notif()` (tidak menyentuh
  `msg_id`) dari `kirim()`.
- **Reset hitungan dari panel, bukan dari file.** Proses yang hidup memegang state di memori dan
  menimpa file yang baru direset; reset harus dieksekusi prosesnya sendiri (tombol) atau lewat
  stop → reset → start.
- **Info pemegang harus datang dari mana pun yang hidup, karena Jupiter belum punya data koin baru.**
  Pakai Jupiter kalau ada (`holderCount` + `topHoldersPercentage`), kalau kosong baca on-chain dengan
  `getProgramAccounts` (filter `memcmp` mint, `dataSlice` 8 byte di offset 64) — jalannya, sementara
  `getTokenLargestAccounts` DITOLAK semua RPC gratis. Dua detail yang menentukan benar/salahnya angka:
  query DUA program token (SPL klasik + Token-2022 untuk pump.fun) dan **buang akun kurva/pool beserta
  ATA-nya** supaya kurva bonding tidak dihitung sebagai pemegang terbesar. Resep + ambang 🟢🟡🔴 ada di
  `references/holder-info-onchain-and-notif-queue.md`.
- **Notifikasi adalah layar pantau manual operator: tidak boleh hilang, tidak boleh dihapus.**
  Pastikan tidak ada `deleteMessage` di kode (search_files, jangan asumsi) dan notif memakai pengirim yang tidak
  menyentuh `msg_id`. Alirkan notif lewat `asyncio.Queue` + SATU worker yang MENGULANG pesan saat kena
  `retry_after`, plus penghitung kirim/tunggu/gagal agar kegagalan senyap kelihatan.
  **Jeda/jatah kirim adalah trade-off yang harus disampaikan, bukan disetel diam-diam.** Bawaan aman =
  pacer token-bucket (mis. 12/menit) + buang notif basi; kalau operator menuntut "kirim seketa, tanpa
  jeda, tanpa limit", patuhi (pacer `0` = tanpa batas, TTL `0` = jangan pernah buang notif) SAMBIL
  menurunkan BERAT kiriman — dan sampaikan konsekuensinya: batas Telegram ada di server mereka, jadi
  yang menahan cuma platform, bukan setelan kita.
  **Bukti kirim wajib ada.** Baris log saat notif DIBUAT hanya menandai MASUK ANTREAN; tambahkan satu
  baris di jalur sukses (`[notif] TERKIRIM ke grup (total N) — <potongan teks>`) supaya "nyampe" bisa
  dibuktikan, dan jangan pernah mengklaim terkirim dari baris enqueue.
  **Pindah TUJUAN notif ke grup baru = `notif_chat_id` + restart, dan jalankan `getChat` DULU sebelum menulis**
  (bot wajib sudah jadi anggota; id grup biasa yang ditempel operator tanpa minus harus diberi `-`, kalau tidak
  `chat not found` dan notif hilang). Buktikan perpindahannya lewat JALUR PANEL (skrip uji yang membangun Panel
  asli dengan python milik bot), bukan `sendMessage` mentah — API mentah cuma membuktikan bot bisa posting.
  Resep 4 langkah + jebakan "panel cuma mendeteksi grup, tidak menulis config":
  `references/rh-pons-scan-dan-notif-dm.md` bagian 10b.
  **Klien HTTPS dipakai-ulang (keep-alive).** Membuat `httpx.AsyncClient` baru tiap kirim membayar
  handshake TLS ulang: terukur ~1,1 detik per notif dan koneksi PERTAMA sampai ~21 detik. Satu klien
  seumur proses menurunkannya ke ~0,16 detik.
  **Notif GAMBAR (`sendPhoto`) dimatikan sebagai saklar di choke point.** Foto membuat antrean berat dan
  memicu hukuman flood Telegram jauh lebih galak; taruh `if foto and not cfg.notif_gambar: foto = None`
  di KEPALA fungsi kirim (satu tempat) supaya pemanggil boleh tetap mengirim foto tapi yang keluar teks.
  **Ganti bot ID BotFather TIDAK menambah jatah.** Batas kirim dihitung per CHAT: bot baru ke grup yang
  sama memakai jatah grup yang sama (hanya mereset penalti flood yang menumpuk). Kapasitas bertambah hanya
  dengan chat BARU — channel, atau grup kedua dengan bot kedua. Sampaikan ini sebelum operator menempuh
  jalur ganti-bot, dan tawarkan opsi yang benar-benar menambah jatah.
- **Satu koin = SATU notif.** Operator membaca chat sebagai daftar koin, jadi varian kedua
  untuk koin yang sama (mis. "⚠️ INDIKASI RUG" berdiri sendiri di samping notif LAYAK BELI)
  dibaca sebagai duplikat dan minta dimatikan. Semua verdict (anti-rug, ✅/☠️ wallet jahat,
  DEV NGERI, 🔥 KUAT) dirangkai DI DALAM satu pesan per koin.
  **Mematikan varian = matikan KIRIM-nya saja, JANGAN pencatatannya.** `if not cfg.get(...):
  return {}` di awal fungsi membunuh rekor + pengisian metrik + jalur lain yang menumpang,
  tanpa error di log. Bentuk benar: tetap susun & simpan rekor, set flag kirim `False`,
  log `… TIDAK dinotif (cuma dicatat)`, lalu `return rec` sebelum pemanggilan kirim.
  Resep + cara verifikasinya (pasangan-log koin yang sama di jendela waktu sama):
  `references/rug-label-and-rejected-coin-visibility.md`.
- **Pesan HTML Telegram: satu `<` mentah membunuh SELURUH pesan.** Tanda "kurang dari" di dalam teks
  (`skor 73 < 80`) dibaca parser Telegram sebagai TAG KOSONG, lalu Telegram menolak pesannya UTUH —
  notifikasi hilang senyap di chat padahal log cuma menampilkan satu baris galat. Sanitasi di BATAS
  KIRIM: escape tiap `<` yang bukan awal tag sah, dan kalau Telegram tetap menolak kirim ULANG sebagai
  teks polos. Jangan menulis `<= 50` / `< 80` mentah di pesan HTML. Resep + jebakan regex-nya:
  `references/telegram-panel-notif-and-mcap-gate.md` bagian 8.
- **Melonggarkan gerbang = pisahkan "WAJIB ADA" dari "WAJIB SEGAR".** Gerbang umur yang memeriksa
  `handle`/`domain` hampir selalu menolak koin yang field-nya KOSONG (mis. `check_x` mengembalikan
  `ok: False, "tanpa akun X"`). Jadi perintah "akun X tidak wajib lagi" TIDAK selesai dengan mematikan
  gerbang umurnya saja: toggle itu cuma melewati pemeriksaan umur, sementara cek pemakaian-ulang tetap
  menolak koin tanpa X. Beri parameter `wajib` pada fungsi reuse dan pisahkan gerbang umur
  (`g1_enabled`) dari cek pemakaian-ulang (`g1_reuse`), supaya "boleh tidak ada" dan "kalau ada harus
  bersih" berlaku bersamaan. Jangan lupa flag khusus sumber (`sf_skip_x` + `sf_domain_wajib`) yang
  bisa membuat satu launchpad berperilaku beda — paksakan aturan baru ke semua sumber secara eksplisit.
  Resep lengkap + 3 jebakannya: `references/loosening-entry-gates-and-scan-list.md`.
  **Kalau operator minta gerbang global dinyalakan LAGI, pengecualian per-sumber harus dibuat
  sadar-sumber** (`wajib = flag_global AND NOT dilangkahi`). Tanpa itu pengecualian lama mati SENYAP —
  tanpa error, tanpa log, hasilnya cuma berubah. Cara mempertahankan dua-duanya:
  `references/per-source-gates-stonkfun.md` bagian 7.
- **Notifikasi pantauan dan jalur beli harus bisa DIPISAH.** Operator sering minta "semua koin lolos
  filter tetap muncul di chat walau skornya jelek" sambil TETAP tidak mau koin jelek kebeli. Penyaring
  skor di baris paling atas fungsi rute mematikan permintaan itu (koin jelek hilang tanpa notif).
  Pindahkan penyaring skor ke SETELAH data mahal (holder/mcap/liq) terkumpul, lalu keluarkan lewat
  cabang sendiri: simpan ke daftar scan + kirim notif lengkap + `return` — sebelum `queue.push` dan
  sebelum masuk daftar tunggu, sehingga jalur beli tidak mungkin tersentuh. Perbarui baris banner boot
 supaya aturan baru terbaca (mis. `umur X [OFF — X GAK WAJIB] · WEBSITE<= 20h [WAJIB]`).
 - **GERBANG NOTIF dan GERBANG BELI itu DUA BARANG — jangan disimpulkan saling mewarisi.**
 Gerbang notif (kartu LAYAK BELI ke grup/DM) = web + X belum pernah dipakai CA lain + umur
 `layak_domain_maks_hari` / `layak_x_maks_hari` (bawaan 60 hari = 2 bulan) — NOL hubungan dengan
 liq/skor/modal. Gerbang beli (`min_liq_usd` + syarat 1-6) hidup di berkas lain dan cuma berlaku
 di jalur beli. Kelas kesalahan yang sudah menggigit: operator menaikkan ambang BELI, lalu melapor
 "grup tele sepi" — jawaban yang benar adalah **menghitung siapa yang menyaring**, bukan menyentuh
 gerbang notif. Diagnosa "sepi ≠ mati" 6 langkah (status proses → heartbeat per telinga → histogram
 `TERKIRIM` per jam → hitungan `kena batas Telegram` → sebaran alasan gugur koin terakhir → uji
 `getChat`+`sendMessage` langsung) ada di `references/layak-beli-scan-and-group-notif.md` bagian 1.
 - **Alat rekap/laporan WAJIB membaca angka yang bisa disetel DARI CONFIG, bukan menyalinnya ke teks.**
 Rekap yang menulis `modal $10 dari $100` secara hardcode berbohong begitu modal diubah jadi $20/$150 —
 operator membacanya sebagai setelan tidak berlaku. Baca `modal_usd`/modal total/ambang dari config
 saat skrip jalan, dan pastikan juga **label/banner** diturunkan dari config. Cetak satu baris
 "setelan efektif" (modal · batas · jendela · tujuan notif) di awal rekap supaya bisa dibandingkan
 dengan yang diminta.
- **Gerbang LEVEL ($ mcap) beda barang dengan gerbang KENAIKAN (%).** Operator sering bilang
  "jangan nunggu $6k, beli kalau udah hijau 3%" — itu artinya ambang level DIGANTI ambang kenaikan.
  Implementasi yang benar: simpan mcap koin **saat PERTAMA kelihatan** sebagai ACUAN per-token dan
  beli saat `mcap/acuan - 1 >= ambang` TERPENUHI DI DALAM JENDELA PANTAU (mis. ≤50 detik). Acuan WAJIB duduk di
  wadah yang **TIDAK ikut terhapus saat koin lolos ke antrean beli** (Jebakan 3 di
  `references/entry-gate-floor-rise-and-liquidity.md`) — kalau acuan numpang di entri daftar-tunggu
  yang di-pop saat lolos, tahap revalidasi tepat sebelum beli membaca acuan $0 dan **justru
  membatalkan setiap koin yang baru saja lolos**.
  **Acuan = HARGA AWAL (sampel pertama), bukan titik terendah.** Ini spesifikasi operator, dinyatakan
  eksplisit: "dari harga awal", dan kenaikannya wajib kejadian sebelum jendela tutup — lewat jendela,
  koin dibuang walau nanti melonjak +10%. Konsekuensi yang dia mau: koin yang sudah rontok lalu naik
  ~3% dari DASARNYA **tidak boleh kebeli**; hanya koin yang benar-benar naik dari harga saat bot
  melihatnya yang lolos. Jebakan yang sudah menggigit: implementasi lama menulis ulang "acuan" jadi
  mcap TERENDAH tiap putaran (`mcap_min`) sehingga aturannya diam-diam jauh lebih longgar (beli setelah
  dump) — kelihatan benar di sekilas baca, jadi PERIKSA DUA TITIK: putaran pantau DAN revalidasi tepat
  sebelum beli. Verifikasi semantiknya dengan uji deterministik offline (tak perlu nunggu kejadian live):
  suntik deret harga buatan ke fungsi keputusan dan cetak putusannya per detik — acuan harus terkunci di
  sampel pertama, +3% di detik 14 = BELI, dan +10% di detik 60 = DIBUANG.
  Perbandingan dua aturan + penurunan rumusnya ada di `references/entry-gate-floor-rise-and-liquidity.md`.
  Dua jebakan yang sudah
  terbukti menggigit: (a) **satuan campur** — kenaikan itu PERSEN (3.0) sementara config ditulis
  FRAKSI (0.03), jadi `3.0 >= 0.03` selalu benar dan bot beli di +1%; normalisasi dulu (bagi 100).
  (b) **gerbang lain yang syaratnya menempel ke ambang level jadi MATI SENDIRI** begitu level diset 0
  — contoh nyata: "buang kalau jatuh 50% dari puncak DAN mcap < $amb" berhenti jalan total saat
  `amb=0`; lepas gantungnya dari ambang level. Uji ambangnya di angka kritis (2,9% vs 3,0%) sebelum
  melapor.
- **Aturan beli yang MUSTAHIL dipenuhi koin detik-0 = kelas kegagalan senyap; UKUR sebarannya lalu laporkan.**
  Dua angka nyata dari lapangan: `skor` koin baru **0 di 429/429 koin** (skor garpu baru terisi setelah
  koin matang) dan `liq` kebaca **0 di 78% koin** (di pump.fun likuiditas gaya DEX baru ada setelah
  GRADUATE; sebelum itu yang nyata cuma SOL di kurva bonding). Artinya aturan "skor > 70" dan
  "liq > $2.000" praktis tidak bisa benar untuk koin yang baru muncul — bot tampak sehat (telinga hidup,
  putusan 0,14-8,3 detik, nol error) tapi TIDAK PERNAH menembak. Yang benar: (1) hitung sebaran skor/liq
  dari data koin yang ditolak, (2) normalisasi `liq_efektif = max(liq_api, SOL_di_kurva x harga_SOL)`
  (angka SOL di kurva sudah dihitung gerbang anti-rug), (3) laporkan + tunggu GAS sebelum melonggarkan
  aturan trading milik operator. Lengkap dengan gerbang awal di depan pipeline, mode PANTAU untuk koin
  setengah matang (kelas MATANG / TRANSIEN / VETO KERAS), jebakan `return bool(rinci)`, plus
  **uji tembak berbayar-terbatas** (pagar modal menghitung posisi TERBUKA saja, alat rekap progres
  yang membaca modal dari config, ukuran posisi terekam saat beli), **daftar syarat yang ditulis
  ulang → tiap aturan jadi saklan eksplisit + label menampilkan ambang EFEKTIF**, **tujuan notif
  per-fitur dengan pengirim terpisah** (log sukses wajib menyebut GRUP/DM + id; skrip uji ikut
  config, bukan chat id hardcode), dan cara membaca hasil uji (jendela waktu keluar vs `puncak`
  per posisi):
  - `references/scanner-stonkfun-tanpa-x.md` — scanner per-sumber tanpa X (saklar `tanpa_x` + `awal.khusus` + `layak_khusus`): 3 titik patch (awal/layak_beli/sim-syarat), uji A/B koin nyata (`StonkfunEar._uri_onchain`), jebakan patch-guard ganda.

- **Lantai likuiditas = saringan kualitas daftar layak-beli, dan wajib SERAGAM antar sumber.**
  Satu launchpad cuma kasih "SOL masuk kurva" (kalikan harga SOL), launchpad lain kasih angka USD
  langsung (Jupiter `liquidity`). Normalisasi lewat SATU helper supaya ambangnya sebanding, dan
  likuiditas yang tak terbaca = TAHAN (fail-closed), bukan lolos. Pasang di DUA jalur: putaran
  pantau DAN revalidasi tepat sebelum beli. Bukti log yang benar:
  `acuan $3.345 · liq $51 — likuiditas $51 < $1.000 — belum layak`.
- **Aturan jual dibaca LIVE tiap siklus, bukan disnapshot saat entry.** Konsekuensinya: mengubah
  SL/TP di config langsung berlaku ke posisi yang SEDANG TERBUKA, bukan cuma yang baru. Sampaikan
  ini saat mengubah aturan keluar, plus implikasi angkanya (SL −50% pada $10/tembakan = nanggung
  $5, jadi rem rugi harian kepentok lebih cepat daripada saat SL −30%).
- **Cetak konfigurasi gerbang yang EFEKTIF saat boot.** Satu baris ringkas berisi umur X, umur
  domain, reuse, batas koin dev, dan status anti-rug HIDUP/MATI. Tanpa itu, laporan "sudah gue
  matikan/nyalakan" cuma klaim — dan operator memang menagih buktinya.
- **Mematikan gerbang = buat dia mem-return LOLOS, jangan hapus pemanggilannya.** Gerbang yang
  dimatikan tetap harus mengisi entri hasilnya dengan `ok: true` supaya bentuk pipeline, statistik,
  dan tampilan panel tidak berubah dan tidak ada percabangan kode baru yang harus diuji.
- **Buktikan toggle gerbang benar-benar berlaku — 4 lapis, jangan kurang:**
  1. baca file config-nya;
  2. panggil **loader yang sama dengan yang dipakai bot** (mis. `load_cfg()`) dan cetak nilai
     efektifnya — file bisa benar sementara merge default di kode menimpanya;
  3. hitung baris log pola gerbang itu **SESUDAH timestamp boot terakhir**;
  4. **uji ujung-ke-ujung sampai ada posisi yang benar-benar kebuka.** Gerbang mem-return `beli`
     BUKAN berarti beli terjadi: antrean → revalidasi → eksekusi masih bisa membatalkan.
     Tanda tangan kegagalan yang wajib dicari: pasangan baris `[BELI]` lalu `[BATAL-BELI]` dengan
     alasan tidak masuk akal (mis. "kenaikan +0.0% dari acuan $0"), atau lolos-antrean menumpuk
     tanpa satu pun posisi terbuka. Uji unit gerbangnya sendiri tidak pernah bisa menangkap kelas
     bug ini.
  5. **pastikan KODE membaca KUNCI yang kamu tulis di config.** Dua jebakan senyap yang bikin
     "sudah gue set" jadi bohong, dua-duanya tanpa error dan tanpa jejak di log:
     (a) **ejaan kunci beda satu huruf** — config menulis `notif_maks_per_menit`, kode membaca
     `notif_maks_per_minit`; kode tidak pernah menemukan kuncinya lalu SELAMANYA memakai default
     bawaan. Cari ejaan kunci PERSIS di kode dengan `search_files` sebelum melapor, dan terima SEMUA ejaan yang beredar
     (cari lewat daftar kandidat kunci) supaya config lama tidak mati.
     (b) **`cfg.get("k") or <default>` MENELAN nilai 0/False yang sah** — 0 dimaksudkan "tanpa
     batas"/"mati", tapi `0 or 12` = 12, jadi setelan pelonggaran tidak pernah berlaku. Pakai
     pemeriksaan `is None` eksplisit dan hormati 0/negatif sebagai "tanpa batas".
     **Berlaku juga untuk parser AMBANG angka, bukan cuma saklar on/off:**
     `float(cfg.get("min_liq_usd") or 2000)` mengembalikan 2000 saat operator minta likuiditas
     bebas (0), jadi pelonggaran tidak pernah berlaku walau log tampak normal. Sisir SEMUA pola
     `or <angka>` di parser aturan/ambang (bukan cuma berkas setelan notif) dan uji nilai 0 sebagai
     kasus uji tersendiri — kelas jebakan yang sama bisa menggigit dua kali di berkas berbeda.
     Verifikasi cepat: bangun objek panel/orkestrator ASLI dengan config asli + orkestrator palsu
     yang cuma punya `.cfg`, lalu cetak nilai efektifnya (`batas laju`, `gambar aktif`, TTL) — bukan
     membaca filenya. Harness siap pakai: `scripts/uji_notif_nyala.py`.
  WHY: baris log sebelum boot terakhir datang dari proses LAMA dan tidak membuktikan apa pun —
  mudah salah menyimpulkan "toggle tidak bekerja" padahal prosesnya cuma belum restart, atau
  sebaliknya mengklaim sukses padahal yang jalan masih proses lama.
  Tanda kelas yang sama: satu baris banner boot tampil KOSONG di log (cuma `timestamp:` tanpa isi)
  sementara baris lain di blok yang sama normal. Itu proses lama / berkas sudah berubah setelah
  start — bukan bug kode. Cara memastikan dalam satu langkah: panggil fungsi banner-nya langsung
  dengan `self.log` palsu (kumpulkan ke list) dan cetak isinya; kalau di situ isinya BENAR, cukup
  restart dan baca ulang barisnya.
- **Angka stop-loss/TP itu PEMICU, bukan harga eksekusi.** Jual terjadi saat pemantau posisi giliran
  berjalan, jadi dump cepat bisa keluar JAUH di bawah ambang (terukur −59% pada SL −30% dalam 5 detik),
  sementara gerakan pelan keluar hampir pas di ambang. Sisi TP sama: TP1 kepencet di +101% untuk ambang
  +100%, dan sisanya masih sempat lanjut ke +148% sebelum jendela tutup. Jangan janjikan eksekusi tepat
  di angka, dan jangan menyebut SL ketat sebagai pelindung dari dump sekejap.
- **Gerbang skor tidak pernah menjamin profit.** Sampaikan sebagai peningkatan kualitas keputusan,
  bukan janji cuan.
- **Menambah SUMBER/JARINGAN baru ke scanner itu 3 hal, bukan cuma "tambah telinga".**
  (a) Koin dari chain LAIN **tidak boleh masuk antrean beli** mesin lama — ada DUA tempat dorong ke
  antrean: jalur langsung (`_rute_mcap`) dan jalur naik-dari-acuan (`_worker_mcap`). Pagar yang
  dipasang di satu tempat saja tetap bocor, dan bot bakal coba membeli token `0x…` pakai mesin
  Solana. Buktikan: `grep "ANTREAN BELI" log | grep -c <chain baru>` harus 0.
  (b) Gerbang yang KHAS satu chain (riwayat dev on-chain, mint/freeze authority) harus DILEWATI
  dengan `ok: true` + alasannya dicatat untuk chain lain — jangan dihapus dari pipeline, biar bentuk
  verdict/statistik/panel tidak berubah.
  (c) Kalau sumbernya membawa metadatanya sendiri (bukan `uri` gaya pump.fun), gerbang metadata harus
  membacanya dari `raw` dan `g0.ok` jangan menuntut `uri` terisi — kalau tidak, SEMUA koin sumber itu
  gugur di gerbang nol.
  (d) **Matikan sumber LAMA yang menutupi jaringan yang sama.** Satu jaringan bisa punya
  beberapa telinga sekaligus (`pons_enabled`, `rh_lebar_enabled`, `gecko_jaringan`, ear
  khusus jaringan); kalau dua hidup bareng, tiap koin dinotifkan DUA kali dan operator
  membacanya sebagai bot spam. Sisir SEMUA kunci `*_enabled` + `gecko_jaringan` di config
  sekali, jangan cuma ear yang kelihatan di log.
  Hasil yang benar = gerbang SAMA PERSIS, hasil nyampe chat, panel tidak disentuh. Resep + jebakan
  sosial/tanggalnya: `references/pons-v2-robinhood-ear.md`.
- **Tanggal ISO dari RDAP bisa berdesimal detik 1 digit (`…:56.0Z`) dan Python 3.10 MENOLAKNYA.**
  Akibatnya gerbang umur domain menolak domain BARU — padahal domain baru justru paling lolos syarat
  umur — dengan alasan "tanggal aneh". Normalisasi fraksi ke 6 digit sebelum `fromisoformat`.
  Jebakan kelas ini senyap dan menyerang semua sumber sekaligus: uji parser umur pakai sampel NYATA
  dari lapangan (termasuk format aneh), jangan cuma contoh ideal.
- **AUDIT DULU sebelum menulis kode: fitur yang diminta sering SUDAH ADA tapi dimatikan flag.**
  Untuk permintaan berbentuk "tampilkan X di chat" / "kirim rekap tiap N menit", `grep` kata kuncinya
  dulu di paket sniper (nama worker, nama fungsi perender, penggalan teks pesan, label tombol) DAN
  baca flag pengaktifnya di config. Bentuk kejadian yang berulang: rekap berkala sudah lengkap
  (worker + perender + interval sudah benar) tapi satu flag di config `false` membuatnya hanya masuk
  file log dan tidak pernah sampai ke chat — permintaan operator terdengar seperti fitur baru,
  padahal pekerjaannya tinggal menyalakan flag + merapikan label. Turunannya: **baris rekap di log
  BUKAN bukti terkirim ke chat.**
- **Label di panel/pesan jangan menuliskan angka atau nama yang bisa berubah.** Label section
  ("━━ LAPORAN 2 MENIT ━━") yang di-hardcode langsung berbohong begitu intervalnya diset 3 menit,
  dan operator menyimpulkan setelannya tidak bekerja. Turunkan label dari config
  (`int(cfg['report_sec']/60)`), begitu juga label tombol nyala/mati.
- **Tiap koin yang ditampilkan WAJIB membawa tombol deep-link ke explorer pihak ketiga.**
  Pasangan yang diminta operator ini: GMGN AI + FOMO App. Pola URL (TERVERIFIKASI dari source
  extension yang mengintegrasikan kedua situs, bukan tebakan):
  `https://gmgn.ai/<sol|robinhood>/token/<CA>` dan
  `https://fomo.family/tokens/<solana|robinhood>/<CA>` — keduanya mendukung Robinhood Chain.
  Satu helper per chain, dipakai orkestrator DAN perender panel (inline keyboard), supaya tidak ada
  dua pola beredar; pasang di SEMUA tempat koin muncul (notif scan, notif lolos, daftar tunggu mcap,
  alarm manual, daftar scan di panel). **Cara menemukan pola deep-link dapp yang bundle SPA-nya
  diminifikasi:** baca content script extension browser pihak ketiga yang mengintegrasikan situs itu
  (JS-nya wajib tahu URL token-nya, jadi terbaca apa adanya) — jauh lebih cepat dan akurat daripada
  membongkar chunk minified.
- **Alarm "sinyal beli manual" = koin DI LUAR rekomendasi beli.** Koin yang skornya di bawah ambang
  boleh dipantau jendela pendek (mis. 120 detik); kalau naik kuat dari HARGA AWAL RILIS (mis. >30%
  DAN mcap melewati ambang yang LEBIH TINGGI, mis. $7k) → kirim alarm + harga terbaru sebagai sinyal
  tembak manual. Dua syarat wajib barengan, acuannya tetap sampel PERTAMA (bukan titik terendah),
  dan alarm TIDAK boleh mendorong koin itu ke antrean beli bot — tulis eksplisit di pesannya bahwa
  bot tidak membelinya.
- **Koin yang DIBUANG di jendela tunggu tetap dipantau** (perintah lazim: "yang dibuang tadi tetap
  dipantau"). Jangan bikin worker baru — tumpangi worker pemantau/alarm yang SUDAH ada: tambahkan
  (1) jendela per-koin dari config (`buang_pantau_sec`), (2) acuan pakai ACUAN BELI yang sama supaya
  persennya konsisten dengan jalur beli, (3) flag asal di data pantau agar pesan alarm bisa bilang
  "koin ini tadinya DIBUANG karena jendela tunggu habis". Ambangnya tetap dua syarat barengan
  (mcap ≥ ambang tinggi DAN hijau ≥ ambang %), bot TETAP tidak beli. Bukti live yang dicari di log:
  `[PANTAU-BUANG] <SYM> dibuang dari jendela mcap — tetap dipantau 180s · alarm kalau mcap >= $7,000
  & naik >= 30%`.

- **Operator bilang "winrate gue turun / kenapa kalah terus" → BACKTEST dulu, jangan nebak.**
  Sumber data masuk satu-satunya: baris `[MCAP-LOLOS] <SYM> NAIK +x% dari acuan $A → $B · liq $L (Ns)`
  (itu mcap & liq SAAT BELI). Pasangkan dengan riwayat posisi tertutup, lalu petakan tiap koin:
  puncak dari `peak_ratio`, hasil dari `realized_sol/entry_sol`. **`puncak = 0.0%` = posisi tak pernah
  hijau sedetik pun = bot beli pas di puncak lonjakan; kelas ini 100% rugi** (bukti: 8/21 koin, semua
  −19% s/d −57%). Tabel before/after beberapa ambang sekaligus (tembak/menang/winrate/total PnL) +
  "harapan per koin" = `winrate*rata_menang - (1-winrate)*rata_kalah` — dengan rata menang +50% & kalah
  −27%, winrate 33% = −1.8%/koin sementara 50% = +5%/koin. Sampaikan JUJUR batas sampel: dari 21 koin
  tidak ada aturan yang bisa menjamin >80%; yang bisa dibuktikan = naik dari 33% ke 50-62% sambil
  membalik PnL dari −188% ke +86%. Resep + checklist anti-salah-tuduh ada di
  `references/winrate-backtest-and-ear-health.md`.
  **"Koin mana yang cocok gue beli / berapa lama ditahan" itu kelas yang SAMA** — jawab dengan
  backtest jendela dari kurva yang sudah terekam, bukan perasaan; dan berani menjawab "tidak ada
  yang cocok" kalau datanya begitu (resep tabel multi-jendela + bentuk verdict:
  `references/analisa-koin-layak-beli-temuan.md` bagian "Jendela TAHAN").
- **Lantai mcap saja bocor — koin gemuk masuk lewat atas.** Kasus nyata: koin `mcap $73,973 ·
  liq $69,029` kebeli (kelas aset beda untuk strategi scalp, puncak 0%, rugi). Tambah `max_mcap_usd`
  sebagai PAGAR ATAS di tiga titik: `_putusan_mcap`, pengecekan `cukup` di jalur rute awal, dan
  revalidasi tepat sebelum beli — plus tampilkan rentangnya di banner boot (`mcap $7,000-$30,000`).
  Sebelum menuduh gerbang lama BUG, cocokkan JAM BELI vs JAM PATCH (patcher menyimpan backup
  `...-pre-<nama-fitur>`) — beli di bawah lantai yang terjadi SEBELUM filter dipasang bukan bug.
- **Telinga "diam" bukan berarti "mati" — PROBE dulu, dan cap backoff-nya pendek.** `HTTP 413` dari
  RPC publik Solana itu tolakan SESAAAT (probe ulang 22s langsung dapat ~35 log `CreateV2`), bukan
  endpoint mati. Cap backoff 30s bikin satu 413 menelan 85 menit tanpa koin dari sumber itu; turunkan
  cap ke ≤8s. Sebelum menyusun daftar fallback, probe beberapa endpoint bersamaan (hitungan pesan
  `CreateV2` per ~22s): `api.mainnet-beta` hidup, `solana-rpc.publicnode.com` JUGA hidup (~4 koin/22s),
  extrnode/ankr/rpcpool/drpc gagal. Diagnosa wajib: jam entri TERAKHIR per `sumber` di daftar scan vs
  jam rentetan posisi kalah.
- **"Masukan wallet ini ke daftar wallet jahat" itu prosedur 4 langkah, bukan menempel ke JSON.**
  (1) SAHKAN alamat dulu — decode base58, alamat Solana yang benar = 32 byte; alamat salah ketik
  gagal SENYAP (filter jalan tapi tidak pernah cocok); (2) append ke daftar manual di config +
  backup dulu, idempoten (lewati kalau sudah ada); (3) **RESTART** — daftar dibaca sekali saat boot,
  jadi menulis file saja tidak mengubah proses yang sedang jalan; (4) buktikan lewat banner
  `FILTER JAHAT : N wallet jahat dipantau` dan laporkan PECAHANNYA (manual · otomatis · total) +
  nomor urut entri baru. Prosedur lengkap: bagian "Tambah wallet manual" di
  `references/wallet-blacklist-filter.md`.
- **Daftar otomatis itu data volume: kategori PALING BANYAK dan PALING RENDAH sinyalnya JANGAN disimpan.**
  Aturan yang berlaku sekarang: wallet FRESH cuma **ditandai di notif**, TIDAK ditulis ke
  `data/wallet-jahat-auto.json` — deteksi + fail-closed-nya tetap hidup, yang dihapus cuma jalur
  tulisnya. WHY: sekali disimpan, fresh menelan hampir seluruh isi daftar (terukur 644 dari 857
  entri = 75%) dan menenggelamkan sumber bernilai (pumpdump, pembeli-awal koin jahat, scan-ca).
  Saat membuang sebuah kategori dari dataset: backup dulu, laporkan pecahan per sumber sebelum/sesudah,
  `grep -c "<penanda-lama>" <file_orkestrator>` harus **0** (jalur tulis benar-benar hilang), lalu
  pastikan berkasnya **tidak nambah lagi** setelah beberapa menit hidup — dan tetap jalankan uji
  detektornya supaya penghapusan penyimpanan tidak diam-diam mematikan gerbangnya.
- **Tool "scan CA → daftar jahat" dari panel: TOMBOL di DM admin, dan CA-nya WAJIB dicegat SEBELUM
  jalur beli-manual.** Empat bagian: tombol menu (DM, bukan grup) menyalakan mode berbatas waktu (10
  menit) → teks berikutnya yang memuat pola CA base58 diperlakukan sebagai target scan → ambil PEMBELI
  #1 & #2 lewat fungsi yang SAMA dengan gerbang (`_pembeli_awal`, jadi cache/kunci per-koin kepakai) →
  tulis ke daftar otomatis sumber `scan-ca` + `set_daftar()` supaya gerbang langsung memakai daftar baru
  TANPA restart. Balasan harus memisahkan **BARU masuk** vs **sudah ada di list** + total daftar.
  Dua jebakan yang terbukti menggigit:
  (a) **id tombol bisa ketelan cabang prefix yang sudah ada** — `elif d.startswith("scan")` yang dicek
  lebih dulu menelan `"scanca"`, jadi yang jalan menu SCAN KOIN dan mode CA tak pernah nyala (tombol
  seperti mati). Pakai id yang tidak berawalan kata cabang lain, dan UJI dengan benar-benar mendispatch
  id itu — bukan membaca kode.
  (b) **urutan pencegatan** — panel lazim membaca "teks berisi CA" sebagai perintah BELI, jadi kalau
  scan tidak dicegat lebih dulu, CA yang mau dipindai malah DIBELI. Buktikan dengan jebakan di harness
  (`p.beli_paksa` melempar AssertionError) supaya kesalahan urutan ketahuan tanpa duit keluar.
  Harness (panel ASLI + orkestrator palsu `.cfg`/`.jahat`/`_pembeli_awal`, id tombol dibaca DARI sumber
  menu, entri uji dihapus lagi) + jebakan pembersihan: `references/panel-tombol-scan-ca-ke-list-jahat.md`.
- **Operator minta notif GRUP "selengkap panel DM" → SATU fungsi blok bersama, JANGAN tulis dua kali.**
  Blok data (mis. `━━ SYARAT BOT ━━`: website, akun X, audit, PUTUSAN BOT) dirender oleh SATU fungsi
  di modul analisa (`blok_syarat(info, v, judul="…")`) yang dipanggil DARI DUA TEMPAT: panel DM dan
  perender notif grup. Menyalin blok ke dua tempat menjamin keduanya bercabang — begitu syaratnya
  berubah, DM sudah benar sementara grup masih versi lama, TANPA error dan tanpa jejak di log.
  - Chain lain dibuat fungsi SENDIRI yang memakai SUMBER khas chain itu (probe-situs untuk umur domain,
    fxtwitter untuk umur/follower X, anti-rug chain itu sebagai pengganti audit mint/freeze) — jangan
    paksakan blok Solana ke notif EVM.
  - Probe scanner yang cuma mengembalikan `{status, handle, http, website, bio, sumber}` TIDAK punya
    umur/follower: ambil dari fxtwitter, dan cache per-handle (~1 jam) supaya tiap notif tidak menambah
    satu panggilan jaringan yang bikin notif grup telat.
  - Impor blok di perender notif dibungkus `try/except` + baris ringkas CADANGAN: impor gagal tidak
    boleh menghasilkan notif kosong.
  - Nyatakan ke operator bahwa ini TAMPILAN saja — gerbang beli dan filter tidak disentuh.
  Resep + bentuk render + cara mengujinya tanpa mengirim ke grup: `references/layak-beli-scan-and-group-notif.md` bagian 9.
- **Hasil analisa manual yang bersifat EPHEMERAL: muncul DULU, dihapus BELAKANGAN — dan yang dihapus cuma hasilnya.**
  Perintah lazimnya "hapus setelah 3 menit", bukan langsung — jadi jadwalkan penghapusan, jangan hapus
  di tempat. Kumpulkan `message_id` tiap pesan hasil, ambil durasinya dari config (`larp_hapus_detik`,
  `0` = permanen), lalu `asyncio.create_task(hapus(ids, detik))` lewat `deleteMessage`.
  Jebakan yang wajib dijaga: fungsi kirim menulis `self.msg_id` yang dipakai refresh menu — mengirim
  hasil analisa lewat jalur itu bikin menu panel meng-EDIT pesan hasil. SIMPAN-BALIKIN `msg_id` lama
  sesudah kirim. Uji auto-hapus dengan analisa yang dipalsukan (jangan bakar LLM/jaringan) tapi
  `deleteMessage` ASLI, lalu cetak `ok` + jumlah pesan terhapus.
  Aturan "notifikasi tidak boleh dihapus" tetap berlaku untuk NOTIFIKASI KOIN; yang ephemeral hanya
  hasil analisa yang dipanggil operator sendiri.
- **Tool analisa WEBSITE coin (mis. `/larp <domain>`) = modul baru + 6 titik sambungan panel.**
  Yang diminta operator bukan ringkasan artikel, tapi verdict jujur: klaim situs dipisah dari fakta
  on-chain, cek klaim bertanda ✅/⚠️/❌, plus blok data mentah di ekor supaya bisa diaudit. Sumber
  tetap & urutannya: situs + `config.js`/bundel JS (di situ juga ada status yang mereka AKUI sendiri:
  `gpusOnline`, `distributedUsdg`, `feeBps` — `""`/`0` di sana = fitur yang belum ada), RDAP umur domain,
  Wayback, akun X, lalu verifikasi on-chain tiap `0x…` (`eth_getCode`, symbol/supply/owner, deteksi proxy)
  dan agregator harga. Dua jebakan yang menempel di kelas ini: (a) **tautan berlabel "pair" sering
  proxy TOKEN**, bukan pasangan likuiditas — panggil `token0/token1/getReserves` sebelum menyimpulkan;
  (b) **balasan kosong agregator = pool belum terindeks**, laporkan "tidak terverifikasi", jangan
  ditulis "liq 0". Kalau situsnya menyimpan alamat infra sebagai string kosong, itu "belum deploy" —
  butir cek klaim, bukan bug. Modulnya wajib berdiri sendiri + backup `panel.py`, dan titik cabang
  mode teksnya ditaruh PALING DEPAN supaya domain tidak ikut kebaca sebagai perintah CA/beli.
  Resep lengkap (pipeline, skor klaim, jebakan LLM, harness bukti):
  `references/analisa-website-coin-larp.md`.
- **Label/putusan turunan (🔥 KUAT, tanda ☠️/✅, dll) punya 4 aturan yang tidak boleh dilanggar.**
  Operator mendefinisikan ulang label dari waktu ke waktu (mis. KUAT = liq > ambang + LOLOS anti-rug +
  LOLOS wallet jahat); aturan TETAP-nya begini, apa pun syaratnya:
  (1) **Hitung SETELAH sumber datanya jalan.** Label yang memakai hasil scan baru sah dibaca sesudah
  blok scan di fungsi notif — kalau dihitung di awal fungsi, syarat yang datanya belum ada cuma nempel
  di kertas (label benar untuk sebagian syarat saja).
  (2) **Satu sumber dengan baris tampilannya.** Baca field yang SAMA dengan yang dipakai baris status
  (`v.gates["g6_antirug"]["ok"]`, cache hasil scan `_js_hasil[mint]`), bukan pemeriksaan sendiri; kalau
  label punya sumber sendiri, suatu hari baris notif bisa bilang INDIKASI RUG sementara banner di
  atasnya bilang KUAT.
  (3) **Fail-closed:** hasil belum ada / `None` / tak terbaca = BELUM lolos, jangan pernah dihitung
  lolos. (4) **Gerbang yang TIDAK PERNAH JALAN bukan "lolos"** — gerbang yang dilewati tetap menulis
  `ok: true` dengan alasan `nonaktif` / `gerbang dasar belum lolos`; periksa `reason`-nya, jangan cuma `ok`.
  Bentuk: label yang dihitung belakangan tetap disisipkan ke POSISI visualnya (`b.insert(2, …)`, bukan
  `append` di ekor), dan **baris log wajib menyebut SEBAB saat label tidak muncul**
  (`(bukan KUAT: liq $1.400 · rug ok · jahat ok)`) supaya bisa diaudit tanpa baca kode.
  **Uji lapis-2 wajib:** jalankan fungsi produksi ASLI dengan hanya titik jaringan di-stub
  (`_angka`/`_pemegang`/`_cekJahatSegera`/`_notif`), dan **impor status aslinya**
  (`Orchestrator._status_rug`/`_status_jahat`) — harness yang MENIRU ulang fungsi itu menguji tiruannya,
  bukan produksinya, dan tidak akan menangkap kelas error "variabel label dipakai sebelum dihitung" yang
  lahir dari memindah blok. Uji ambang di angka batasnya (1490 tepat = BUKAN, 1491 = KUAT) + buktikan
  syarat LAMA beneran sudah tidak berpengaruh. Resep + tabel ambang: `references/telegram-freeze-dan-label-kuat.md`.
  **Ganti syarat label = ikut rapikan config-nya:** kunci lama yang tidak dibaca kode lagi harus DIBUANG
  dari config — kunci mati yang kelihatan aktif bikin sesi berikutnya nyasar menyetel kunci yang salah.
  **Label tetap TAMPILAN:** kalau syaratnya mau dipakai jadi filter BELI, itu perubahan gerbang —
  nyatakan eksplisit bahwa label tidak mempengaruhi beli, lalu tunggu perintah sebelum menyentuh gerbang.
- **Nambah SUMBER baru untuk "scan SEMUA koin" jangan pakai satu API launchpad sebagai wakil jaringan.**
  Pola yang terbukti untuk cakupan lebar tanpa API key: WS push untuk venue peluncuran dominan
  (pumpportal.fun + `subscribeNewToken`) + poll agregator lintas-venue (DexScreener profil/boost)
  untuk Solana, dan **enumerasi factory on-chain** (`allPairsLength()`/`allPairs(i)` lewat `eth_call`
  biasa) untuk chain EVM yang RPC publiknya menolak `eth_getLogs` archive. Wajib barengan: pagar
  anti-koin-ganda di `_on_token` (satu `chain:mint` sekali per ~15 menit) karena koin pump.fun datang
  dari DUA telinga sekaligus. Rincian perintah + hasil probe: `references/wide-network-scan-sources.md`.
- **Feed scanner ≠ sumber harga — `null` di baris koin BUKAN tanda servisnya rusak.**
  Banyak scanner/agregator lokal mengirim metadata (sosial, reuse, deployer) tanpa
  mcap/liq, dan field harganya `null` untuk SEMUA koin. Ambil angka dari SATU helper
  berlapis (API pool/launchpad → DexScreener → GeckoTerminal) yang dipakai SEMUA jalur
  notif, dan bedakan "belum terbaca" dari `0` di pesan — `liq $0` dibaca operator
  sebagai koin tanpa likuiditas, bukan sebagai data kosong. Aturan risiko yang butuh
  riwayat (top10 pemegang, pembeli awal) hanya sekuat jendela blok yang bisa dibaca RPC
  gratis: hitung saat koin muncul, jangan menjanjikan angka historis.
  Rincian RH (route scanner, mcap/liq, pindah tujuan notif ke grup):
  `references/rh-pons-scan-dan-notif-dm.md` bagian 8-9.

