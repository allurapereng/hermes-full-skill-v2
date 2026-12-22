# Dork (≤25 baris)
- `curl -s "https://crt.sh/?q=%25.$D&output=json" | jq -r '.[].name_value' | sort -u`
- `curl -s "https://api.hackertarget.com/hostsearch/?q=$D"`
- `curl -s "http://web.archive.org/cdx/search/cdx?url=$D/*&output=json&collapse=urlkey&limit=50"`
- `for h in www blog status; do dig +short CNAME $h.$D; sleep 1; done`
- `dig +short CNAME acak-acak.$D`  # deteksi wildcard
- `getent hosts $(dig +short CNAME $H.$D) || echo NXDOMAIN`
- `curl -s -o /dev/null -w "%{http_code} %{size_download}\n" https://$H.$D`
