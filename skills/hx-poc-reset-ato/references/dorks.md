# Dorks & sinyal versi

Cari instance yang membuka reset password anonim, bukan yang punya panel admin terbuka.

```
inurl:/realms/master/protocol/openid-connect/auth "Sign in"
intitle:"Sign in to" inurl:realms inurl:protocol/openid-connect
inurl:/realms/*/login-actions/reset-credentials
inurl:auth/realms intext:"Forgot Password?"
```

Sinyal versi tanpa menyentuh akun:

- `GET /admin/master/console/` lalu cek `/resources/<hash>/` dan `/js/keycloak.js` — hash resource
  berubah antar rilis; cocokkan dengan instance lab versi sama.
- `GET /realms/<realm>/.well-known/openid-configuration` → field `authorization_endpoint`
  memastikan realm hidup dan alur OIDC standar.
- Header `X-Keycloak-Version` jarang ada; jangan diandalkan.

Filter yang menaikkan hit rate: halaman login memuat teks "Forgot Your Password?" dan form
`login-actions/reset-credentials` bisa dibuka tanpa cookie apa pun. Realm yang reset-nya mati
akan membalas halaman login tanpa tautan reset.

Hindari: realm `master` produksi Red Hat SSO (banyak pembatas), instance di belakang WAF yang
membalas 429 (rantai 6 langkah jadi rapuh — turunkan ke 0,25 rps).
