# Prosedur

## Prosedur

1. **Backup** file dashboard lama dengan suffix timestamp SEBELUM menulis apa pun.
2. **Satu skrip generator** = sumber kebenaran tunggal (mis. `/tmp/gen_<nama>.py` atau `<project>/dashboard/generate.py`): template chrome + blok konten + data JS di-assembly jadi file HTML. JANGAN pernah edit langsung file hasil generate — regenerasi berikutnya akan menimpa.
3. **Jangkar splice wajib diverifikasi:** saat menyuntik CSS/JS dengan `html.replace(anchor, injected, 1)`, assert `anchor in html` dulu DAN assert penanda isi hasil suntikan ada di file keluaran. `str.replace` = no-op senyap kalau anchor gak ketemu; halaman tetap render (CSS template utuh) sehingga hilangnya blok terlihat seperti bug spesifisitas CSS, bukan splice gagal.
4. **Jangan sembunyikan error subprocess:** kalau generator nge-print progres SEBELUM assert-nya, selalu cek `returncode` dan print `stderr` tanpa syarat. Pola `stdout or stderr` menutupi run yang gagal assertion (stdout non-kosong → stderr gak pernah kelihatan).
5. **Assert struktur di generator:** jumlah `</head>`, `<body`, `</body>` harus 1 masing-masing; string copy yang dilarang harus absen. Browser otomatis memperbaiki tag hilang, jadi cuma assertion yang bisa menangkapnya.
6. **`node --check`** setiap blok `<script>` hasil ekstraksi **dan setiap file .js yang disentuh** (server.js, helper) — hitung ulang brace dulu kalau patch terakhir mengubah kurung: fuzzy `old_string` bisa kena blok `catch {}` yang mirip dan menambah kurung dobel. Tulis file kode lewat `write_file`, jangan string mentah dari `execute_code` (escaping Python memotong/meng-corup isi JS di tengah file). Untuk Python, jalankan `python -c "import ast; ast.parse(open(f).read())"` setelah **setiap** patch yang menyisipkan blok di atas list/konstanta: kalau `new_string` tidak diakhiri newline, blok baru menempel ke baris berikutnya (gejala: `IndentationError`, atau `POLA = [` dan entri pertamanya jadi satu baris). Lint menangkapnya — baca ulang baris hasil patch, jangan anggap sukses tulis = sukses sintaks.
   **`node --check` cuma membuktikan sintaks — helper yang HILANG tetap lolos dan mematikan render.**
   Panel satu-berkas dengan `<script>` inline sering menyalin pola dari panel lain; `esc()` (escape
   HTML) bisa dipakai di lima tempat tanpa pernah didefinisikan. Gejalanya menipu: tombol mengirim
   POST, server membalas JSON benar, layar tetap kosong, nol pesan galat. Sebelum lapor, ekstrak
   `<script>` dan bandingkan nama yang DIPANGGIL (`([A-Za-z_]\w*)\s*\(`) dengan yang DIDEFINISIKAN
   (`function X`, `const X =`); selisihnya harus kosong atau global browser. Bungkus render dengan
   `try/catch` yang menulis pesan ke kontainer hasil — kegagalan berikutnya harus kelihatan, bukan senyap.
   **HTML panel wajib `Cache-Control: no-store`.** Tanpa itu browser memakai salinan lama dan operator
   melapor "masih tidak berfungsi" padahal server sudah benar. Di Flask jangan
   `make_response(send_file(p).get_data())` (balas 500) — pakai
   `Response(p.read_text(encoding="utf-8"), mimetype="text/html")` lalu set header cache di objek itu.
   **Handler inline `onclick` yang menyebut `event`** wajib menjaga `typeof event !== 'undefined'`
   (atau terima elemen sebagai parameter); di sebagian konteks `event` bukan global dan ReferenceError-nya
   mematikan seluruh handler tanpa jejak.
7. **Deploy di balik Nginx subpath**: `fetch()` wajib RELATIF (`api/status`, bukan `/api/status`) — path absolut dilempar ke root Nginx, bukan prefix `location` → 404 senyap walau halaman mulus. Restart HANYA proses dashboard (`pm2 restart <dash>`); menyentuh bot = matiin claim.
8. **Verifikasi browser SEBELUM lapor** (render ≠ jalan):
   - `getComputedStyle(documentElement).overflowY` dan body harus `auto`/terbuka;
   - dispatch wheel sungguhan via CDP `Input.dispatchMouseEvent` `type='mouseWheel'` → assert `document.scrollingElement.scrollTop` berubah;
   - klik setiap anchor nav → assert scroll sampai section; klik home/cover → assert `scrollTop === 0`;
   - assert elemen data live terisi;
   - cert self-signed: re-arm `Security.setIgnoreCertificateErrors` SETIAP `goto_url` baru (context bisa reset) — kalau halaman kosong, cek `location.href`/title dulu: kemungkinan masih halaman Privacy error, bukan dashboard;
   - terakhir vision screenshot cek tumpang tindih teks.
   - **Landing page berlapis (welcome → klik → situs): dua tangkapan layar, sebelum dan
     sesudah dianggap.** Assert `boot` mendapat kelas hilang dan `site` mendapat kelas tampil,
     lalu buktikan aset termuat lewat `[...document.images].map(i=>i.naturalWidth)` — status
     200 dari `curl` tidak membuktikan gambar ter-render. Cek
     `document.documentElement.scrollWidth > window.innerWidth` harus `false` (overflow horizontal).
   - **Meniru alat publik: uji paritas string, bukan hanya angka.** Saat membangun ulang
     kalkulator/konversi yang sudah beredar, reproduksi satu kasus yang sudah diketahui lalu
     bandingkan keluaran final (string rate-limit, perintah, JSON) karakter demi karakter.
     Selisih urutan field (mis. `rx/tx` = upload/download pada profil PPPoE) tidak terlihat
     dari angka di kartu — hanya dari string yang akan ditempel operator.
   - Kalau `Emulation.setDeviceMetricsOverride` tidak mengubah `window.innerWidth`, jangan
     klaim tampilan ponsel sudah diuji: periksa breakpoint di CSS, sebut apa adanya bahwa
     yang terverifikasi hanya desktop.
9. **Lapor dengan angka pengukuran** (wheel → 800, Cover → 0), bukan "sudah jalan".

