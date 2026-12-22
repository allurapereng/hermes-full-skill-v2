# Dork & perintah ffuf (≤25 baris)

- `ffuf -w words.txt -u https://T/FUZZ -mc all -ac -t 5 -rate 20 -of json -o out.json`
- `ffuf -w words.txt -u https://T/FUZZ -fr 'not found|404|Page not found' -t 5`
- `ffuf -w words.txt -u https://T/FUZZ -e .bak,.zip,.old,.sql,.env -ac -t 5`
- `ffuf -w subs.txt -u https://T -H "Host: FUZZ.T" -fs 4242`
- `ffuf -w words.txt -u https://T/FUZZ -recursion -recursion-depth 2 -ac`
- `ffuf -w users.txt:U -w pass.txt:P -mode clusterbomb -u https://T/login -d "u=U&p=P" -H 'Content-Type: application/x-www-form-urlencoded'`
- `ffuf -request req.txt -request-proto https -w words.txt -ac`  (request Burp disimpan)
- `ffuf -w words.txt -u https://T/FUZZ -H "Authorization: Bearer $TOKEN" -ac`
- `ffuf -w words.txt -u https://T/FUZZ -fs 0,4242 -t 5 -rate 10`
- Path bernilai: `/admin /backup.zip /.git/config /.env /server-status /phpinfo.php /api /login`
- Ekstensi bernilai: `.bak .old .zip .tar.gz .sql .env .json .yaml`
- Jalur config: `/.well-known/security.txt /robots.txt /sitemap.xml /swagger.json /openapi.json`
- Parameter: `?file=FUZZ`, `?url=FUZZ`, `?id=FUZZ` untuk LFI/SSRF/IDOR.
- Rekap bukti: `jq -r '.results[]|"\(.status) \(.length) \(.input.FUZZ)"' out.json | sort -u`
