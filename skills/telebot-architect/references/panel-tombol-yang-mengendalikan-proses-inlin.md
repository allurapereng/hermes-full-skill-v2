## Panel tombol yang mengendalikan proses (inline keyboard + state)

Panel pribadi (saklar on/off, pilih model, restart layanan) punya pola gagal sendiri. Aturannya:

- **Satu poller per token, tanpa kecuali.** Dua proses `bot`/panel pada token sama membuat Telegram membalas
  `409 Conflict: terminated by other getUpdates request`; callback yang ditekan jatuh ke proses yang salah atau
  hilang, sehingga tombol terasa mati padahal handler benar. Setiap restart: hitung proses dulu (`ps -eo pid,args`,
  bukan `pkill -f`), matikan yang lama, pastikan hanya satu hidup sesudahnya.
- **Setiap callback dicatat** (`console.log('CB', cq.id, data)`) dan setiap cabang — termasuk yang tak dikenal —
  WAJIB dijawab `answerCallbackQuery`, kalau tidak spinner menggantung dan tak ada jejak untuk didiagnosa.
- **Uji handler tanpa menunggu operator menekan.** Bungkus pemanggilan loop dengan `if (require.main === module)`,
  ekspor handler-nya, lalu jalankan harness yang memalsukan `global.fetch` (catat metode+payload, balas `ok:true`).
  Satu kali jalan membuktikan seluruh rantai: answer → edit status → aksi → edit hasil. Jeda `getUpdates` di stub
  (mis. 250 ms) supaya loop tidak berputar tanpa henti dan menghabiskan heap.
- **Perintah CLI yang menolak saat ada keadaan hidup adalah tersangka pertama, bukan tombolnya.** Contoh nyata:
  `gateway restart` menolak bila ada sesi berjalan dan butuh flag `--yes`; panel yang memanggil tanpa flag selalu
  melaporkan "gagal" padahal tombol, callback, dan edit pesan bekerja. Baca pesan galat CLI mentah sebelum menyalahkan UI.
- **Aksi yang menulis konfigurasi harus: uji dulu → tulis → verifikasi → rollback bila gagal**, dan hasil akhirnya
  dilaporkan apa adanya (model aktif sesudah aksi, bukan yang diminta). Perubahan yang menghentikan layanan
  (restart gateway) beri catatan eksplisit di pesan bahwa sesi berjalan akan terputus.
- Setelah menambah provider/otak, sembunyikan yang tidak dipakai lewat filter daftar di kode (`URUT = [...]`),
  jangan mengandalkan `aktif:false` saja — status aktif tetap harus tampil di panel sebagai HIDUP/MATI per otak.

