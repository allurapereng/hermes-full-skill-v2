## Menulis obyek ke router lewat API ("buatkan setingannya via API")

Panel ini asalnya baca-saja; permintaan operator untuk "buatkan" berarti MENULIS ke router produksi. Pola aman:

1. **Daftar dulu yang sudah ada** (`/queue/type/print`, `/ppp/profile/print`) dan lewati nama yang sudah terpakai —
   `add` berkas nama kembar menambah objek ganda, bukan menimpa.
2. Satu objek per **koneksi baru**, atribut berbentuk `=kunci=nilai` (`=name=15MB/15MB`, `=rate-limit=…`), jeda
   ≈0,4 dtk antar objek. Nama boleh memuat `/` — pakai apa adanya, jangan "merapikan" jadi `-` (operator memakai
   nama itu di UI).
3. **Verifikasi dengan membaca ulang seluruh objek yang diminta** (nama + atribut penting: `rate-limit`,
   `queue-type`, `local-address`, `remote-address`) dan sebutkan total sebelum/sesudah. Kembalian `add` bisa sukses
   sementara atributnya tidak tersimpan; bacaan ulang juga yang membuat laporan bisa dipercaya.
4. Pisahkan objek yang menyimpan **algoritma** (queue type: `kind=sfq|pcq`) dari yang menyimpan **kecepatan**
   (`rate-limit` di profil PPP/hotspot/queue simple). Permintaan "queue type 20MB/20MB" dijawab dengan DUA objek
   bernama sama supaya operator tinggal memilih nama paket.
5. Mengganti profil pelanggan **tidak memutus sesi** yang sedang jalan — queue dinamisnya menyesuaikan pada sesi
   berikutnya. Katakan itu di laporan; kalau tidak, operator menunggu "restart" yang tidak perlu.
6. Yang berbahaya adalah **menghapus/mengubah** objek yang sedang dipakai, bukan menambah. Jangan menambal plafon
   agregat/queue lain "sekalian" tanpa diminta — sodorkan sebagai usulan + perintah siap-tempel.
7. **Menghapus objek produksi — urutan yang wajib diikuti** (pernah dilakukan untuk profil/queue type menganggur):
   (a) **backup dulu** isi lengkap objeknya ke `data/arsip-hapus-<alasan>/<nama>.json` supaya bisa dipulihkan;
   (b) **buktikan 0 pemakai** dengan membaca objek yang merujuk (`/ppp/secret/print` untuk profil, queue simple
   untuk queue type) dan **batalkan sendiri** kalau ada pemakai — jangan bergantung pada penglihatan sekilas;
   (c) hapus **yang merujuk lebih dulu, yang dirujuk belakangan** (profil sebelum queue type) supaya tidak ada
   objek setengah menggantung;
   (d) **baca ulang** seluruh objek yang diminta dan cetak sisa (harus kosong) + total sebelum/sesudah;
   (e) sesudah menulis, buktikan tidak ada korban: jumlah sesi PPPoE/hotspot tetap sama dan log bersih dari
   pesan queue/rate-limit. Hapus objek menganggur tidak memutus sesi berjalan — katakan itu di laporan.
   Filter kata saat menyaring log: `invalid` juga menangkap `login failed: invalid username or password` milik
   hotspot; batasi pencarian ke frasa spesifik (`rate limit`, `could not add queue`, `no more addresses`).

### Mengubah `/ip/service` (port layanan) — satu perintah bisa membuka 80/443 sekaligus

`/ip/service/set` dengan penunjuk **nama** (`=numbers=api-ssl`) tidak selalu dikenali. Bila penunjuknya tidak
cocok, RouterOS menerapkan perubahan itu ke **SEMUA** layanan: satu perintah yang berniat memindahkan `api-ssl`
malah MENGAKTIFKAN `www` (80), `www-ssl` (443), dan `api-ssl` (8443) sekaligus di router produksi — port admin
terbuka ke internet sampai dipulihkan. Aturan:

1. Baca `.id` dulu: `/ip/service/print` dengan `=.proplist=.id,name,port,disabled`, simpan id tiap layanan.
2. Set **selalu** dengan `=.id=*X` (bukan nama), satu layanan per panggilan, satu koneksi baru.
3. Sesudah setiap set, **cetak ulang SEMUA layanan** dan bandingkan dengan potret sebelum: hanya layanan yang
dituju yang boleh berubah. Ada yang lain ikut berubah → kembalikan segera, sebelum melapor apa pun.
4. Memindahkan port `api` memutus pemanggil yang ada (panel/VPS masuk lewat forward publik ke port lama).
   Siapkan dan uji jalur baru lebih dulu, atau tambah layanan lain (`api-ssl`) alih-alih memindahkan `api`.

**Sertifikat untuk `api-ssl` di 443.** `api-ssl` menolak nama sertifikat yang belum di-sign
(`input does not match any value of certificate`), dan `/certificate/sign` membalas **"unknown parameter"** bila
user API tidak punya policy — pesan itu menyesatkan: sebabnya izin, bukan argumen. Grup dengan
`read,write,test,sensitive,api` (mis. MIKHMON) TIDAK bisa sign; perlu user ber-`policy`. Sebelum menyimpulkan
"perintahnya salah", cek `policy` grup user itu.

**Membuka layanan 443 di router saja tidak cukup.** Port publik 443 hampir selalu sudah menuju perangkat lain
di depan router (modem). Periksa dulu dari luar: `getent hosts <ddns>` lalu uji `/dev/tcp/<ip>/<port>` untuk 80,
443, port API, dan bandingkan dengan `/ip/service/print` — kalau 443 publik hidup tetapi router tidak punya
layanan di 443, yang menjawab adalah perangkat lain. Urutan aman: forward modem 443 → IP router:443 dulu,
baru aktifkan layanan di router; membalik urutan hanya mematikan jalur lama tanpa menghasilkan jalur baru.

