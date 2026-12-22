# 10. Jebakan (gejala → sebab → perbaikan)

## 10. Jebakan (gejala → sebab → perbaikan)

| Gejala | Sebab | Perbaikan |
|---|---|---|
| Halaman luber hanya di HP | lebar tetap / `white-space:nowrap` / `min-width` tabel | audit 390 px; `overflow-wrap:anywhere` pada sel panjang, tabel `min-width:0` |
| "Failed to load resource 404" tapi halaman normal | `/favicon.ico` tidak ada | bukan bug; alat ini mengecualikannya |
| Panel tampak tidak update | `Cache-Control` tidak ada / proxy menahan JSON | kirim `no-store`, verifikasi `curl -sI` |
| Teks putih nyaris tak terlihat | tautan mewarisi warna terang di latar terang | ukur rasio (1,08!), gelapkan ke `#334155` |
| Halaman di-iframe tapi kosong | `https://` memuat `http://` (mixed content diblokir) | iframe harus se-skema; atau tampilkan data JSON |
| Port uji 8795/8797 menampilkan halaman proyek lain | port sudah dipakai proyek lain di VPS ini | pilih port acak, verifikasi `<title>` sebelum menyimpulkan |
| Worker deploy: "You need to provide the name" | `--name` tidak dikirim | `--name <nama>` + `compatibility_date` |
| MCP hosting 403 Imunify360 | IP VPS tidak di-whitelist | minta whitelist; `curl` pakai `--http1.1` (TLS lama gagal) |
| Audit 1440 px melaporkan kontras saat "menghubungkan…" | halaman diukur saat masih loading | pakai `--tunggu 1500` untuk halaman ber-fetch |
| Dokumen geser menyamping 50 px padahal tak ada elemen tata letak yang lebar | lapisan dekoratif `position:fixed` dengan inset negatif (`inset:-20vmax`) **tidak terklip**, jadi ikut menambah lebar dokumen — `body{overflow-x:hidden}` tidak menolong | bungkus lapisan dekor dalam `position:fixed;inset:0;overflow:hidden;contain:paint`, pindahkan `filter:blur()` ke tiap anak, tambah `html{overflow-x:clip}`; lalu ukur ulang |
| Daftar elemen meluber isinya cuma blob/aurora/korsel dekoratif | pemindai mengukur `getBoundingClientRect`, bukan kontribusi scroll | jangan kejar elemen dekoratif satu per satu; klip lapisannya (baris di atas) lalu pastikan `scrollWidth-clientWidth` kembali 0 |
| Desain halaman hilang setelah skrip generator dijalankan | block HTML bawaan generator menimpa berkas | buat generator menyalin template desain sebagai langkah terakhir (lihat bagian 2) |
| Nav terpotong di 390 px setelah menambah tautan | `flex` tanpa `wrap` dan satu label monospace panjang dipaksa satu baris | di ≤560 px: `.nav{flex-wrap:wrap;height:auto;gap:9px;font-size:12px}`, `header{position:static}`, sembunyikan tautan monospace di header (footer yang membawanya); ukur ulang `scrollWidth-clientWidth` = 0 |
| Build yang sama disalin ke subfolder (`/scan/`) tapi tautannya 404 | build memakai path absolut (`/p/…`, `/openapi.json`) yang di host lain menunjuk akar | buat varian cermin dengan peta prefix eksplisit (`/p/→/scan/p/`, `/openapi.json→/x402/openapi.json`), unggah juga aset baru, hitung sisa tautan absolut yang belum dipetakan (harus 0), uji 4 tujuan lewat URL publik |
| Halaman dipasang di subpath (`/los/`) tapi fetch-nya absolut (`/api/…`) | fetch absolut selalu menuju akar host, jadi menabrak aplikasi lain yang memegang port itu — jawabannya 404 milik aplikasi lain, sementara `curl` ke port aplikasi sendiri terlihat 200 | turunkan basis dari `location.pathname` (`const BASE=location.pathname.replace(/\/+$/,'')`) dan tempel `BASE` di setiap fetch/EventSource/tautan ekspor; uji lewat path publiknya, jangan lewat port aplikasi |
| Redesign halaman yang sudah berisi katalog/SEO menghapus 100+ kartu | template baru ditulis dari nol, blok kartu lama tidak ikut | ekstrak blok markup lama (`<div class="gridcards" id="cards">…</div>`) utuh ke placeholder `{{KARTU}}` sebelum menulis, backup `index.html.bak-*` dulu, lalu hitung ulang jumlah kartu setelah render |
| Tombol kecil di header meluber 2 px di 390 px | dua tombol header + label monospace dipaksa satu baris | di ≤560 px: sembunyikan tombol teknis (openapi.json), kecilkan tombol sisa (`height:30px`), `gap:6px`; verifikasi `scrollWidth-clientWidth` = 0 |
| Progres realtime mati atau event datang bergumpal | proksi pembungkus membaca seluruh body (`read()`) atau meneruskan `Content-Length`, sehingga SSE tertahan sampai koneksi tutup | proksi wajib streaming: teruskan header hulu kecuali `content-length`/`transfer-encoding`, tambah `X-Accel-Buffering: no`, baca potongan kecil lalu flush; di sisi server kirim `Cache-Control: no-cache` |
| Ukuran terkirim = ukuran berkas mentah walau klien minta gzip | `gzip on;` di `nginx.conf` masih berupa komentar template | bongkar blok `gzip` + `gzip_types`, `systemctl reload nginx`, lalu ukur ulang dua kali (gzip vs identity) |
| Logo/gambar ratusan KB untuk tampilan 28 px | aset resolusi penuh dipakai langsung | `<picture>` WebP + PNG cadangan, `width`/`height` eksplisit, lazy hanya di bawah lipatan |
| `Cache-Control` muncul dua kali | `expires 7d` sudah menulis Cache-Control, lalu ditambah `add_header` | pakai salah satu saja; verifikasi `curl -sI` menghitung header = 1 |
| `Alt-Svc` dobel / HTTP/3 tak terpakai | snippet sudah mengirim Alt-Svc, host tak punya listener QUIC | satu `add_header Alt-Svc` + `listen 443 quic;` di server block host itu |
| Ping tes merah padahal situs responsif | ICMP diblok cloud security list | ukur `curl -w '%{time_starttransfer}'`, jangan jadikan ping sebagai bukti |
| Panel tampak kosong (kartu 0, dropdown tanpa opsi) padahal API sehat | salah sintaks JS membuat seluruh skrip tak jalan — mis. `$ (s)=>{…}` (itu hasil pemanggilan `$ (s)`, bukan fungsi) | ekstrak blok `<script>` lalu `node --check`; hitung `pageerror` + galat konsol di Playwright, jangan menyimpulkan "data kosong" dari tangkapan yang kosong |
| Teks panjang (email, alamat kontrak, URL) memaksa isi keluar kotak di 390 px walau dokumen tidak luber | `overflow-wrap` bawaan `normal` hanya memotong di spasi; token tanpa spasi tidak bisa patah | `overflow-wrap:anywhere` pada paragraf/footer/`details p`, `min-width:0` pada kolom flex, `footer nav{flex-wrap:wrap}` |
| Blok `pre`/curl terlihat terpotong di HP | `overflow:auto` menyembunyikan sisa teks tanpa indikator | `white-space:pre-wrap; overflow-wrap:anywhere` pada `pre` (kode tetap terbaca, tidak perlu geser) |
| Teks "hilang" di satu sel padahal `scrollWidth` dokumen 0 | elemen punya `scrollWidth>clientWidth` sendiri (bukan overflow dokumen) | deteksi per-elemen: `document.querySelectorAll('body *')` → `el.scrollWidth>el.clientWidth+2` (kecuali di dalam `pre`), perbaiki dengan `overflow-wrap:anywhere` |
| Nav memuat tautan yang balas 403 | tautan menunjuk endpoint ber-kunci (mis. `/rpc/base` tanpa `?k=`) | crawl semua `href` internal setelah build dan minta 200; endpoint berahasia jangan masuk nav publik |
| Halaman daftar 300 KB+ setelah regenerasi | generator lama masih dipanggil di akhir alur | arahkan semua pemanggil ke pembangun ringan, simpan versi lama sebagai `.bak`, dan ukur ulang gzip |

