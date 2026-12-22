# Dork (≤25 baris)
- `for p in upload uploads admin/upload.php up.php api/upload; do curl -s -o /dev/null -w "$p %{http_code}\n" "http://$H/$p"; done`
- `curl -s -D- -o /dev/null "http://$H/uploads/x.php.jpg" | head -3`
- `curl -s -F "f=@x.jpg;type=image/jpeg" "http://$H/up.php"`
- `curl -s -D- -o /dev/null "http://$H/.htaccess"`
