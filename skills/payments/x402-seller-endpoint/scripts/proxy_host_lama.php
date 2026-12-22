<?php
// Proxy transparan untuk host LAMA -> origin baru (x402).
// Pasang di direktori lama, lalu .htaccess:
//   RewriteEngine On
//   RewriteCond %{REQUEST_URI} !^/x402/proxy\.php$
//   RewriteRule ^(.*)$ /x402/proxy.php?__p=$1 [L,QSA]
// Alasan: rewrite mengubah REQUEST_URI, jadi path asli HARUS dibawa lewat __p.
// Header X-PAYMENT diteruskan apa adanya; status + body dikembalikan tanpa diubah.

$origin = 'https://CHANGE-ME.example';

$asal = isset($_GET['__p']) ? ('/' . ltrim((string)$_GET['__p'], '/')) : ($_SERVER['REQUEST_URI'] ?? '/');
$path = preg_replace('#^/x402#', '', $asal);
if ($path === '' || $path === '/') { $path = '/index.html'; }

$kirim = array();
$izinkan = array('x-payment', 'payment-signature', 'content-type', 'accept', 'user-agent', 'authorization', 'x-inside', 'x-dalam');
foreach (getallheaders() as $k => $v) {
    if (in_array(strtolower($k), $izinkan, true)) { $kirim[] = $k . ': ' . $v; }
}
if (!preg_grep('/^user-agent:/i', $kirim)) { $kirim[] = 'User-Agent: x402-proxy/1.0'; }

$ch = curl_init($origin . $path);
curl_setopt_array($ch, array(
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_HEADER         => true,
    CURLOPT_CUSTOMREQUEST  => $_SERVER['REQUEST_METHOD'] ?? 'GET',
    CURLOPT_HTTPHEADER     => $kirim,
    CURLOPT_TIMEOUT        => 30,
    CURLOPT_CONNECTTIMEOUT => 10,
    CURLOPT_FOLLOWLOCATION => false,
    CURLOPT_SSL_VERIFYPEER => true,
));
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'POST') {
    curl_setopt($ch, CURLOPT_POSTFIELDS, file_get_contents('php://input'));
}
$jawab = curl_exec($ch);
if ($jawab === false) {
    http_response_code(502);
    header('Content-Type: application/json');
    echo json_encode(array('ok' => false, 'error' => 'proxy_upstream_unreachable', 'detail' => curl_error($ch)));
    exit;
}
$kode  = curl_getinfo($ch, CURLINFO_HTTP_CODE);
$ukur  = curl_getinfo($ch, CURLINFO_HEADER_SIZE);
$kepala = substr($jawab, 0, $ukur);
$badan  = substr($jawab, $ukur);
curl_close($ch);

http_response_code($kode);
foreach (explode("\r\n", $kepala) as $baris) {
    if (stripos($baris, 'content-type:') === 0) { header($baris); }
}
header('X-Proxy-Origin: ' . parse_url($origin, PHP_URL_HOST));
if (stripos($kepala, 'content-type:') === false) { header('Content-Type: application/json'); }
echo $badan;
