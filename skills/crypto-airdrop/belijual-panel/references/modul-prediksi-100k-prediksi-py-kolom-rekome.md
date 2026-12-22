# Modul prediksi $100k (`prediksi.py`) + kolom rekomendasi

## Modul prediksi $100k (`prediksi.py`) + kolom rekomendasi

Kontrak modul (dipakai `/belijual` dan `/analisa`):
- `nilai(k) -> {kelas, skor, ruang, laju, eta_menit, fresh_30m, alasan[]}`; `urutkan(daftar)` mengembalikan
  urutan REKOMENDASI → PANTAU → SUDAH → RISIKO, dan di dalam kelas: fresh dulu, lalu skor, lalu laju.
- Panel lain mengimpor lewat `importlib.util.spec_from_file_location` **di dalam try/except** — modul prediksi yang
  rusak tidak boleh mematikan endpoint (kolom kosong lebih baik daripada panel mati).
- Kelas: REKOMENDASI = skor ≥72 DAN ruang ≥1,3× DAN laju ≥1%/menit · PANTAU ≥55 · SUDAH bila mcap ≥ target.
  Kelas yang hanya dari skor membuat koin murah-tanpa-gerak masuk REKOMENDASI.

Aturan model yang sudah dibayar:
- **Ruang tanpa momentum = 0 poin.** `m_ruang` dikali `min(1, laju/2)`; koin murah yang diam bukan kandidat.
- **Penalti diam:** laju <0,2%/menit → skor dipatok ≤45. Tanpa ini seluruh koin mati diberi skor menengah dan
  urutannya jadi acak.
- **Fresh + delta 0 = PANTAU, bukan RISIKO.** Koin umur ≤30 menit yang belum bergerak belum punya data untuk
  dihakimi; mencapnya RISIKO membuat panel melaporkan 16.653 RISIKO dari 16.735 koin dan menenggelamkan yang
  benar-benar baru.
- Operator ingin SEMUA koin lolos: umur dan audit menjadi LABEL (`telat`, `audit_rendah`), bukan pembuang, dan
  mode bawaan = SEMUA; yang disaring tetap wajib dipublikasikan (`tersembunyi`, lihat pitfall di atas).

Pitfall saat menambah KOLOM di tabel `web/index.html`:
- Patch header dan sel dalam SATU skrip, lalu pastikan pola selnya ketemu. Kalau tidak, skrip tetap "sukses"
  menambah header → tabel jadi 13 header vs 12 sel dan barisnya bergeser tanpa error.
- Verifikasi di browser, bukan dari pesan patch: `document.querySelector('#tKoin tr').children.length` harus sama
  dengan jumlah `thead th`, dan baca selnya lewat indeks yang dihitung ulang dari header — memakai indeks lama
  membuat kolom baru tampak kosong padahal terisi.

