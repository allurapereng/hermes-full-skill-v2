## Peta 3D punya daftar ruangan SENDIRI (bukan turunan `DIVISI`)

**Pertama: cari tahu berkas mana yang benar-benar dimuat halaman.** `web/index.html` bisa memuat renderer
`gedung2.js` (three.js) dan bukan `app.js`; menyunting `app.js` saat itu tidak mengubah apa pun di layar dan
terlihat seperti "penyisipan gagal". Cara benar: baca `<script src=...>` di `index.html`, lalu `grep -c "kode: '"`
pada berkas renderer yang dimuat.

Renderer menyimpan dua daftar terpisah dari `DIVISI` di `server.py`:

```
const DIV   = { KODE: {c: warna, n: nama} }        // 18 entri; KODE_DIVISI = Object.keys(DIV)
const RUANG = [{ kode, lantai, x0, x1, z0, z1, tipe }]   // denah per lantai
```

Konsekuensinya: menambah divisi ke `server.py` membuat HUD dan API benar (mis. "24 divisi") tetapi gedung tetap
menggambar jumlah ruangan yang lama. Menambah divisi baru butuh **dua** suntingan di renderer: entri `DIV`
(warna+nama) DAN entri `RUANG` (denah). Jangan pernah menyimpulkan divisi "sudah masuk" dari angka HUD/API saja.

Cara menaruh divisi baru yang terbukti berhasil (opsi tercepat, tanpa menyusun ulang denah): **belah ruangan yang
ada** — bagi `z0/z1` satu ruangan menjadi dua dan sisipkan divisi baru di separuh atasnya, memakai `tipe` yang
sudah ada agar `bangunRuang()` tidak gagal. Contoh pemetaan: BOT|DEV, TRD|PTR, OPS|NEWS, FIX|MNY (lantai 1),
SKL|INF, INT|ADV (lantai 2). Tidak ada ruangan lama yang hilang, dan keenam label muncul di kamera default.

Aturan penempatan ruangan yang terbukti dari kegagalan nyata:

- Ruangan lantai 1 yang diletakkan di bawah slab lantai 2 (`z` di area lantai atas) TIDAK terlihat pada kamera
  isometrik — slab menutupinya. Perluas denah ke arah luar gedung, jangan menumpuk di area yang sudah bertingkat.
- Memperbesar `BANGUNAN.z1` saja tidak membuat ruangan baru muncul; kamera/renderer memakai rentang yang sudah
  ada, jadi ruangan di luar rentang tergambar kosong. Ubah denah dan kamera bersamaan, lalu buktikan.
- Bukti wajib: hitung label yang benar-benar tampil pada screenshot (vision: "sebutkan label yang terbaca") atau
  uji DOM, dan bandingkan dengan jumlah divisi. Target eksplisit = N label/N divisi, bukan "sudah ditambah".
- **`grep -c "kode: '"` pada renderer menghitung ruang DEKOR juga** — angka yang benar = jumlah divisi + dekor
  (mis. 24 divisi + LOBI/PANTRY/LIB = 27). Membandingkan hasil grep dengan jumlah divisi membuat laporan meleset
  tiga; hitung `DIV` (peta kode→warna) sebagai pengganti yang setara divisi.
- Laporan ke operator harus memisahkan tiga baris: **API** (jumlah divisi), **HUD** (angka header), **PETA**
  (jumlah ruangan tergambar). Menyamakan ketiganya adalah cara tercepat kehilangan kepercayaan operator.

