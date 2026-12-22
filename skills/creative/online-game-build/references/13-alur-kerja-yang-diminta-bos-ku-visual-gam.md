# 13. Alur kerja yang diminta bos ku (visual & game bounty)

## 13. Alur kerja yang diminta bos ku (visual & game bounty)

Terukur dari sesi nyata; bagian ini yang menentukan diterima atau ditolak, bukan bagian teknisnya.

1. **"mulai dari nol / ulang perbaiki" = kerjakan di SALINAN BARU**, jangan menambal repo lama
   (`cp -r repo repo2 && rm -rf repo2/.git repo2/out`). Simpan dulu salinan versi terverifikasi
   (`cp game/index.html /tmp/index-terverifikasi.html`) sebagai jalur pulih.
2. **Jangan submit sebelum bos melihat.** Kalau ia bilang "jangan submit dulu, tunjukkan hasilnya",
   kirim 2–4 gambar ke chat plus angka, lalu tunggu kata `submit`. Yang dikirim adalah **gambar**, bukan deskripsi.
3. **Perbaikan dibuktikan sebagai "sebelum → sesudah"** dalam satu gambar pembanding + angka
   (gelap %, warna unik, luminansi, byte). Tanpa angka, "sudah saya perbaiki" tidak diterima.
4. **Keluhan visual dijawab dengan taksonomi**, bukan tambahan acak: warna (palet + cahaya), animasi (gerak sendi),
   kepadatan (jumlah objek), keterbacaan (ukuran teks). Sebut mana yang belum tersentuh.
5. **Gambar ke chat wajib lolos dua saringan**: viewport yang dijanjikan (mis. 1280×720, bukan viewport default
   CDP 1280×577) dan ≤262.144 B bila akan dipakai di entri; untuk chat, JPEG q90 ±90 KB tetap tajam.
6. **Kejujuran terukur** selalu disertakan: apa yang sudah diuji, apa yang belum (mis. "screenshot diam tidak
   membuktikan animasi"), dan batas alat (port uji bisa ditempati, CDP butuh port unik).
7. **Higienis alat**: sebelum menuding kode, uji lewat alat kedua (`cdp_konsol.py` untuk galat, `cdp_shot.py`
   untuk frame) — dua alat berbeda yang setuju = temuan; satu alat yang diam = curiga.

