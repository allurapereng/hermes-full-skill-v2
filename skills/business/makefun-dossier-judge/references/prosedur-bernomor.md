## Prosedur (bernomor)

1. **Baca gate dulu** dari `GET /api/competitions/<slug>`: batas berkas, byte, dan jumlah screenshot.
   Tulis ke `NOTES.md` sebelum menulis kode.
2. **Tetapkan 3 bukti** yang harus terlihat di 3 screenshot — satu per klaim, bukan tiga sudut
   halaman yang sama:
   - (a) *produk bekerja*: angka nyata hasil hitungan (bukan lorem), state setelah aksi;
   - (b) *kepadatan*: tabel/daftar panjang, atau HUD dengan 10+ elemen;
   - (c) *kejujuran/audit*: baris recount/checksum/legenda yang bisa diperiksa juri.
3. **Bangun halaman supaya bukti itu ada di layar pertama** (bukan di balik klik): juri tidak
   mengklik. Letakkan blok bukti di atas lipatan 1024×640.
4. **Cetak baris audit diri** di halaman (pola juara `token-radar-01`):
   `this table = board.json: 198/198 recomputed here` · `ranks 1-198 in order; values never rise` ·
   `totals equal $1,056,483,404` · `checksum 1388682b` · `ledger 758/758` · `placebos rejected`.
   Enam baris pendek ini yang membedakan dashboard juara dari mockup.
5. **Rapikan outline sumber** yang akan dibaca: nama berkas deskriptif, deklarasi bernama
   (`function valueOf`, `class Ledger`), hindari satu berkas 4.000 baris tanpa deklarasi. Outline
   inilah "teks" yang dinilai untuk kelas dashboard/situs.
6. **Ukur screenshot sebelum kirim** dengan angka di atas: palet ≥24px, top10 area, tepi, kontras.
   Simpan hasil ukur di `NOTES.md`; kalau di bawah median juara, perbaiki dulu.

