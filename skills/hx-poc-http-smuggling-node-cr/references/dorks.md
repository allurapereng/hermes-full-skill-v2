# Dorks — target Node 20 di belakang proxy

```
"X-Powered-By: Express" "Server: nginx"
"X-Powered-By: Express" inurl:api
shodan: http.component:"Express" http.headers_hash:-1165324188
fofa: header="X-Powered-By: Express" && header="nginx"
body:"Cannot GET /" port:8080
intitle:"Express" "Welcome to Express"
```

Path yang biasanya ditutup front (403 di front, 200/404 di origin):
```
site:target.tld inurl:admin "403 Forbidden"
site:target.tld inurl:actuator
site:target.tld inurl:metrics
site:target.tld inurl:internal
```

Pemeriksaan cepat:
```
curl -sI https://target.tld/ | grep -iE 'x-powered-by|server'
curl -s -o /dev/null -w '%{http_code}\n' https://target.tld/admin
```
