## 3. Anggaran aset (gerbang keras)

Diukur dari halaman nyata di VPS ini (lihat `references/page-gates.md` untuk cara ukur):

| Jenis | Cap kita | Alasan |
|---|---|---|
| HTML | 120 KB | dokumen tunggal; panel kita 14,7 KB terkompresi / 50 KB mentah |
| CSS | 60 KB | semua gaya; di atas ini hampir selalu berarti framework |
| JS | 200 KB | first-party; library ≥200 KB harus punya alasan (game/editor) |
| Gambar total | 1.200 KB | satu halaman, bukan galeri |
| Satu gambar | 300 KB | di atas ini wajib WebP/AVIF atau diperkecil |
| Permintaan | ≤ 20 | tiap permintaan = satu RTT |

Angka ini bukan selera: di 3G 1,6 Mbps, 350 KB HTML+CSS+JS ≈ 1,8 dtk sebelum
gambar. Panel kita sekarang 66,6 KB (`/trade`) dan 14,7 KB (`/mikrotik`) — masih
di dalam cap, jadi cap ini bukan teori.

