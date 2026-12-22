# Jebakan yang sudah memakan waktu

## Jebakan yang sudah memakan waktu

0. **`socket.read(n)` TIDAK menjamin n byte.** Ini akar masalah paling mahal:
   pembacaan kalimat RouterOS bergeser saat kata terpotong, baris data hilang
   diam-diam, dan user PPPoE yang online tampak "mati" lalu hidup lagi.
   Selalu baca dengan loop sampai n byte (`_baca_tepat`). Bukti angka: 10
   tarikan berturut-turut sebelum perbaikan 331–337 baris, sesudahnya 340/340
   (selisih 0). Jangan menuduh router churn sebelum ini dibetulkan.

1. **Cookie `Path=/`, bukan `/mikrotik`.** Kalau di-scope ke `/mikrotik`, login
   berhasil tetapi semua request berikutnya 401 saat panel dibuka langsung di
   port 8101 (cookie tidak ikut terkirim). Uji selalu dua jalur: `:8101` dan `/mikrotik/`.
2. **`/mikrotik` tanpa garis miring harus 302 ke `/mikrotik/`.** Halaman memanggil
   `api/data` relatif; tanpa redirect, panggilan jatuh ke panel induk.
   Jangan pakai `u.path.rstrip("/") == "/mikrotik"` — itu membuat loop redirect
   untuk `/mikrotik/` sendiri.
3. **`threading.Event` sekali pakai.** `hentikan()` membuat thread lama keluar;
   `mulai()` wajib `_berhenti.clear()` atau penyegar mati diam-diam setelah setelan
   disimpan (gejala: data beku, `tersambung:false` tapi angka lama masih tampil).
4. **Hitung laju dari byte counter**, bukan field `rx-rate` (tidak selalu ada).
   Counter turun = router reboot → mulai dari nol, jangan hasil negatif.
5. **`pkill -f <pola>` membunuh shell sendiri** karena command line shell itu memuat pola
   yang sama; hasilnya perintah sesudahnya tidak pernah jalan dan gejalanya terlihat seperti
   "proses tidak mau mati". Bunuh lewat PID dari `ss -ltnp | grep <port>`, atau pakai
   `pm2 restart/delete <nama>`. Berlaku untuk semua `pkill -f`, bukan cuma `server.py`.
6. **PM2 + proses manual bentrok** (`EADDRINUSE`). Matikan proses manual dulu,
   baru `pm2 restart`.
7. **Jangan pernah kirim sandi ke browser/log/chat.** Setelan hanya mengirim
   `sandi_ada: true`; sandi awal admin ditulis ke `data/akses_admin.txt` mode 600.
8. **Pembuatan akun admin awal harus dikunci.** Dua proses yang start bersamaan
   (PM2 + jalankan manual) masing-masing membuat sandi sendiri lalu saling menimpa
   `admin.json` dan `akses_admin.txt` — akibatnya sandi di berkas **selalu ditolak**
   (`cek_login` False). Pakai `os.open(..., O_CREAT|O_EXCL)` sebagai kunci, tulis
   berkas sandi atomik (tmp + `os.replace`), dan sediakan `alat.py sandi` untuk
   reset dari terminal tanpa mencetak sandi.
9. **Verifikasi login selalu di dua jalur**: `127.0.0.1:8101` langsung dan lewat
   proksi `/mikrotik` — cookie, POST, dan `Set-Cookie` harus tembus keduanya.
10. **Jangan pernah mengosongkan daftar.** Kiriman kosong/terpotong (tunnel putus
   sebentar) wajib memakai data terakhir yang sah + tanda `basi`. Panel yang
   mengosongkan daftar PPPoE tiap putaran membuat pengguna mengira user hilang.
   Di UI: simpan daftar terakhir, jangan render ulang bila tanda tangan baris
   tidak berubah (anti kedip), dan pertahankan `scrollTop`.
11. **Satu thread pengumpul.** Closure loop harus memakai `Event` miliknya sendiri;
   kalau membaca variabel global yang di-reassign, thread lama hidup kembali dan
   dua thread berebut satu socket API — data berhenti menyegar tanpa error.
12. **RouterOS 6 + tunnel lambat**: `/interface/print` mengembalikan 300+ baris
   (3 dtk). Ambil per tipe dengan query `?type=ether|vlan|bridge` (0,35 dtk),
   dan jangan pakai `=.proplist=` untuk perintah itu — `rx-byte`/`tx-byte` hilang.
   Query harus dikirim apa adanya (awalan `?`), jangan ditambahi `=`.
13. **Kolom host sering diisi "host:port"** oleh pengguna — pisahkan otomatis,
   kalau tidak DNS gagal ("Name or service not known") dan semua tampak rusak.
14. **Payload besar → gzip** (112 KB → 19 KB). Proksi harus meneruskan
   `Accept-Encoding` dan `Content-Encoding`, kalau tidak browser menerima byte
   gzip tanpa keterangan.
15. **PPPoE butuh tenggang.** Pada router dengan 300+ user, 5-10% nama hilang-
   muncul tiap putaran (re-dial/keep-alive). Tanpa tenggang, angka aktif/mati
   melompat dan daftar terasa "hilang-muncul". Simpan jejak nama terakhir
   terlihat, tahan di daftar aktif dengan penanda `TUNDA` sampai 10 detik DAN
   minimal 2 putaran lewat. Syarat putaran wajib: kalau tunnel molor 10+ detik,
   syarat waktu saja langsung kedaluwarsa.
16. **Simpan potret terakhir ke disk** (`data/snap.json`) dan muat saat start.
   Tanpa itu, tiap restart panel kosong 10-20 detik di tunnel lambat — terbaca
   sebagai "data hilang". Umur data tetap dihitung dari waktu potret.
17. **Satu satuan laju**: tampilkan selalu `Mbps` (bukan campur Kbps/Gbps),
   karena pengguna membandingkan angka antar kartu.
18. **Counter `rx-byte`/`tx-byte` = BYTE, tampilan = BIT.** Lupa mengali 8 membuat
   panel melaporkan tepat 8x lebih kecil dari WinBox (120 Mbps jadi 15 Mbps) dan
   pengguna mengira pembacaannya rusak. Uji dengan selisih counter 5 detik: harus
   cocok dengan `/interface/monitor-traffic`. Untuk angka yang persis sama dengan
   WinBox, ukur antarmuka yang sedang dibuka dengan
   `/interface/monitor-traffic =interface=X once` (`rx-bits-per-second`) — biaya
   ~1 detik per putaran, jadi hanya untuk satu antarmuka (yang dipilih pengguna),
   sisanya pakai selisih counter. Pilih default antarmuka **paling sibuk**, bukan
   yang pertama di daftar — kalau tidak, angka kecil di port kosong bikin bingung.
19. **Uptime PPPoE/hotspot** datang sebagai `0d1h2m3s`; ubah ke bahasa manusia
   (`1 jam 2 mnt`) sebelum ditampilkan, jangan tampilkan string mentah RouterOS.
20. **Buffer antrean per user hampir selalu tersisa bawaan** (`default-small` = pfifo
   15 paket ≈ 22 KB). Ini membuat TCP mentok jauh di bawah `max-limit` walau limit
   benar dan antarmuka tanpa drop. Naikkan `pfifo-limit` tipe antreannya; jangan ubah
   limit pelanggan. Rincian + kueri audit: `references/audit-performa-routeros.md`.
21. **Nama antarmuka bisa berawalan `! ` atau berakhiran spasi** (trik menyusun
   daftar WinBox). Pencocokan nama yang "hampir benar" menghasilkan 0,0 Mbps tanpa
   error — jangan laporkan laju nol sebelum mencetak `repr(nama)` dari
   `/interface/print` dan memastikan sampel pertama tidak nol.
22. **`change-tcp-mss` di profil PPP default = tidak clamp.** Dengan MTU sesi 1480,
   situs tertentu macet walau speedtest normal. Set `yes` di semua profil ber-
   `rate-limit`; berlaku untuk sesi baru, jadi pelanggan perlu reconnect.
   Angka & gejala lengkap: `references/audit-performa-routeros.md`.

23. **`keepalive-timeout` server PPPoE jangan diturunkan di bawah 10 detik.**
   Set 5 detik pada 11 server membuat 340 sesi rontok jadi 229 dan flapping:
   log `terminating... - peer is not responding` 103 kali dalam ~2 menit, 95 sesi
   berumur < 60 detik, lalu naik-turun 305→319→329. Kembalikan ke **10 detik** →
   340 sesi stabil dan nol terminasi selama 105 detik. Menurunkan timeout tidak
   mempercepat dial ulang pelanggan (itu timer redial ONU, terukur 21–22 detik
   sebelum dan sesudah perubahan) — hanya menambah churn. Bukti diagnosis:
   hitung sebaran `uptime` di `/ppp/active` + cari `peer is not responding` di `/log`.
24. **Mengubah setelan `/interface pppoe-server server` memutus semua sesi**
   (sekali). Jangan panik melihat 340 → 229; tunggu 60–90 detik dan hitung ulang.
   Yang perlu dicurigai hanya bila jumlahnya tidak kembali atau log terminasi
   terus bertambah setelah 2 menit.
25. **Koneksi API jadi DESYNC setelah satu perintah gagal.** Kirim `=stats=` ke
   perintah yang tidak menerimanya (mis. `/ip/dns/print`) → `!trap`, lalu semua
   pembacaan SESUDAHNYA pada socket yang sama bisa mengembalikan baris dari
   perintah lain (gejala menipu: `/ppp/profile/print` tiba-tiba cuma 2 baris dengan
   semua field kosong, `/interface/bridge/print` kosong). Pada skrip audit, buka
   **koneksi baru PER PERINTAH** — “per bagian” masih menyisakan desync di dalam bagian itu.
   65 menu × ~0,3 dtk = biaya kecil untuk data yang bisa dipercaya. Gejala paling mencolok:
   `fw_filter` berisi field DHCP client, `routes` berisi entri ARP, `users` berisi user hotspot —
   semuanya angka palsu yang tampak wajar. Jangan menyimpulkan
   “router tidak punya profil/bridge” dari hasil sesudah `!trap`.
   **Varian pengumpul hidup lama** (panel: SATU socket dipakai ulang tiap ~15 dtk — jangan buka
   koneksi baru per perintah, biayanya besar). Pola yang terbukti:
   (a) bendera `kotor` pada klien — begitu ada balasan yang tidak habis dibaca (timeout/galat di
   tengah), socket itu DILARANG dipakai lagi dan `jalankan()` melempar galat;
   (b) pemanggil menyambung ulang otomatis lalu mengulang perintah SEKALI (`_jalankan_aman`);
   (c) gerbang mutu sebelum data masuk riwayat: hasil `/ppp/active/print` < 10 baris padahal putaran
   sebelumnya ratusan = BACA-RAGU, bukan kenyataan → sambung ulang + ulangi (3x), kalau tetap pakai
   data terakhir yang sah dan tandai galat. Tanpa gerbang ini, putaran rusak MENGHIASI riwayat tenggang
   (`tunda`) dengan baris hantu berisi nama tanpa `address`/`uptime`, dan angka melompat:
   log `pppoe=1` → `pppoe=486` → `pppoe=339`. Gejala di layar: user “hidup dan mati” bergantian.
   Cara memastikan dalam satu menit: `tail -30 data/kumpul.log` (baris `putaran N ok Xs pppoe=N`)
   + uji klien langsung tanpa panel (5-6 login berturut) — kalau klien langsung SELALU penuh
   (mis. 339/339) sementara panel melompat, penyebabnya desync pemakaian-ulang socket, bukan router.
26. **Audit: ukur uplink 30–60 detik sebelum menyalahkan setelan.** Sampel 6×5 dtk
   pada antarmuka uplink (selisih `rx-byte`, kali 8) memberi angka yang tidak bisa
   dibantah: puncak 981 Mbps pada link 1 Gbps = 98% → penyebabnya kapasitas, bukan
   salah konfigurasi, dan itu harus disampaikan apa adanya. Pada beban itu CPU
   65–77% dengan `irq` 67–73% per core adalah konsekuensi, bukan temuan terpisah.
   Kelas temuan lain yang muncul berulang ada di `references/audit-performa-routeros.md`.
27. **Port tunnel TERBUKA ≠ API hidup.** Relay (gukotunnel dan sejenisnya) tetap menerima
   koneksi TCP walau router di belakangnya mati. Uji tiga lapis sebelum menyimpulkan
   "port-nya salah": kirim `/login` polos (harus dibalas `!done`/`!trap`), coba TLS di port
   yang sama (API-SSL), lalu HTTP GET. Timeout di ketiganya = forward mati di ujung router,
   bukan port salah. Urutan perbaikan di sisi router: `/interface l2tp-client print detail`
   (harus `connected`), `/ip service print` (api tidak `disabled`), `/ip firewall filter print
   where dst-port~"8728"`. Jangan menebak port baru sebelum ketiganya beres.
28. **Node relay bersifat bersama — jangan disapu.** Tiap port di node itu milik router
   pelanggan lain. Hanya uji port yang tercatat di `data/setelan.json` atau yang operator
   sebut dari dashboard penyedia. Sapuan rentang (mis. 9500–9999) menyentuh perangkat orang
   lain dan hasilnya tetap tidak berguna karena port relay tampak terbuka semua. Port baru
   hanya sah berasal dari dashboard penyedia.

