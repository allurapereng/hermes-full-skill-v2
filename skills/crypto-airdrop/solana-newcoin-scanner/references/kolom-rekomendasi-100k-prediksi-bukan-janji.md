# Kolom REKOMENDASI $100k (prediksi, bukan janji)

## Kolom REKOMENDASI $100k (prediksi, bukan janji)

Tujuan: memberi kelas pada SETIAP koin (tak ada yang disembunyikan) plus alasan berangka yang bisa diperiksa.
Target tunggal `TARGET = 100_000` mcap; modul `/root/belijual/prediksi.py` dipakai dua panel
(diimpor `/analisa` lewat `importlib.util.spec_from_file_location`).

Enam komponen berbobot + dua koreksi:
```
momentum      30   laju = delta_pct / umur_menit, clamp 0..20
ruang         20   (TARGET/mcap) — dinilai HANYA sebanding dengan momentum:
faktor = clamp(laju/2), jadi koin mikro yang diam = 0 poin (bukan 20)
audit         15   lulus/cek
likuiditas    15   12×LP-lock/100 + 3 bila dexpaid
konsentrasi   10   dev <2% penuh, >25% nol; ditimpa top10 bila diketahui
lain          10   bonding + holders>=50 + dexpaid
bonus fresh    5   umur <= 30 menit
penalti diam       laju < 0.2%/menit -> skor maksimum 45
```
Kelas: `REKOMENDASI` = skor >= 72 DAN ruang >= 1,3× DAN laju >= 1%/menit; `PANTAU` >= 55; sisanya `RISIKO`.
Koin fresh yang belum bergerak sama sekali dicap **PANTAU**, bukan RISIKO — belum ada data untuk menghakimi.
Urutan tampil: kelas dulu, lalu fresh (<=30 mnt) di atas, baru skor dan laju.

Jebakan yang sudah terukur:
- **`delta/umur` membuat semua koin lama menjadi 0%/menit**, sehingga mayoritas koin jatuh ke RISIKO dan panel
  tidak berguna. Itu bukan bug model, itu definisi yang salah: rata-rata sejak rilis bukan momentum. Untuk koin
  berumur jam-an, momentum harus dari jendela pendek (snapshot 30 detik di DB riwayat → 60 menit terakhir), atau
  setidaknya `delta / min(umur, 60)`; jangan biarkan koin tua membanjiri RISIKO tanpa catatan di panel.
- **Komponen ”ruang" tanpa syarat momentum menghasilkan pemenang palsu**: koin $2 ribu dengan ruang 45× menyalip
  koin bermomentum karena 20 poin ruang penuh. Selalu kalikan ruang dengan faktor momentum.
- **ETA hanya boleh dari laju yang nyata**: `laju < 0,5%/menit` -> tulis "belum ada momentum", bukan ETA ribuan
  menit. Clamp laju (20%/menit) supaya bonding awal tidak menghasilkan "ETA 1 menit" yang mustahil.
- **Verifikasi tabel setelah menambah kolom.** Menambah `<th>` tanpa `<td>` yang sepadan membuat baris bergeser
  satu kolom dan angka audit muncul di kolom rekomendasi. Cek di browser headless:
  `document.querySelector('#tKoin tr').children.length` harus sama dengan jumlah `<th>`, dan `colspan` baris kosong
  ikut dinaikkan.
- Skor ini **bukan jaminan**; tulis di kaki panel bahwa ia alat bantu keputusan dan ukuran posisi tetap di operator.

