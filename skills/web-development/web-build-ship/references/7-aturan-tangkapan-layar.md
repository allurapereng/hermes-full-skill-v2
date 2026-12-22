# 7. Aturan tangkapan layar

## 7. Aturan tangkapan layar

Rilis tanpa dua tangkapan layar = belum rilis. Ukur di **1440 px** dan **390 px**,
simpan PNG, dan sebutkan angkanya di laporan (`0 luber`, `0 galat konsol`).
Teks di 390 px minimal 12 px agar bisa dibaca (panel kita 10–11 px — itu sebabnya
kontrasnya juga jatuh).

- **Halaman ber-canvas/animasi: jepret dengan Playwright + Chrome sistem, bukan CLI `--screenshot`.**
  CLI kadang mengembalikan kanvas kosong, dan skrip CDP manual gagal bila ada Chrome lain
  yang sudah memegang port debug (`chrome tidak membuka port debug`). Jalur yang jalan:
  `scripts/shot_halaman.py <url> <out.png> [lebar] [tinggi] [--penuh]` dijalankan dengan
  interpreter yang punya Playwright; peluncuran **wajib** `chromium.launch(channel='chrome')`
  (chromium bawaan Playwright tidak terpasang di VPS ini).
  Skrip itu sekaligus melaporkan **luber horizontal, jumlah canvas, ada/tidaknya elemen kunci,
  dan galat konsol** — jadi satu perintah menghasilkan bukti + gerbang sekaligus.
- **Kirim PNG-nya ke chat, jangan cuma disimpan.** Operator menilai rupa dari GAMBAR di chat,
  bukan dari deskripsi atau dari berkas di VPS: sertakan `MEDIA:<path>` untuk desktop dan HP
  di jawaban yang sama, dan sebut angkanya (0 luber, 0 galat konsol).
- **Bahasa antarmuka: Indonesia, konsisten.** Label/tombol/status ditulis Indonesia
  ("Lihat & salin", "Demo gratis", "Buka endpoint", "mulai dari") — campur aduk bahasa
  terlihat tidak rapi; nama produk/slug/istilah teknis biarkan apa adanya.
- **Target sentuh di HP: tombol aksi ≥ 38–44 px** (padding + `min-height`), dan biarkan
  tombol melebar penuh di kolom sempit supaya tidak salah tekan.

