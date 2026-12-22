# Putaran vision atas halaman yang SUDAH dirender (wajib sebelum kirim)

## Putaran vision atas halaman yang SUDAH dirender (wajib sebelum kirim)

Minta vision membaca entry.png sebagai juri, dengan pertanyaan yang memaksa daftar: blok mana terbaca, mana terlalu
kecil, tiga kelemahan terukur, dan apa yang hilang dibanding halaman 98,9. Tiga cacat yang paling sering muncul, dan
obatnya bukan "perkecil font":

1. **Blok teks terlalu kecil/padat** (terukur: 18 brief @ 7,3 px butuh ~110 px, ruang hanya 60 px).
   Obat: **kurangi JUMLAH, jangan ukuran** — 12 brief @ ≥9,5 px, dua kolom longgar. Teks <9,5 px hilang di 300 px.
2. **Ikon jadi gumpalan** karena bentuknya terlalu mirip antar cerita. Obat: satu bentuk tegas per topik
   (palu, grafik, tetes, api, bendera, kereta), garis 2 px, ukuran ≥1,6× versi sebelumnya.
3. **Tidak ada fokus dominan** — semua blok berbobot sama sehingga halaman terbaca sebagai dashboard, bukan halaman
   berita. Obat: satu hero selebar halaman, tinggi ≥260 px, judul 26–30 px, ilustrasi besar (peta/siluet), bukan ikon.

Setiap perbaikan harus diukur ulang (hero px, glyph px, spill per kotak), lalu render ulang — bukan mengubah CSS saja.

