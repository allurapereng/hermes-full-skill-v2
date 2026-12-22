## Verifikasi tampilan

Sajikan berkas statis lewat `python3 -m http.server <port> --bind 127.0.0.1` (jalankan dengan `background=true`)
lalu buka `http://127.0.0.1:<port>/…`. **Pakai bentuk IP `127.0.0.1`** — `file://` dan `http://localhost:<port>`
gagal memuat (halaman kosong, judul placeholder) sehingga tampak "berkas rusak" padahal bukan. Kalau folder
sumbernya dibuat ulang (rmtree + salin/render ulang) sementara server masih jalan, proses server memegang inode
lama → semua permintaan jadi kosong/404 walau `curl` sempat bilang 200: **matikan dan start ulang server** sesudah
regenerasi folder.

DOM-based: `document.body.innerText`, jumlah baris per tab, `canvas` punya piksel
terisi (`getImageData` alpha > 8) untuk memastikan grafik benar-benar tergambar.
`Emulation.setDeviceMetricsOverride` (isikan `width`, `height`, `mobile=True`) **bekerja** kalau diverifikasi:
baca `window.innerWidth` SESUDAH set — kalau masih 980/1280 berarti override diabaikan, jangan percaya klaim
"sudah dicek mobile"; verifikasi warna/ukuran lewat `getComputedStyle` dan buka-tutup elemen dengan KLIK nyata
(mis. `#__menu:checked ~ .menu`, `.modal:target`) lalu baca `display` sebelum/sesudah.

