# 6. Tangkapan layar: 3–4, di bawah 262.144 B

## 6. Tangkapan layar: 3–4, di bawah 262.144 B

Kanvas 1280×720 yang dirender penuh menghasilkan PNG 24-bit **480–517 KB**
(terukur 4× pada entri kita) — semuanya di atas cap. Dua jalur sah:

1. **PNG terindeks** (192 warna, dithering Floyd–Steinberg): 480 → **142 KB**,
   502 → **104 KB**, 516 → **103 KB**, dengan **PSNR 31,4–32,6 dB**. Trade-off
   yang harus ditulis: gradien halus jadi bergaris bila palet terlalu kecil;
   PSNR < 30 dB = warna berubah terlihat, naikkan palet atau perbaiki komposisi.
   Frame 3D WebGL 1280×720 biasanya sudah 150–225 KB; bila melampaui cap hanya sedikit
   (mis. 264 KB), **kuantisasi 256 warna + dither Floyd–Steinberg** menurunkannya ke
   ~105–110 KB tanpa cacat yang terlihat — lalu tetap periksa hasilnya dengan vision,
   bukan hanya dari ukuran berkas.
2. **JPEG q88**: **104 KB** pada **PSNR 33,44 dB** — untuk scene bergradasi ini
   JPEG mengalahkan PNG terindeks (142 KB @ 32,5 dB). Hindari JPEG untuk pixel art:
   uji sintetis 16 warna memberi PNG indeks **6,5 KB lossless** vs JPEG q90
   **198 KB @ PSNR 25,3** (30× lebih besar dan rusak).

**Satu set frame deterministik.** Untuk 3–4 tangkapan yang menunjukkan momen berbeda
(mulai / babak kedua / akhir), jangan bergantung pada waktu render: baca query string dan
set state SEBELUM frame pertama — `?clock=74&score=1-1&poss=0.15&shot=6&shot2=4`. Setiap URL
menghasilkan frame yang sama tiap kali dirender (hash bisa dibandingkan), tanpa tombol debug
atau jalur gameplay tambahan. Urutan nama berkas menentukan sampul: `1-kickoff.png` harus
memperlihatkan permainan berjalan, bukan layar kosong.

Entri yang sudah dikirim memakai 154.234 / 155.711 / 176.441 / 167.148 B — bukti
bahwa jalur terindeks bisa jauh di bawah cap tanpa merusak tampilan.
`game_smoke.py` melakukan konversi ini otomatis dan menolak hasil > cap.

