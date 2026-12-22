## Pitfall pembacaan saat audit (selain socket teracuni)

- **Satu perintah tak dikenal = sesi desync.** Saat menyapu banyak menu, buka **koneksi baru per menu**
  (`/system`, `/interface`, `/ip`, `/queue`): perintah yang tidak ada di versi itu membalas `!trap`, dan pembacaan
  berikutnya di socket yang sama mengembalikan baris milik perintah lain atau kosong — bukan galat yang jelas.
  Jalur berbeda antar versi: baca server PPPoE di ROS 6 lewat `/interface/pppoe-server/server/print`
  (`/ppp/server/print` → `no such command prefix`). Baca versi dulu dari `/system/resource/print`.
- **Baca perintah TANPA argumen untuk mendapat semua field.** Mengirim nama field sebagai argumen (`=name=`,
  `=address=`) menyetel field itu jadi kosong → hasil tampak "0 baris / kolom kosong", bukan galat. Selektor
  hanya untuk filter (`?kunci=`) dan `.proplist`.
- **Jam router jangan diasumsikan sama dengan jam VPS.** `/system/clock/print` dulu sebelum menafsirkan
  "jam padat": selisih zona bisa membuat pengukuran sore terbaca sebagai dini hari, dan rekomendasi kapasitas
  jadi salah konteks.

