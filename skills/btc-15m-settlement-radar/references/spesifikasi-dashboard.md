## Spesifikasi dashboard

HTML mandiri, tema gelap, lebar ~700 px, tanpa aset eksternal, tanpa emoji.

- Header: label window, badge slot, cap waktu, umur data.
- Strip metrik: strike terkunci, spot, delta ($ dan bps), sisa menit.
- Jalur harga SVG terhadap garis strike putus-putus horizontal, tint hijau di atas / merah di bawah. Stroke solid untuk waktu yang sudah lewat, putus-putus samar untuk sisanya. Titik checkpoint diberi label P_UP slot itu.
- Gauge probabilitas 0-100 dengan jarum di P_UP dan tick di 50.
- Bar sisa waktu yang menyusut ke arah tutup.
- Empat chip checkpoint: T+15 / T+30 / T+45 / T+55, slot belum jalan ditulis `—`.
- Footer: "strike never re-anchored".

Palet: bg `#0b0e13`, panel `#12171f`, border `#1f2833`, teks `#e6edf5`, muted `#7d8b9c`, up `#2fd18b`, down `#ff5d6c`, accent `#4cc9f0`, warn `#f4b740`.

Template siap pakai: `assets/dashboard.html` — ganti objek `DATA` di kepala skrip dengan angka run, render. Semua nilai (titik SVG, jarum gauge, lebar bar, chip) dihitung dari objek itu.

