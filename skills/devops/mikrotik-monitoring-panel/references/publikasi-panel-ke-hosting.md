# Memublikasikan panel (Python) ke hosting milik operator

Tiga bentuk, dipilih dari **apa yang operator inginkan**, bukan dari apa yang paling mudah dirakit.

| yang operator minta | bentuk | data | tombol tulis (setelan/uji/sandi) |
|---|---|---|---|
| "tampil sama persis seperti di VPS" / "tidak perlu upload ulang" | **LIVE: iframe ke panel VPS** | selalu segar (sumbernya panel VPS) | berfungsi |
| "hosting saya PHP, tetap bisa dilihat" | **STATIS: HTML + api/data + api/ping** | potret terakhir | dimatikan (balas pesan) |
| "statis tapi jangan saya upload manual terus" | **STATIS + push FTP tiap menit** | ≤1 menit | dimatikan |

## 1. LIVE (iframe) — paling sedikit berkas, paling sedikit langkah

`index.html` di hosting hanya memuat bingkai ke panel VPS, ditambah pesan cadangan yang muncul bila bingkai
diblokir. Yang perlu diperiksa sebelum menjanjikan "jalan persis":

- **Panel VPS harus bisa diakses dari internet** (port panel terbuka). Uji dari dalam VPS ke IP publiknya sendiri,
bukan hanya ke `127.0.0.1`.
- **Server panel tidak boleh mengirim `X-Frame-Options`/CSP `frame-ancestors`.** Panel berbasis `BaseHTTPRequestHandler`
biasanya tidak mengirim keduanya, jadi bingkai aman. Kalau hosting yang memblokir (CSP di sisi hosting), obatnya di
`.htaccess`:

```apache
<IfModule mod_headers.c>
  Header always unset X-Frame-Options
  Header always unset Content-Security-Policy
</IfModule>
```

- **Pesan cadangan wajib** (bukan halaman kosong): setelah ~6 dtk tanpa `load`, tampilkan "panel tidak bisa dimuat
+ tautan langsung". Tanpa itu operator melihat bingkai putih dan menyimpulkan panelnya rusak.
- Verifikasi: buka halaman itu di browser headless, lalu **hitung frame** — `len(page.frames) == 2` dan frame kedua
berjudul panel (`ANAZMEDIA MONITORING SYSTEM`), plus satu angka hidup (ping ms) ikut terbaca. Judul frame yang
berbeda = bingkai memuat proyek lain / server uji salah port.
- Konsekuensi yang harus dikatakan di depan: mode ini menumpang VPS. VPS atau proses panel mati → hosting hanya
menampilkan tautan. Kalau operator ingin domain berdiri sendiri, hostingnya harus bisa menjalankan Python.

## 2. STATIS — pengganti API dengan berkas

Panel hanya memanggil tiga rute (`api/sesi`, `api/data`, `api/ping`), jadi cukup menyisipkan satu blok `<script>`
sebelum `</head>` yang membelokkan ketiganya (kode lengkap di SKILL.md § Panel STATIS). Struktur unggahan =
isi folder, bukan folder pembungkus, plus `api/.htaccess` dengan `ForceType application/json`.

Aturan yang membuatnya bukan setengah jadi:

- potret diambil dari panel hidup (`curl -s :<port>/api/data -o api/data`), jangan dikarang;
- sediakan `segarkan.sh` (curl dua rute → zip ulang) supaya operator bisa memperbarui sendiri;
- **katakan batasnya**: data tidak real-time, tombol tulis mati;
- verifikasi dengan klik/angka nyata di browser headless, bukan `curl 200` saja. Semua angka nol = `api/data` gagal
dimuat (biasanya `.htaccess` tak terbaca atau path folder salah).

## 3. Push FTP otomatis (statis yang menyegarkan diri)

Rakitan: skrip push + wizard kredensial + cron tiap menit.

```sh
# push_ftp.sh — kredensial dari env, tidak disimpan di dalam skrip
: "${FTP_HOST:?}" ; : "${FTP_USER:?}" ; : "${FTP_PASS:?}"
curl -s --max-time 25 "$BASE/api/data" -o "$TMP/data"
curl -s --max-time 60 --ftp-create-dirs -T "$TMP/data" "ftp://$FTP_HOST$DIR/api/data" --user "$FTP_USER:$FTP_PASS"
```

Wizard-nya (`wizard_ftp.py`) wajib memenuhi empat hal, semuanya pernah menjadi kegagalan nyata:

1. **Uji login SEBELUM menyimpan** — `ftplib.FTP(host); set_pasv(True); login(); cwd(dir)`; kalau gagal, jangan tulis
   apa pun dan cetak sebabnya (host sering diisi `http://…`, folder sering `/mikrotik` bukan `/public_html/mikrotik`).
2. **Sandi lewat `getpass`**, disimpan ke `~/.mikrotik-ftp.env` dengan `os.open(..., 0o600)` — bukan `echo` ke berkas
   yang bisa terbaca, bukan argumen CLI (terbaca di `ps`).
3. **Sediakan `--uji` dan `--hapus`**: `--uji` mengulang pemeriksaan tanpa mengubah apa pun; `--hapus` menghapus
   kredensial **dan** baris cron.
4. **Cron diberi tag komentar** (`# panel-mikrotik-ftp`) supaya bisa dicabut tanpa menyentuh baris lain;
   `crontab -l | grep -v <tag> | crontab -` untuk menghapus.

Beri tahu operator lebih dulu bahwa jalur ini butuh **akun FTP** (cPanel → FTP Accounts → Directory harus
`/public_html/<folder>`): ini langkah miliknya, bukan milik agen.

## 4. Dinding yang sering muncul di hosting murah

- **Halaman "Mohon tunggu sebentar…" / "One moment, please…" (≈12 KB, reload 5 dtk)** = tantangan bot hosting,
  bukan panel kita. Periksa `<title>` respons sebelum men-debug CSS.
- **Imunify360 menolak IP datacenter**: respons JSON `Access denied by Imunify360 bot-protection. IPs used for
  automation should be whitelisted` (HTTP 403). Ini bukan soal User-Agent — percobaan dengan UA browser, HTTP/1.1,
  maupun browser headless tetap 403. Yang benar: minta operator/whitelist IP VPS di Imunify360 atau tiket support.
  Ini juga memblokir MCP server hosting, bukan hanya upload.
- **SSL handshake gagal ke host yang sama** (`sslv3 alert handshake failure`) = server hanya menawarkan cipher lama.
  Diagnosa: `curl --http1.1` atau `curl --ciphers 'DEFAULT@SECLEVEL=1'`; kalau 200, masalahnya cipher, bukan jaringan.
- **FTP/SFTP biasanya tidak terkena proteksi bot HTTP** — itulah jalur cadangan yang bekerja saat panel/MCP diblokir.
