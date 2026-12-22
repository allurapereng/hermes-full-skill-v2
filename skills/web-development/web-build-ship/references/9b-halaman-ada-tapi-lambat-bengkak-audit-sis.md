# 9b. Halaman ada tapi lambat/bengkak — audit sisi server dulu

## 9b. Halaman ada tapi lambat/bengkak — audit sisi server dulu

Byte dan RTT sering bukan salah HTML, melainkan salah konfigurasi server/hosting. Urutan periksa (semua terukur,
jangan menebak):

1. **Kompresi benar-benar aktif?** Bandingkan ukuran terkirim dengan/`tanpa` `Accept-Encoding: gzip`.
   `curl -s -o /dev/null -w '%{size_download}\n' -H 'Accept-Encoding: gzip' <url>` vs `-H 'Accept-Encoding: identity'`.
   Sama = tidak ada kompresi. Di nginx, baris `#gzip on;` di `nginx.conf` adalah template **komentar** — harus
   dibongkar dan ditambah `gzip_types` (`text/html` sudah bawaan; wajib tambah css/js/json/svg/xml).
2. **Gambar terbesar vs ukuran tampilnya.** Satu logo 512 px dipakai di header 28 px bisa 290 KB; WebP 128 px
   cukup 1,8 KB (turun ~99%). Pakai `<picture><source srcset="...webp" type="image/webp"><img src="...png"
   width height decoding="async">` supaya browser lama tetap dapat PNG, dan `loading="lazy"` hanya untuk gambar
   di bawah lipatan (gambar header jangan lazy).
3. **Header cache** — cek dengan `curl -sI`. Aset statis: `expires 7d` (sudah menulis `Cache-Control` sendiri —
   jangan tambah `add_header Cache-Control` lagi, hasilnya header dobel). HTML biarkan revalidate.
4. **HTTP/3** — `Alt-Svc: h3` yang diiklankan wajib punya listener `listen 443 quic;` di server block host itu;
   kalau hanya ada di host lain, klien mencoba h3 lalu jatuh balik (tambah RTT). Satu `add_header Alt-Svc` saja.
5. **Ukur di browser, bukan hanya curl**: `scripts/ukur_hal.py <url> [lebar] [tinggi]` mencetak TTFB, FCP, LCP,
   jumlah permintaan, dan byte transfer. Patokan halaman statis kita: FCP/LCP < 150 ms di lokal, ≤ 3 permintaan,
   ≤ 25 KB terkirim untuk halaman satu-dokumen.
6. **Ping merah ≠ situs lambat.** ICMP sering diblok di security list cloud; ukur HTTP timing. Perbaikan jarak
   hanya lewat CDN (butuh ubah nameserver) — jangan janjikan ping kecil dari perbaikan server.

