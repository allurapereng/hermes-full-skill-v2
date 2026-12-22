# Status mesin (diukur 2026-12-20)

| mesin | status | catatan |
|---|---|---|
| GitHub code search (token) | HIDUP | 10/menit, jeda 7,5 s; sintaks `path:`/`filename:` |
| crt.sh | HIDUP | JSON 1,7 MB untuk `%.github.io`; untuk subdomain |
| index.commoncrawl.org | HIDUP | `collinfo.json` 36 KB; pilih indeks terbaru |
| sourcegraph stream | MATI | membalas halaman Cloudflare 200 |
| grep.app | MATI sementara | 429 |
| searchcode API | MATI | `codesearch_I` 404 |

Cara memeriksa ulang: `curl -s -o /dev/null -w '%{http_code}' <url>` lalu periksa **isi** (bukan hanya kode).
