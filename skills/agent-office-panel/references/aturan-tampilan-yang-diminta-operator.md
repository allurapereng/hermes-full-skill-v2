## Aturan tampilan yang diminta operator

- Satu gedung cutaway 3D (perspective + rotateX/rotateZ), ruangan per divisi dengan bentuk berbeda, meja/kursi/
  monitor, lorong, papan nama gedung; yang bertugas duduk mengetik (badan condong, tangan bergerak, monitor berisi
  baris kode), yang tidak bertugas duduk santai atau berjalan di lorong.
- Bukti animasi hidup = dua screenshot berjarak ~2 dtk dengan **sha256 berbeda** dan beda piksel terukur (contoh:
  gedung satu lantai 6.055 piksel = 0,47 % area; gedung tiga lantai 13,2 % area karena langit bergerak, awan,
  kilau kaca, lift, dan kamera idle). Screenshot tunggal tidak membuktikan apa pun.
- Gedung bertingkat terbaca lebih "kantor nyata": lantai 1 operasional, lantai 2 riset/intel, lantai 3 pimpinan +
  dukungan, lift/tangga kaca di tengah. Uji `prefers-reduced-motion`: semua gerak berhenti dan sisa beda piksel
  mendekati nol (mis. 0,019 % = hanya jam header) — itu bukti mode hormat-gerak benar-benar bekerja.
- Mobile 390 px: tanpa overflow horizontal pada `body`, panel detail jadi bottom-sheet, font ≥12 px, kontras ≥4,5:1.
- Sediakan mode "denah sederhana" dan hormati `prefers-reduced-motion`.

