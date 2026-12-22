# JURU KIRIM Telegram — satu pintu, tahan hukuman (WAJIB)

## JURU KIRIM Telegram — satu pintu, tahan hukuman (WAJIB)

Gejala paling menipu: `notif=0` terus padahal gerbang meloloskan puluhan koin, panel HTTP 200,
dan `err.log` BERSIH. Sebabnya Telegram MENOLAK kiriman, dan penolakan itu tidak pernah
tercatat karena `api()` hanya mengambil `result` dari balasan `{"ok":false,...}` sehingga jadi
`None` (gagal senyap). Aturan yang sudah terbukti:

1. **Selalu catat `ok:false` beserta `description`.** Tanpa ini, "message is too long" dan
   "Too Many Requests: retry after N" tidak akan pernah kelihatan.
2. **Semua kiriman lewat SATU gembok + satu tugas pengirim** (`pengirim()` makan
   `antre_kirim`). `asyncio.Lock` dibuat di tingkat MODUL saat impor — versi `if _GEMBOK is
   None` (lazy) bisa membuat dua pengirim memegang gembok berbeda dan menembak bersamaan.
3. **Antrean kirim terpisah dari antrean proses.** Kalau kiriman ditunggu di dalam
   pemrosesan koin, tunggu-panjang Telegram (ratusan detik) memakan batas waktu proses
   (`PROSES_TIMEOUT`) dan notif ikut hilang. Simpan pesan di antrean, kirim di tugas sendiri.
4. **Jangan potong waktu tunggu hukuman.** `sleep(min(tunggu, 20))` membuat kita menembak
   lagi selagi hukuman berjalan -> hukuman makin panjang (terukur 508 -> 1112 -> 2975 detik).
   Tunggu PENUH, lalu naikkan jeda adaptif (x2 tiap hukuman, maks 30 detik).
5. **Simpan hukuman ke berkas** (`data/telegram_jeda.json`) dan muat saat start. Restart
   mereset status di memori -> langsung menembak lagi -> hukuman bertambah.
6. **Batas 4096 dihitung UTF-16**: satu emoji = 2 satuan. Ambang aman 2500 karakter
   (`pecah_pesan` pada batas BARIS, jangan buang isi). Notif koin panjang pernah hilang total
   karena satu emoji/tanda berlebih.
7. Laju grup ±20 pesan/menit. `KIRIM_JEDA=5.0` (12/menit) menyisakan margin; bila laju koin
   masuk lebih besar dari ini, antrean memang akan menumpuk — itu batas Telegram, bukan bug.

