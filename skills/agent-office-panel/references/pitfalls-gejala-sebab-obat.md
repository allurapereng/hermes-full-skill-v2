## Pitfalls (gejala → sebab → obat)

- **Divisi baru terlihat "kosong" padahal bloknya lengkap** → `/api/kantor` mengirim daftar tugas dengan kunci
  **`jobdesk`**, sementara definisi di `server.py` memakai `tugas`. Membaca `x['tugas']` menghasilkan `0` untuk
  setiap divisi dan laporan berbunyi "tugas 0" padahal keempat tugas ada. Obat: verifikasi dengan `jobdesk`
  (`len(x.get('jobdesk') or [])`), dan jangan pernah menyimpulkan divisi kosong dari satu kunci tebakan.
- **Penyisipan banyak divisi lewat skrip: galat nama/argumen fungsi tidak terlihat dari `ast.parse`** → skrip yang
  memanggil helper dengan nama salah (`blk` vs `blok`) atau mengirim argumen dobel (`warna` dua kali) gagal SEBELUM
  menulis apa pun, lalu `ast.parse` tetap bersih karena berkasnya memang belum berubah; panel balas 18 divisi dan
  tampak "belum dikerjakan". Obat: satu helper dengan tanda tangan tetap, panggil identik, dan setelah restart
  **assert jumlah == yang diharapkan** (mis. 24) — selisih sekecil apa pun berarti penyisipan tidak mendarat.
- **Divisi baru "tidak ada tulisan" di gedung walau API sudah 24** → daftar ruangan 3D (`RUANG` di `web/app.js`)
  belum memuat kodenya, atau ruangan diletakkan di area yang tertutup slab lantai lain / di luar rentang kamera.
  Obat: tambahkan entri `{kode, x, z, w, d, lantai, gaya, karpet}` per divisi, lalu **hitung label tergambar**
  (vision/DOM) dan laporkan API vs HUD vs PETA secara terpisah. Jangan mengaku selesai dari `len(divisi)`.
- **Divisi baru menumpuk di gedung** → `pos=dict(x=,y=)` tiap divisi harus unik; menyisipkan enam divisi dengan
  koordinat sama membuat ruangan bertumpuk dan laporan "sudah masuk" terbantah oleh tampilan. Obat: sebar
  koordinat saat menyisipkan (grid 4 kolom), dan sebutkan ke operator bahwa koordinat bisa dirapikan terpisah
  tanpa menyentuh isi divisi lain.
- **Divisi baru tidak muncul di API walau bloknya ada di disk** → `KODE_SAH` belum memuat kodenya, atau sorting
  `KODE_SAH.index(...)` membuang entri. Obat: tambahkan kode ke `KODE_SAH`, restart, hitung dari API.
- **Panel mati total (`curl` balas `000`) setelah menyunting satu field divisi** → dua keyword sama dalam satu
  `dict(...)` (`SyntaxError: keyword argument repeated`). Menyunting field-per-field lewat `str.replace`
  menduplikasi kunci karena blok lama masih memuat field itu. Obat: **ganti blok dict utuh** atau **tambah divisi
  baru sebagai blok terpisah**; selalu `ast.parse` + restart + curl sebelum melapor.
- **Perubahan hilang beberapa menit kemudian** → ada sesi agen lain yang menulis `server.py` yang sama. Obat:
  pemasang idempoten yang (a) menunggu penulis lain selesai (`pgrep -f <penanda>`), (b) memeriksa
  `if 'kode="X"' in src` sebelum menyisipkan, (c) backup bertanggal, (d) `compile()` sebelum tulis,

> lanjut: `references/pitfalls-gejala-sebab-obat-2-2.md`
