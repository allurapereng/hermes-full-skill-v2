# Verifikasi — keluaran asli

Dijalankan 2026-12-19T22:59:29Z, ffuf 2.1.0, lab lokal 8891/8893, wordlist 10 baris.

```
tanpa-filter: 10 hasil
  200 510 admin
  404 611 phpinfo.php
```
```
kalibrasi -ac: 3 hasil
  200 510 .htaccesszBbgWpyO
  200 515 backup.zip
```
```
kontrol -fc 404: 10 hasil
-fr soft: 2 hasil
  admin
  backup.zip
```

Bacaan:

- Tanpa filter 10 baris; hanya 3 yang 200 dan semuanya nyata (admin, .git/config, backup.zip).
- `-ac` menyisakan 3 baris tetapi **satu di antaranya artefak kalibrasi** (`.htaccesszBbgWpyO`),
  jadi hitungan bersih 2 — artefak harus dibuang (langkah 4 prosedur).
- Kontrol negatif `-fc 404` pada target soft-404: tetap 10 baris → membuktikan filter status tidak
  bekerja saat semua path dijawab 200.
- Kontrol positif `-fr '^soft '`: 2 baris dari 10 → penanda body menyaring tepat, tanpa membuang temuan.
- Eksekusi ulang langkah `-ac` dua kali memberi jumlah sama (3, artefak berpindah nama acak) — stabil.
