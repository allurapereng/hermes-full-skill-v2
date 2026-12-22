---
name: instagram-reels-45-loop-packaging
description: 'Use when packaging a vertical clip as a looped Reel.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Instagram reels 45 loop packaging

## When to use

- Pengguna punya klip vertikal pendek (hook, tutorial, explainer) dan ingin `1080x1920` Reel siap unggah dengan awal/akhir melunak dan loop bersih.
- Teks cover atau headline perlu dicek terhadap crop `4:5` (`1080x1350`) tengah yang tampil di grid profil Instagram.
- Perlu membuang metadata kontainer dan menormalkan audio ke ~-14 LUFS tanpa layanan/akun.
- Bukan untuk: mastering audio dua-pass ketat (`ffmpeg-lufs-voiceover-mastering`), atau hosting/upload otomatis ke Instagram (skill ini tidak menyentuh jaringan).

## Alur kerja

1. Cek prasyarat: `ffmpeg`, `ffprobe`, `awk` ada di `PATH`.
2. Probe durasi input; pilih panjang loop `min(durasi, 15)` detik.
3. Ekspor Reel loop: trim, scale+crop ke 1080x1920, fade in/out 0.25s, `loudnorm` satu pass, `-map_metadata -1`, `-movflags +faststart`. Pakai `-n` agar tidak menimpa tanpa sengaja.
4. Ekspor cover check: frame di `0.8s`, crop `1080:1350:0:285` (4:5 tengah) → PNG; lihat gambarnya untuk cek teks tidak terpotong.
5. Verifikasi: durasi, resolusi, codec audio, dan ukuran berkas.
6. Opsional: saran caption/hashtag — sedikit dan spesifik; bila pas, CTA share seperti "Send this to a friend who still crops Reels by hand."
7. Untuk klip tanpa audio, ganti flag `-af ... -c:a aac ...` dengan `-an`.

## Perintah kunci

```bash
command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null && ffmpeg -version | head -n 1
```

```bash
DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 input_vertical.mp4)
LOOP_LEN=$(awk -v d="$DUR" 'BEGIN { if (d > 15) d = 15; printf "%.3f", d }')
FADE_OUT=$(awk -v d="$LOOP_LEN" 'BEGIN { s = d - 0.25; if (s < 0) s = 0; printf "%.3f", s }')
echo "Loop: ${LOOP_LEN}s | Fade out at: ${FADE_OUT}s"
```

```bash
mkdir -p ig_reels_out
ffmpeg -n -i input_vertical.mp4 \
  -map_metadata -1 \
  -vf "trim=0:${LOOP_LEN},setpts=PTS-STARTPTS,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fade=t=in:st=0:d=0.25,fade=t=out:st=${FADE_OUT}:d=0.25,format=yuv420p" \
  -af "atrim=0:${LOOP_LEN},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.25,afade=t=out:st=${FADE_OUT}:d=0.25,loudnorm=I=-14:TP=-1.0:LRA=11" \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart ig_reels_out/reel_loop_ready.mp4
```

```bash
# cover 4:5 (1080x1350) dari frame 0.8s, crop tengah y=285
ffmpeg -y -ss 0.8 -i ig_reels_out/reel_loop_ready.mp4 -frames:v 1 \
  -vf "crop=1080:1350:0:285" ig_reels_out/cover_4x5_check.png

# verifikasi keluaran
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate \
  -show_entries format=duration,size -of default=noprint_wrappers=1 ig_reels_out/reel_loop_ready.mp4
```

## Jebakan

- **Step 1 selalu mengambil `LOOP_LEN` detik pertama**; ia tidak mencari titik potong terbaik. Periksa manual apakah ujung awal/akhir cocok untuk loop.
- **Cap 15 detik adalah pilihan alur kerja**, bukan batas platform.
- **Cover check memakai crop tengah tetap** (`y=285`) dari satu frame `0.8s`; ia tidak menilai estetika cover dan tidak mengecek overlay UI in-feed.
- **`loudnorm` satu pass** cukup untuk Reel; jangan mengklaim mastering broadcast.
- **`-map_metadata -1`** hanya menghapus metadata kontainer, bukan memberi hak atas footage pihak ketiga — hanya proses konten milik/berlisensi.
- `force_original_aspect_ratio=increase` + `crop` memotong sisi; subjek di dekat tepi bisa hilang — cek hasil, atau sediakan versi yang diframing ulang.
- Durasi sangat pendek (<0.25s) membuat `FADE_OUT` negatif; rumus `awk` sudah mengklamp ke 0.
- `-n` aman untuk batch tapi akan gagal bila berkas sudah ada — hapus/rename dulu bila ingin ulang.

## Verifikasi

- `ffprobe` keluaran: lebar 1080, tinggi 1920, durasi ≈ `LOOP_LEN`, ada stream audio AAC 48 kHz.
- `ls -l ig_reels_out/reel_loop_ready.mp4` > 0; PNG cover 1080x1350 terbaca.
- Jalankan ulang perintah ekspor dengan nama keluaran berbeda: parameter (durasi, resolusi) harus sama.
- Lihat `cover_4x5_check.png` sebelum menyatakan cover aman — teks penting tidak boleh terpotong.

## Sumber

- https://ffmpeg.org/ffmpeg-filters.html
- https://ffmpeg.org/ffprobe.html
- https://help.instagram.com/1038071743007909
