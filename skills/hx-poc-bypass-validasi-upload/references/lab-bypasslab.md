# Lab bypasslab + pembersihan

```bash
mkdir -p ~/.hermes/labs/bypasslab/www/uploads && chmod 777 ~/.hermes/labs/bypasslab/www/uploads
printf 'AddHandler application/x-httpd-php .php .php5 .phtml .phar\n' > ~/.hermes/labs/bypasslab/www/.htaccess
cat > ~/.hermes/labs/bypasslab/www/up.php <<'PHP'
<?php
$f=$_FILES['f']??null; if(!$f){echo "no file";exit;}
$n=basename($f['name']); $e=preg_match('/\.(jpg|jpeg|png)$/i',$n); $m=in_array($f['type'],['image/jpeg','image/png']);
echo "ext=".($e?'ok':'tolak')." mime=".($m?'ok':'tolak')."\n";
if($e&&$m){move_uploaded_file($f['tmp_name'],__DIR__."/uploads/".$n);echo "saved ".$n;} else echo "ditolak";
PHP
docker run -d --rm --name bypweb -p 8880:80 -v ~/.hermes/labs/bypasslab/www:/var/www/html php:8.2-apache
sleep 8
```
Bersihkan: `docker rm -f bypweb`.
