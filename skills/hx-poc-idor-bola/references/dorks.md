# Dork & pola parameter objek (≤25 baris)
Turunan DORKLIB `09-parameter.md`, digeser dari "parameter debug" ke "pengenal objek".
Legenda: pasif = dari halaman/JS saja, aktif = butuh request.

| dork / pola | target | sinyal | mode | false-positive |
|---|---|---|---|---|
| `inurl:api inurl:id` | $D | path objek bernomor | pasif | id di query statis |
| `inurl:/users/ inurl:/profile` | $D | profil per-id | pasif | halaman marketing |
| `inurl:orders inurl:?id=` | $D | order per-id | pasif | katalog, bukan order |
| `inurl:invoice` `inurl:file` `inurl:download` | $D | dokumen per-id | pasif | aset publik |
| `inurl:?user_id=` `inurl:?uid=` `inurl:?account=` | $D | id di query | aktif | nilai salah tetap 200 kosong |
| `inurl:?tenant=` `inurl:?org=` | $D | batas tenant | aktif | tenant tunggal |
| regex JS `/(users|orders|invoices)\/(\d+|uuid)` | bundle | klien memanggil per-id | pasif | path mock/demo |
| header `X-User-Id:` `X-Account-Id:` | request | id dari header | aktif | diabaikan server |
| nested `/users/2/orders/1002` | $D | rantai objek | aktif | 404 karena rute tak ada |

Perintah cepat:
```bash
for i in 1 2 3; do curl -s -o /dev/null -w "$i %{http_code}\n" "$T/api/users/$i/profile" -H "$A"; done
curl -s "$T/api/users" -H "$A" | jq -r '.users[].id'        # sumber id sah
curl -s -D- -o /dev/null "$T/api/orders/1002" -H "$A" | grep -i '^location\|^x-'
grep -rEo '/(api|v1)/[a-z]+/\$\{?[a-zA-Z]+\}?' app.js static/*.js 2>/dev/null | sort -u
```
