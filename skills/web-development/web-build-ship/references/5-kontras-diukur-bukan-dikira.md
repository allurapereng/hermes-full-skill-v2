## 5. Kontras: diukur, bukan dikira

Ambang WCAG AA: **4,5:1** untuk teks < 18,66 px (atau < 24 px non-bold), 3:1 untuk
teks besar. `page_audit.py` menghitung rasio tiap simpul teks terhadap latar
solid terdekat dan melewati latar gradien (dihitung "tak terukur", bukan gagal).

Bukti bahwa gerbang ini menggigit: panel MikroTik kita sendiri **692 dari 1.692**
simpul teks di bawah 4,5:1 — warna label sekunder `#6b7a90` di atas `#f4f6fb`
hanya **4,04**; satu tautan navigasi `📐 REDAMAN` berwarna `#e8eefc` di atas latar
terang, rasio **1,08** (praktis tak terlihat). Halaman `/trade` hanya 7 dari 165.

Perbaikan yang terbukti: gelapkan label sekunder ke `#475569` (9,6:1) atau
naikkan ukuran ke ≥ 18,66 px bold. Jangan mengubah latar; latar yang lebih gelap
akan merusak kontras elemen lain.

