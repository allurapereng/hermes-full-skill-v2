# Gerbang yang salah ukur diperbaiki, bukan karyanya

## Gerbang yang salah ukur diperbaiki, bukan karyanya

Gerbang otomatis mudah memberi false positive yang membuat kita "memperbaiki" karya yang sudah benar:

- **Pencocokan nama dengan substring** menandai kata umum yang kebetulan juga slug (`cap`, `gain`, `across`,
  `proxy`) sebagai "daftar nama hardcoded". Cocokkan hanya slug khas (≥8 karakter, mengandung `-` atau digit)
  dan harus muncul sebagai string utuh di dalam tanda kutip.
- **Menghitung semua warna hex** membuat palet disiplin terlihat berantakan (31 hex, padahal hanya 2 dipakai ≥2×).
  Ukur warna **inti** yang dipakai ≥2×, bukan seluruh turunan border/shadow.

Aturan: sebelum mengubah karya untuk memenuhi gerbang, periksa apakah gerbangnya yang salah mengukur. Kalau ya,
perbaiki gerbang dan tulis alasannya — kalau tidak, kita menurunkan kualitas demi alat sendiri.

- **Gerbang bisa mengunci varian yang sudah terbukti kalah.** Gerbang yang ditulis pada versi N akan menuntut fitur
  versi N kembali setiap kali varian baru dibuat — sehingga "lolos gate" justru berarti mengulang kerugian yang
  sudah diukur. Sebelum menuruti baris gate, tanyakan: apakah baris ini menguji persyaratan platform, atau menguji
  pilihan desain yang pernah kalah? Baris jenis kedua diganti namanya menjadi larangan eksplisit
  (mis. `bar holds names only`), bukan dipertahankan.
- **Bandingkan juga ke baseline, bukan hanya ke nol.** Gate yang melaporkan `50/51` harus dibaca bersama baseline
  versi terbaik (`50/51` juga) — kalau angka dan baris yang gagal sama, varian itu tidak merusak apa pun; kalau
  baris baru bermunculan, itu kerusakan yang gate berhasil tangkap.

