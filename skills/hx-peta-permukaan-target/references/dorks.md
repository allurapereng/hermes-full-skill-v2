# Sumber dan path (≤25 baris)
Pasif: `curl -s "https://api.certspotter.com/v1/issuances?domain=$D&include_subdomains=true&expand=dns_names" | jq -r '.[].dns_names[]?'`
Pasif: `curl -s "https://api.hackertarget.com/hostsearch/?q=$D" | cut -d, -f1`
Pasif cadangan: `curl -s "https://crt.sh/?q=%25.$D&output=json"` (sering 502)
Permukaan: `/openapi.json` `/swagger.json` `/.well-known/openapi.json` `/.well-known/x402.json` `/api-docs` `/graphql`
Kontrol: `/tidak-ada-<epoch>` (sha harus sama dengan path mati lain)
Parameter: `?debug=1` `?test=1` `?admin=1` `?role=admin`
Storage: `https://<nama>.s3.amazonaws.com/?list-type=2&max-keys=2` (penanda: ListBucketResult/AccessDenied/NoSuchBucket)
