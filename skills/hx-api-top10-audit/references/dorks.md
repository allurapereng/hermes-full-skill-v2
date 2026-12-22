# Dork API (≤25 baris). Ganti `$D`; urutan pakai: spec → bundle → dork.
```
site:$D inurl:apikey
site:$D inurl:swagger
site:$D inurl:openapi.json
site:$D intitle:"Swagger UI"
site:$D inurl:/api-docs
site:$D inurl:postman_collection
site:$D inurl:/.well-known/openid-configuration
site:raw.githubusercontent.com "$D" postman
site:github.com "$D" openapi.yaml
site:github.com "$D" swagger.json
inurl:/api/v1/ site:$D
inurl:/rest/ site:$D
```
Cari subdomain API (pasif):
```
curl -s "https://crt.sh/?q=%25.api.$D&output=json" | jq -r '.[].name_value' | sort -u
curl -s "https://api.hackertarget.com/hostsearch/?q=$D" | grep -i '^api\|^gw\|^bff'
```
Rute dari bundle JS (paling akurat untuk SPA):
```
curl -s "https://$D/" | grep -oE 'src="[^"]+\.js"' | head
curl -s "https://$D/static/js/app.js" | grep -oE '"/(api|rest|v[0-9]+)/[a-zA-Z0-9/_{}-]+"' | sort -u
```
