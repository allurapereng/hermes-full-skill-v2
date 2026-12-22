# 5b. Laporan berkala mesin (panel/notifikasi otomatis)

## 5b. Laporan berkala mesin (panel/notifikasi otomatis)

Bos menilai hasil dari chat, bukan dari berkas di VPS — jadi laporan periodik harus bisa dibaca dalam ~10 detik:

- **Yang sedang berjalan** → tampilkan PROSES-nya: bar progres + persentase + target yang sedang disentuh +
  satu-dua target berikutnya.
- **Yang sudah selesai** → tampilkan **hasilnya saja**, tanpa baris proses. Mengulang fase terakhir yang sudah
  tuntas terlihat seperti mesin mandek dan membuat bos bertanya "ini jalan atau tidak".
- Selalu sertakan: sisa antrean + target berikutnya + status penambal antrean. Bos tidak mau kehabisan target
  dan tidak mau menunggu tahu "selanjutnya apa".
- Sumber "sedang berjalan" dibaca dari proses nyata (`ps`/log putaran terbaru), bukan status manajer proses —
  daemon selalu terlihat `online` walau sedang menganggur.
- Satu fungsi = satu notifier. Menggabungkan mesin WAJIB mematikan notifier lamanya; notifikasi basi merusak
  kepercayaan pada semua laporan berikutnya.
- **Kalau antrean bisa habis, pasang penambal otomatis dari daftar program resmi — **jangan** usulkan menyapu
  rentang IP pihak ketiga (lihat skill recon bounty: "Alat mass-scan pihak ketiga").
- **Dilarang ada blok teks statis di notifikasi.** Setiap baris harus ditarik dari berkas nyata saat dikirim
  (kiriman + status triase, siap-kirim, program mati/dicabut, gerbang poin, alert terakhir). Blok yang isinya sama
  tiap putaran = mesin terlihat mandek; begitu sebuah pekerjaan selesai, GANTI blok itu dengan progres terkini
  (angka yang bergerak), bukan membiarkannya terpampang.
- **Laporan berkala wajib memuat tahap yang BELUM selesai**, bukan hanya yang berjalan: satu baris `BELUM: …` berisi sisa pekerjaan/tahap. Jangan biarkan angka tahap yang sudah 100% (mis. unduhan) terbaca sebagai keseluruhan selesai.
- **Hasil nol tetap dilaporkan sebagai nol + cakupan terukur** (mis. `0 valid dari 126,2 juta alamat, 3 kelas`), bukan "tidak ada hasil" yang ambigu; sebut kelas yang belum diuji supaya bos tahu di mana harus mendorong.
- **Jangan menyimpulkan mesin mati dari status pengelola proses**: daemon selalu tampak `online` walau putarannya menganggur. Baca log putaran terakhir / penghitung yang bergerak.
- **Anak paralel: maksimum 4 serempak.** Anak ke-5 dalam satu gelombang kena HTTP 429 dan mati di tengah;
  jadwalkan 4 + 4 berurutan, dan anak yang gagal dicatat + dijalankan ulang SENDIRIAN (jangan dibuang).

