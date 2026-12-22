# Pitfalls

## Pitfalls

- **GEJALA:** teks sudah 120 char, rapi, berkualifikasi gate, tapi skor ~0,5 (imbang).
  **OBAT:** ganti kata generik dengan nama diri konkret; tambah satu angka yang bisa diperiksa.
- **GEJALA:** menambah angka dan persen supaya terlihat canggih, skor turun.
  **OBAT:** hapus angka dekoratif; juara justru 55% berangka vs kalah 68%.
- **GEJALA:** menulis 3 kalimat penuh supaya "lengkap", dipotong gate / kalah.
  **OBAT:** satu klaim, satu belokan fakta; ekor panjang hanya sah bila setiap klausa membawa
  informasi baru (p90 juara 238 char, tetapi median tetap 129).
- **GEJALA:** dibangun penuh lalu `check` menjawab `FAIL competition_open: the entry deadline, ... has passed` (kasus nyata `u-jackxyz72-taste-of-home-one-line-one-trick-510c45f4`: kit diunduh 21:18Z, sesi build mulai 21:32Z, deadline 21:20Z — entri mustahil dikirim walau semua gerbang lain lulus).
  **OBAT:** menit 0, sebelum menulis satu berkas pun: `curl -s -H "Authorization: Bearer $K" https://make.fun/api/competitions/<slug>` → `acceptingSubmissions` harus `true` dan `escrowLifecycle.state` bukan `challengeable`/`settled`. Kalau sudah tertutup, lapor satu baris dan jangan bangun.
- **GEJALA:** entri kelas charm sudah diadu tapi hasilnya 0,52 vs 0,48 (dua varian nyaris identik, juri memilih A di 15 dari 16 panggilan = bias posisi).
  **OBAT:** jangan teruskan iterasi mikro; putuskan pada urutan kriteria brief sendiri, dan pada rate seri pakai tie-break resmi `Size` (teks lebih kecil menang) — varian 169 byte lebih aman daripada 188 byte bila keduanya tak terpisahkan.

