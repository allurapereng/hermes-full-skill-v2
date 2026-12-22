# Lab sqlimini (php8.2 + mysql8) + pembersihan

```bash
docker network create sqlnet 2>/dev/null
docker run -d --rm --name sqldb --network sqlnet -e MYSQL_ROOT_PASSWORD=root -e MYSQL_DATABASE=shop mysql:8.0
mkdir -p ~/.hermes/labs/sqlimini/www/uploads && chmod 777 ~/.hermes/labs/sqlimini/www/uploads
docker run -d --rm --name sqlweb --network sqlnet -p 8878:80 -e DBH=sqldb   -v ~/.hermes/labs/sqlimini/www:/var/www/html php:8.2-apache   sh -c 'docker-php-ext-install mysqli >/dev/null 2>&1; apache2-foreground'
sleep 15; curl -s "http://127.0.0.1:8878/index.php?email=a@b.c" | tail -2
```
Bersihkan: `docker rm -f sqlweb sqldb; docker network rm sqlnet`.
Isi `index.php`: query `WHERE email = '$e'` tanpa prepared statement; `admin_ajax.php`: `move_uploaded_file` tanpa cek ekstensi.
