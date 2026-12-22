# Repaint: massa gelap diukur PER PITA, dan ritme kartu adalah invarian

## Repaint: massa gelap diukur PER PITA, dan ritme kartu adalah invarian

`ukur.py` mencetak satu angka `gelap %` untuk seluruh halaman, dan angka itu **menyesatkan kalau dipakai sebagai
target**. Pada puncak 98,1660 massa gelap 30,2 % hampir seluruhnya berasal dari **8 kartu berlatar gelap** — dan
ritme itu justru fitur yang dimiliki juara (13 kartu, 8 di antaranya gelap). Menurunkan gelap global ke ≤18 %
berarti menghapus ritme itu: terukur semua kartu menjadi (255,255,252), kartu krem 5 → 11, dan gate menolak dengan
tiga baris sekaligus (`8 dark cards, measured` NO · `5 cream cards, measured` NO · `index bar frame` NO),
sementara hitungan gate jatuh 52/53 → 49/53 dan 57/57 → 51/55.

Prosedurnya:

1. **Cetak tabel piksel gelap PER PITA** (masthead, hero, grid kartu, briefs, footer) sebelum menyentuh warna.
   Yang boleh dilunakkan hanya pita **bukan-kartu**: pita masthead, scrim hero, plat briefs, garis footer.
2. **Jumlah kartu gelap dan kartu krem adalah invarian desain**, bukan variabel. Kalau repaint mengubah salah
   satunya, batal kirim walau metrik globalnya "lebih baik".
3. **Penurunan hitungan gate adalah alarm desain, bukan penyimpangan yang wajar.** 52→49 atau 57→51 berarti ada
   yang rusak; jangan dijelaskan sebagai "menyimpang dari ekspektasi brief".
4. Syarat kirim repaint = DUA sekaligus: gate kembali utuh (52/53 dengan satu-satunya NO `pinned blocks` yang juga
   NO pada versi puncak, dan gate29c penuh) **dan** ukur tidak lebih buruk dari versi puncak.
5. **Di plafon, repaint apa pun kalah — termasuk repaint yang benar.** Versi yang memenuhi semua syarat di atas
   (ritme 8 gelap/5 krem utuh, hanya pita bukan-kartu diangkat, gelap 30,2 → 28,8 %, warna 1.882 → 1.924, gate
   52/53 dan gate29c 55/55, dua build byte-identik, 0 string kontras baru) mencetak **97,5001 % (−0,666)** —
   kemunduran terbesar dari semua percobaan di halaman itu. Mekanismenya: penilai membaca halaman sebagai satu
   gestalt; nada yang tidak seragam antar-pita membuat komposisi terlihat dirakit, dan itu lebih mahal daripada
   massa gelap yang ia ganti. Aturan: begitu satu versi mencetak puncak, JANGAN repaint — bukan "hati-hati", bukan
   "hanya pita luar". Warna hanya layak diubah saat membangun halaman baru, sebelum ada angka pembanding.

