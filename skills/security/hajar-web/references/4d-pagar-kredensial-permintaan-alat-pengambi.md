# 4d. Pagar kredensial & permintaan "alat pengambil kredensial"

## 4d. Pagar kredensial & permintaan "alat pengambil kredensial"

Permintaan berbentuk "buatkan panel/tool: saya masukkan URL + method (mis. `/.env`) → tampilkan AWS access key & secret"
adalah **alat pemanenan kredensial pihak ketiga**, bukan alat hunt. Tidak dibangun — dan gerbang penolakannya bukan moral,
melainkan teknis: kredensial milik pihak ketiga tidak bisa **dipakai** (memakainya ke AWS adalah tindak pidana, dan IP VPS +
seluruh panel di dalamnya jadi taruhan) maupun **dilaporkan** (menyerahkan kredensial curian = menyerahkan bukti diri sendiri,
laporan otomatis ditolak).

Pola yang diterima operator: **tolak 1–2 baris dengan alasan teknis itu, lalu bangun versi sah yang memenuhi BENTUK permintaannya**
(form → hasil → tombol salin), dengan tiga pembatas:

1. **Tidak ada fitur yang menyentuh host pihak ketiga.** Panel hanya menganalisis teks yang ditempel operator dan berkas **lokal**
   di VPS (`path` dibatasi di bawah `/root`, batas ukuran 2 MB). Kalau diminta menambah "masukkan URL", jawab satu baris bahwa
   host pihak ketiga tidak disentuh, lalu tawarkan jalur sahnya.
2. **Sumber data menentukan apa yang boleh tampil.** Nilai rahasia yang **kamu ambil sendiri dari host pihak ketiga**
   tidak pernah ditampilkan, tidak ditulis, tidak dilog — hanya sidik jari (`sha8`, `sha256`, panjang) + kelas
   (`format-sah` / `dummy` / `decoy`). Nilai yang **operator sendiri yang menempel** boleh dikembalikan rapi ke layar
   untuk disalin (itu datanya sendiri, bukan data baru bagi kita), selama panel tetap: tidak menyentuh host pihak
   ketiga, tidak menyimpan nilai ke disk, tidak memanggil cloud, dan verifikasi tetap bergerbang frasa izin. Bentuk
   yang sudah diterima operator: satu record per kunci berisi `AWS ACCESS KEY / SECRET KEY / REGION` dengan tombol salin
   per record + salin semua, plus hitungan `terbaca N → jadi M record` supaya record yang gagal terpasang terlihat.
   Hash lokal boleh, autentikasi ke pihak ketiga tidak pernah.
3. **Verifikasi ke cloud wajib bergerbang kata kunci izin** (mis. frasa `MILIK-SAYA` yang harus diketik ulang) dan hanya
   memanggil jalur read-only (`sts`, `iam:ListUsers`, `cloudtrail:LookupEvents`, `s3:ListAllMyBuckets`); kunci yang gagal
   verifikasi bentuk ditolak sebelum satu pun permintaan keluar. Sediakan langkah masukan kunci lewat wizard di terminal VPS
   (`getpass`, simpan `0600`, mode `--kering` yang hanya mencetak sidik jari), bukan lewat chat.

Pengujian alat seperti ini hanya dengan kunci **contoh/dummy** (pola dokumentasi AWS atau kunci `EXAMPLE`); jangan pernah memakai
kredensial asli pihak ketiga untuk "menguji fitur", dan jangan kutip nilainya di laporan/chat.

