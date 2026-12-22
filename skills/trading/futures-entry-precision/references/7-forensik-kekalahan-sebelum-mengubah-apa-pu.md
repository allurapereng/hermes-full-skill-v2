## 7. Forensik kekalahan sebelum mengubah apa pun

Jangan mengubah parameter karena perasaan. Urutan yang terbukti: **kelompokkan histori dulu, baru sentuh aturannya.**
Resep lengkap (potongan kode) ada di `references/forensik-histori-trade.md`.

Kelompokkan tiap transaksi tutup menurut **sebab keluar · arah · jam tutup (UTC) · kelas keyakinan · koin**, lalu urutkan
menaik dari PnL. Yang dibaca: kelompok dengan n dan PnL negatif terbesar = tempat perbaikan; kelompok dengan WR 0%
(jam, koin) langsung diblokir.

**Keyakinan/skor TIDAK monoton — jangan jadikan gerbang utama.** Kelas terendah sering minus, tetapi kelas tertinggi
bisa lebih minus: pada 51 trade, band `80+` = −$13,11 sementara `50–65` = −$9,61 dan `65–80` = −$2,40. Naikkan ambang
hanya bila data menunjukkan tangga yang konsisten (makin tinggi makin baik); kalau tidak konsisten, kurangi JUMLAH
trade (plafon posisi / frekuensi) — itu yang menurunkan fee, bukan ambang skor.

Aturan tambahan: **jangan mengubah beberapa variabel sekaligus.** Setelah menambah blokir jam + ambang keyakinan +
struktur TP, reset pembukuan (PnL & WR ke nol) supaya efek perubahan terbaca dari sampel yang bersih, dan sebutkan
bahwa angka lama diarsipkan, bukan dihapus.

