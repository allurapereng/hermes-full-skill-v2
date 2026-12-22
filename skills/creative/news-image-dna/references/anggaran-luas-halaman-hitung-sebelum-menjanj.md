# Anggaran luas halaman: hitung SEBELUM menjanjikan ukuran kartu

## Anggaran luas halaman: hitung SEBELUM menjanjikan ukuran kartu

Halaman 1024×1024 = 1.048.576 px². Target "kartu ≥235×250" berarti 58.750 px² per kartu; 13 kartu = 763.750 px² =
**73% halaman**, sementara sisa 27% masih harus memuat masthead, timeline, pita angka, briefs, peta, dan footer.
Aritmetika itu mustahil, jadi gate berbentuk `width × height` akan selalu merah dan akhirnya diabaikan (kejadian
nyata: gate 17/19 dengan dua baris merah yang tidak bisa ditutup sama sekali).

Aturan: tulis gate dalam **luas (px²) + lebar minimum**, dihitung mundur dari sisa ruang.
```
ruang kartu = 1.048.576 − masthead − timeline − pita angka − briefs − peta − footer
luas/kartu  = ruang kartu ÷ jumlah kartu
```
Yang terukur lolos: **12 kartu, 3 kolom, lebar 321 px, tinggi 150–165 px ≈ 48.000–53.000 px²** (naik ~85% dari
grid 5 kolom selebar 188 px yang tertolak). Saat ruang sempit, **kurangi JUMLAH kartu** — jangan turunkan lebar
di bawah ~300 px, karena kartu 188 px terbaca sebagai kolom tabel, bukan kartu berita.

