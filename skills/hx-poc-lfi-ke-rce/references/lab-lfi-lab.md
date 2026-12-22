# Lab lfi-lab + pembersihan

```bash
mkdir -p ~/.hermes/labs/lfi-lab/www/rahasia && cd ~/.hermes/labs/lfi-lab
cat > www/index.php <<'PHP'
<?php
$page = $_GET['page'] ?? 'home.php';
$page = str_replace('../', '', $page);   // sanitasi lemah: sekali jalan
include($page);
PHP
echo '<h1>Portal Dokumen</h1>' > www/home.php
printf 'SEEDER_LOKAL=lfi-lab\nDB_PASS=seeder-rahasia-123\n' > www/rahasia/seeder.txt
cat > Dockerfile <<'DOCKER'
FROM php:8.2-apache
RUN printf 'LogFormat "%%h %%l %%u %%t \"%%r\" %%>s %%b \"%%{User-Agent}i\"" labfmt\n' >> /etc/apache2/apache2.conf \
 && sed -i 's#^\(\s*\)CustomLog .*#\1CustomLog /var/log/apache2/lab-access.log labfmt#' /etc/apache2/sites-enabled/000-default.conf
COPY www/ /var/www/html/
RUN touch /var/log/apache2/lab-access.log && chown www-data:www-data /var/log/apache2/lab-access.log
DOCKER
docker build -q -t lfi-lab:1 . && docker run -d --rm --name lfi-lab -p 8883:80 lfi-lab:1
sleep 4; curl -s -o /dev/null -w '%{http_code}\n' "http://127.0.0.1:8883/?page=home.php"   # 200
```

Catatan konfigurasi:
- `CustomLog` wajib di vhost (`000-default.conf`); yang di `apache2.conf` ditimpa.
- Default image menaruh `access.log` sebagai symlink ke `/dev/stdout`; `include` ke situ menggantung.
- Kedalaman traversal dari `/var/www/html` ke `/` = 3, jadi butuh 4× `....//` agar pasti tembus.
- `www-data` harus bisa menulis log (`chown www-data:www-data`, mode 644).

Bersihkan: `docker rm -f lfi-lab` (image boleh disimpan untuk pengujian ulang).
