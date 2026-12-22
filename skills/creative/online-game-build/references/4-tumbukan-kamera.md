## 4. Tumbukan & kamera

- Tumbukan kotak: `ax < bx+bw && ax+aw > bx && ay < by+bh && ay+ah > by`.
  Selesaikan per sumbu (geser X dulu, lalu Y) supaya karakter tidak menempel.
- Tumbukan lingkaran (peluru): `dx*dx + dy*dy < (r1+r2)**2` — tanpa `sqrt`.
- Kamera: `kx = clamp(pemain.x - lebar/2, 0, duniaLebar - lebar)`, gambar dengan
  `ctx.translate(-kx, -ky)`. Jangan membulatkan kamera; bulatkan saat menggambar
  sprite supaya tidak bergetar.
- Skala: satu kanvas 1280×720 dengan `CSS width:100%` + `image-rendering:pixelated`
  untuk gaya piksel; jangan mengubah ukuran internal kanvas saat resize
  (itu membuat koordinat input kacau).

