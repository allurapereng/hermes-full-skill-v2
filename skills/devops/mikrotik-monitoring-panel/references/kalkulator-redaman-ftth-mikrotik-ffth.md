# Kalkulator redaman FTTH (`/mikrotik/ffth`)

## Kalkulator redaman FTTH (`/mikrotik/ffth`)

- Halaman mandiri `web/ffth.html` (HTML+JS, hitung di browser) + rute `GET /ffth` di `server.py`; API JSON `GET /api/ffth?in=-5&split=2,8&km=1&lambda=1490&kon=2&spl=1&budget=28`.
- Sudah otomatis diproksi panel 8080 karena rutenya di bawah `/mikrotik/`.
- Insertion loss PLC (dB, termasuk excess): 1:2=3,6 · 1:4=7,2 · 1:8=10,5 · 1:16=13,8 · 1:32=17,1 · 1:64=20,5. Tampilkan juga `10·log10(N)` supaya excess loss kelihatan.
- Fiber 0,35 dB/km (1310) · 0,25 (1490) · 0,22 (1550); konektor 0,3 dB; splice 0,1 dB.
- Daya masuk dibatasi +8…−30 dBm di UI **dan** di server (permintaan operator).
- **Verdict memakai 5 kelas (aturan operator sekarang):** di atas −8 dBm = TERLALU KUAT (kuning, risiko saturasi) ·
  −8…−14 = BAGUS (hijau, daya ideal) · −14…−24 = MASIH BAIK (biru) · −24…−30 = HARUS DIPERBAIKI (oranye) ·
  ≤ −30 = TIDAK LAYAK (merah). Label di bawah bilah ditulis apa adanya dengan angka: `−8 terlalu kuat | −14 bagus |
  −24 harus diperbaiki | −30 tidak layak`.
- **Empat aturan verifikasi kelas ambang ini** (semuanya pernah bikin salah tanpa terlihat):
  (a) uji nilai **PERSIS di setiap batas**, mis. −29,9 lalu −30 — `>= -30` vs `> -30` menggeser status nilai tepat di
  titik batas dan tidak pernah muncul saat menguji nilai tengah;
  (b) periksa **clamp input** sebelum menyimpulkan logika salah — UI membatasi masukan +8…−30, jadi menguji "−32" akan
  dijepit jadi −30 dan hasilnya terbaca salah kelas padahal inputnya yang dibatasi (untuk menguji zona ekstrem pakai
  kombinasi splitter, mis. −20 dengan 1:8 + 1:16 → −54,3 dBm);
  (c) warna tiap kelas butuh kelas CSS-nya sendiri (`biru`, `oranye`) — kalau tidak, `dataset.status` benar tapi kartu
  tampil dengan warna kelas sebelumnya;
  (d) bukti = klik nyata di browser headless (set nilai → baca `#hAkhir`, `#hStatus`, `dataset.status`), bukan membaca kode.
- Operator minta hasil diringkas: **hanya DAYA AKHIR DI ONT** yang ditonjolkan (angka 56 px, 44 px di HP, warna sesuai kelas di atas + bilah posisi pada skala −8…−30). Kotak "total redaman", "sisa budget", dan input "Budget daya (dB)" **dihapus** dari UI — jangan dihidupkan lagi. Tabel rincian per splitter tetap ada (itu rincian, bukan ringkasan).
- Saat menghapus field dari form, bersihkan juga variabel JS-nya sampai nol penyebutan (`budget`, `sisa`, `total`): satu baris `const sisa = budget - total` yang tertinggal melempar ReferenceError, fungsi hitung mati, dan angka tampil "—" tanpa pesan galat apa pun.

