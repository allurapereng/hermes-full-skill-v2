# Pitfalls

## Pitfalls
- **Uji model TUJUAN sebelum menyentuh config, bukan sesudah.** Otak bisa mati di celah antara `config set` dan bukti.
  Pola: kirim satu permintaan chat mini per kandidat (`curl … -d '{"model":"<id>","messages":[…],"max_tokens":32}'`)
  dan baru set bila ada `200` + jawaban; bila semua kandidat bukan 200, jangan ganti sama sekali dan laporkan galatnya
  (429 = kapasitas, bukan kunci mati). Sesudah pindah, sebutkan juga arah pengawas otak: bila otak kini di penyedia
  cadangan, pengawas tidak akan memindahkannya sendiri — cukup menawarkan.
- **Ganti `base_url` WAJIB dibarengi ganti referensi `api_key`.** `model.api_key` bisa masih menunjuk env var penyedia LAMA (mis. `${HERMES_CUSTOM_API_<LAMA>_API_KEY}`); penyedia baru lalu membalas `HTTP 401 Authentication failed` walau kuncinya sehat. Set `model.api_key` ke `${HERMES_MODEL_API_KEY}` yang nilainya adalah kunci penyedia baru di `.env`, baru buktikan dengan sesi `hermes -z`. Uji kunci lewat `curl` ke penyedia baru sebelum menyalahkan model.
- **Pergantian bolak-balik adalah permintaan normal.** Simpan kunci kedua penyedia (0600) dan tutup laporan dengan
  perintah balik satu baris, supaya operator bisa berpindah lagi tanpa menyusun ulang perintahnya.
- **id model harus persis seperti katalog provider.** Alias pendek (mis. `deepseek-v4-1-flash-1017`)
  ditolak `HTTP 404 Model not found` walaupun penyedianya benar; pakai id berbasis vendor
  (`deepseek-ai/DeepSeek-V4.1-Flash-1017`). Buktikan dengan satu sesi `hermes -z` sebelum melapor.
- **`hermes config set model.api_key "$VAR"` bisa menyimpan kosong** bila `$VAR` hanya ada di
  `.env` dan tidak diekspor di shell. Ambil kuncinya eksplisit dari `.env` (baca berkas, ambil
  setelah `=`), cetak panjangnya dulu, baru set — kalau tidak, otak pindah tapi kunci hilang.
- **`/models` 200 ≠ bisa dipakai.** Provider bisa membalas 200 di `/models` tetapi menolak di
  `chat/completions` (`spend limit exceeded`, 429). Selalu uji satu permintaan chat sebelum mengklaim "otak sudah dipakai".
- **`hermes fallback add` menolak pipe/non-TTY** ("requires an interactive terminal"). Jalankan di terminal ber-PTY,
  atau selesaikan pemindahan otak lewat `config set` + pengawas; `hermes fallback clear` boleh non-interaktif.
- **Jangan menyunting `config.yaml` langsung** — perubahan ditolak/berisiko; semua lewat `hermes config set`.
- **Provider yang tidak ada di `URUT` tetap tampil tapi terlempar ke belakang** — mudah dikira "tidak masuk".
- **Satu kunci boleh ada di dua tempat** (berkas `providers.json` panel dan `.env` Hermes). Ubah keduanya saat rotasi,
  atau operator akan menemukan satu jalur masih memakai kunci lama.
- **Daftar model yang tidak disaring = permintaan dianggap tidak dikerjakan.** Kalau operator minta "hanya X",
  simpan daftar tersaringnya di entri provider dan catat aturan saringannya (`hanya_*`), sehingga sesi berikutnya
  tidak mengembalikan 139 model ke panel.
- **Buktikan kunci mana yang benar-benar dipakai otak.** `model.api_key` disimpan sebagai `${HERMES_MODEL_API_KEY}`;
  bandingkan nilai di `.env` dengan berkas `0600` sumbernya lewat `sha256[:8]` + panjang sebelum melapor. Dua kunci
  bisa sama-sama "terpasang" (di JSON panel dan di `.env`) dan hanya satu dibaca gateway — setelah pindah otak,
  jalankan satu sesi `hermes -z "Balas tepat satu kata: <penanda>" --yolo` dan kutip jawabannya sebagai bukti.
- **Pengawas otak dobel = notifikasi dobel** (cacat yang paling dibenci operator). Dua salinan pengawas bisa hidup dari
  dua pembungkus loop berbeda; periksa `ps -eo pid,ppid,etime,args | grep <skrip>` dan lihat kolom `ppid` (pembungkusnya),
  lalu matikan pasangan yang berlebih memakai PID eksplisit hasil `ps` — jangan lewat pencocokan pola, karena perintah
  pemanggilnya sendiri memuat pola itu. Sesudahnya harus tersisa TEPAT satu pasang.
- **Konstanta model di dalam skrip pengawas wajib ikut berubah saat otak pindah.** Pengawas menyimpan id model yang ia
  uji sendiri; kalau tetap menunjuk id lama sementara otak sudah di id baru, ia bisa menyimpulkan "provider mati" dan
  memindahkan otak yang sebenarnya sehat. Periksa `grep -n "MODEL" <skrip pengawas>` sesudah setiap pergantian otak,
  dan cocokkan dengan id yang baru diset di `config.yaml`.

