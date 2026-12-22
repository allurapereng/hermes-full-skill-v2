## 6. Rekam video (Movie Maker)

```bash
godot --path game --write-movie out.avi --fixed-fps 30 -- --demo
ffmpeg -y -i out.avi -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p \
  -profile:v high -c:a aac -b:a 128k -movflags +faststart out.mp4
```

- Godot menulis **AVI MJPEG ~5 MB per detik** video 1280×720 + audio PCM tertanam.
- `--fixed-fps` memisahkan hasil dari waktu nyata (encoding ~55 ms/frame di
  llvmpipe) → anggarkan **≥1,5× durasi klip** sebagai waktu dinding.
- **Lihat hasilnya**: `ffmpeg -ss <detik> -i out.mp4 -frames:v 1 frame.png` di 6–8
  titik, lalu periksa dengan vision. Jangan pernah menyebut "video jadi" dari
  ukuran berkas saja.
- Simpan MP4, hapus AVI. Batas durasi/format ikut brief (mis. 1–3 menit).

