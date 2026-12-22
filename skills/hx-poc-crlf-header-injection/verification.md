# Verifikasi

- Frontmatter: lolos `yaml_check` + `skill_lint`.
- Lab: crlflab (php 8.2-apache, port 8879), endpoint rentan `raw.php`.
- Bukti injeksi: `?h=ok%0d%0aSet-Cookie:crlf%3D1` → header `Set-Cookie: crlf=1` muncul, status 200.
- Kontrol negatif: `?h=ok` → 0 header tambahan.
- Jebakan terbukti: pola `header("Location: $to")` tunggal justru mengembalikan 200 tanpa Location saat ada CRLF (dicatat agar tidak salah simpul).
