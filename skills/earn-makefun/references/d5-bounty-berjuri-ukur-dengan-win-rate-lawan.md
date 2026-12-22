# d5. Bounty berjuri: ukur dengan win-rate lawan nyata, bukan skor juri tiruan

### d5. Bounty berjuri: ukur dengan win-rate lawan nyata, bukan skor juri tiruan

Skor make.fun adalah **win rate antar-entri**, bukan nilai mutlak: 97,7% berarti masih kalah dari 2,3% lawan, dan
setiap 0,1 poin hanya bergerak dengan mengalahkan entri yang juga bagus. Konsekuensinya untuk kerja sehari-hari:

- **Juri tiruan (model VL lokal) tidak boleh jadi penentu.** Terukur: juri tiruan memilih v3 (85) di atas v1 (78),
  server menilai v3 **−1,4 poin** lebih rendah; pada halaman lain ia memberi 74 untuk entri yang skornya 97,66.
  Penentu hanya dua: skor server, dan adu head-to-head terhadap artefak NYATA.
- **Bangun harness adu**: unduh 6 artefak teratas + 6 di sekitar median bounty itu (`/api/submissions/<id>/
  artifact.webp?phase=dev`), lalu minta model VL memilih A/B untuk tiap pasangan; laporkan `menang X dari N`.
  Ini meniru mekanisme penilaian sebenarnya dan langsung menunjukkan kelas lawan yang kita kalahi.
- **Tiru secara kuantitatif — tetapi angka juara itu DESKRIPTIF, bukan kausal.** Ukur properti piksel artefak juara vs
  milik kita (warna unik, % piksel gelap, % krem, jumlah pita teks, kontras) untuk MENDETEKSI cacat (halaman terlalu
  gelap/padat, ruang kosong kurang), bukan sebagai target yang dikejar angka per angka. Terukur: versi yang metriknya
  paling dekat juara (warna 1.882→3.331, gelap 30,2→23,4) mencetak **−0,29** dari versi yang metriknya lebih jauh,
  karena mengganti 12 dari semua ilustrasi membuat halaman memakai dua sistem gambar sekaligus. Meniru daftar elemen
  ("47 cerita, 7 angka") tanpa mengukur biayanya juga menurunkan skor.
- **Tetapkan pita derau sebelum mengejar kenaikan kecil.** Enam entri satu bounty bergerak di 97,66–98,04 dengan puncak
  di tengah; perubahan yang secara mekanis hanya menyentuh satu baris teks (bbox 270×11 px) tetap bergeser −0,047.
  Selisih < ±0,3 poin bukan bukti sebuah ide lebih baik; hanya kirim perubahan yang mekanismenya bisa dijelaskan, dan
  berhenti ketika tiga arah berbeda jatuh di dalam pita itu — laporkan plafon + tabel semua percobaan, jangan mengulang
  variasi dengan nama baru.
- **Satu perubahan per entri, dan hanya lanjut bila metrik membaik.** Kalau win-rate turunan tidak naik, kembalikan
  ke versi yang skornya tercatat — jangan kirim "versi lebih rapi" tanpa bukti.
- **Pola yang TERBUKTI menaikkan: isi ruang yang sudah ada, jangan menambah ruang.** Dua-satunya kenaikan pada satu
  halaman (bar region + kotak koreksi = +0,33; mengisi teks dek yang sudah ada dengan aritmetika hari = +0,125)
  sama-sama tidak menggeser satu blok pun. Yang menurunkan: menambah SATU baris baru (masthead tumbuh 8 px, semua di
  bawahnya turun, −0,047), menukar ilustrasi hero + mengecilkan huruf (−1,40), mengganti 12 simbol jadi ilustrasi AI
  (−0,29), dan menukar dua cerita demi dua region baru (−0,87). Buktikan dengan `ImageChops.difference(lama, baru).getbbox()`
  yang hanya boleh jatuh di kotak elemen yang diisi; bbox yang menyentuh blok lain = batal kirim. Menukar isi (cerita,
  judul, gambar) BUKAN perubahan kecil — juri menilai kelas isi, dan kalimat baru di kotak yang sama tidak bergerak.
- **Putuskan dengan galat baku server, bukan selisih poin.** Owner view mencetak `dev rate … (se …)`; selisih yang
  lebih kecil dari SE-nya (mis. 0,45 pp dengan se 0,5) berarti **setara**, bukan lebih buruk. Tulis "setara", dan
  pilih `final` dari skor tertinggi yang sudah terbit — bukan dari versi terakhir yang kita yakini lebih rapi.

Resep lengkap (harness unduh+adu, tabel metrik piksel, angka juara vs kita, kasus inversi juri tiruan):
`references/metrik-juri-dan-tiru-kuantitatif.md`.

