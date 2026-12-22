# Lab `ssti-lab` (port 8882) — mesin template rentan

Lab sengaja memakai **mesin mini bergaya Blade**: `{{ expr }}` dievaluasi lewat `eval('return …;')` lalu
di-escape, `{!! expr !!}` dievaluasi tanpa escape, `@php … @endphp` blok penuh. Ini meniru perilaku Blade
(termasuk kelas GHSA-9966-43cq-4mpr: binding tak ter-escape), bukan Twig asli — tanpa composer.

## Build (3 langkah)

```bash
mkdir -p ~/.hermes/labs/ssti-lab && cd ~/.hermes/labs/ssti-lab
# index.php + Dockerfile ditulis di bawah, lalu:
docker build -q -t ssti-lab:1 . && docker run -d --name ssti-lab -p 127.0.0.1:8882:80 ssti-lab:1
sleep 2 && curl -s -m 5 "http://127.0.0.1:8882/" | head -3
```

`Dockerfile`
```
FROM php:8.2-apache
COPY index.php /var/www/html/index.php
RUN echo "ServerName localhost" >> /etc/apache2/apache2.conf
```

`index.php` (inti)
```php
<?php
$tpl = $_GET['tpl'] ?? 'Halo {{ 6*7 }} dan {!! 6*7 !!}';
$mode = $_GET['mode'] ?? 'both';
function render(string $src, string $mode = 'both'): string {
    $src = preg_replace_callback('/\{!!\s*(.+?)\s*!!\}/s', function ($m) {
        $v = @eval('return ' . $m[1] . ';');
        return $v === false && error_get_last() ? 'ERR' : (string)$v;
    }, $src);
    if ($mode !== 'rawblade') {
        $src = preg_replace_callback('/\{\{\s*(.+?)\s*\}\}/s', function ($m) {
            $v = @eval('return ' . $m[1] . ';');
            return htmlspecialchars((string)$v, ENT_QUOTES, 'UTF-8');
        }, $src);
    }
    $src = preg_replace_callback('/@php(.*?)@endphp/s', function ($m) {
        ob_start(); eval($m[1]); return ob_get_clean();
    }, $src);
    return $src;
}
?><!doctype html><html><body>
<form><input name="tpl" size="70" value="<?= htmlspecialchars($tpl) ?>">
<select name="mode"><option>both</option><option>rawblade</option></select><button>Render</button></form>
<hr><div id="out"><?= render($tpl, $mode) ?></div>
<hr><small>php <?= PHP_VERSION ?> · host <?= gethostname() ?></small></body></html>
```

## Catatan lab

- Body bukti diambil dari `<div id="out">` supaya nilai input di atribut form tidak ikut terhitung.
- `mode=rawblade` mematikan evaluasi `{{ }}` → kontrol negatif bawaan.
- Proses Apache jalan sebagai `www-data` (uid 33), jadi `uid=` hasil payload berbeda dari shell host.
- PHP 8.2 tanpa ekstensi tambahan; `system`, `shell_exec`, `file` aktif secara default.
- Egress container diuji dengan `curl https://example.com` (dipakai untuk cek reverse shell).

## Bersih-bersih (wajib setelah bukti)

```bash
docker rm -f ssti-lab && docker rmi ssti-lab:1
```
