## 10. Jebakan (gejala → sebab → perbaikan)

| Gejala | Sebab | Perbaikan |
|---|---|---|
| Feed "gagal" padahal situs hidup | `curl` default diblokir bot (CISA: 403) | pakai UA browser; `feed_harvest.py` sudah begitu → 30 item |
| Feed balas 0 item, domain tak resolve | domain mati (`feeds.reuters.com`) | ganti sumber, catat yang mati |
| Semua item bertanggal sama | feed hanya punya tanggal, bukan jam | tulis tanggal saja; jangan mengarang jam |
| Judul terpotong di kartu | > 34 karakter | pendekkan; buang kata kerja bantu |
| Skor turun setelah "mempercantik" | ornamen menambah tinggi/menukar hero | kembali ke versi sebelumnya, tambah baris informasi |
| Angka berbeda antar edisi | sumber berbeda tanpa atribusi | pilih satu sumber, sebut yang lain sebagai pembanding |
| Dua berita memakai gambar sama | dua peristiwa mirip (migrasi) | ganti topik atau ganti simbol; render menolak duplikat |

