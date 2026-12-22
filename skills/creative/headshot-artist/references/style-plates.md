## Style plates

Plate adalah anchor estetika — cahaya, palet, pakaian, lingkungan, framing. Kirim plate yang cocok sebagai **gambar kedua** di samping foto user bila membantu mengunci tampilan. Orang di dalam plate bukan subjek; wajah user selalu menang.

Path (siap pakai, 1:1, 1024):

```
/root/headshot/plates/corporate.png
/root/headshot/plates/executive.png
/root/headshot/plates/cinematic.png
/root/headshot/plates/cyberpunk.png
/root/headshot/plates/neon-scifi.png
/root/headshot/plates/fantasy.png
/root/headshot/plates/anime.png
/root/headshot/plates/3d-animated.png
/root/headshot/plates/animal-cartoon.png
```

Aturan plate: **selalu gambar kedua**, foto user **pertama dan selalu menang**. Kalau alat hanya menerima satu gambar, utamakan foto user dan transfer isi plate ke prompt.

Membuat/mengganti plate:
- Satu plate = satu prompt penuh dari resep, tanpa subjek nyata; jalan sebagai **satu batch latar** (≈40 dtk dan ±$0,03 per gambar), jangan memblokir giliran menunggu sembilan gambar selesai.
- Sesudah batch: pastikan tiap berkas ada, PNG utuh, dan ukurannya wajar sebelum path-nya ditanam di daftar. Berkas 0 byte / terpotong yang lolos ke daftar membuat semua generate berikutnya gagal tanya-jawab.
- **Buka 2–3 plate dengan `vision_analyze` sebelum dipakai** — plate menentukan cahaya/palet setiap hasil, jadi plate yang moodnya meleset meracuni semua run sesudahnya. Plate yang salah mood diulang, bukan dipakai sambil berharap.

