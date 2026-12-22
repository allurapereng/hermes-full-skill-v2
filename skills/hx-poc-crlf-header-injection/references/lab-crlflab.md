# Lab crlflab + pembersihan

```bash
mkdir -p ~/.hermes/labs/crlflab/www
cat > ~/.hermes/labs/crlflab/www/raw.php <<'PHP'
<?php
$v = $_GET['h'] ?? '';
foreach (preg_split("/\r\n|\n/", "X-Asal: ".$v) as $line) { if ($line !== '') header($line, false); }
header("Content-Type: text/plain"); echo "h=".$v;
PHP
docker run -d --rm --name crlfweb -p 8879:80 -v ~/.hermes/labs/crlflab/www:/var/www/html php:8.2-apache
sleep 8; curl -s -D- -o /dev/null "http://127.0.0.1:8879/raw.php?h=ok"
```
Bersihkan: `docker rm -f crlfweb`.
