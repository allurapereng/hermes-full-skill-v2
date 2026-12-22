# Dork pencari spec untuk diaudit (bukan dork target exploit)

Spec yang bisa diaudit harus **terbaca publik** dan kecil. Utamakan repo contoh/vendor, bukan
spec raksasa hasil konversi. Satu kolom satu maksud; ganti `<kata>` sesuai kebutuhan.

| dork | mesin | sinyal_yang_diharapkan | pasif/aktif | catatan_false_positive |
|---|---|---|---|---|
| `site:api.apis.guru/v2/specs <kata> openapi.json` | Google | berkas `openapi.json` 3.x kecil | pasif | spec 2.0 (Swagger) — lewati |
| `"openapi": "3.0` `"paths"` `<kata>` | GitHub code | spec di repo contoh | pasif | butuh login GitHub untuk code search |
| `site:github.com "openapi.yaml" <kata> examples` | Google | folder `examples/` berisi kontrak | pasif | repo arsip, JSON tak terbaca |
| `intitle:index.of openapi.json` | Google | direktori terbuka berisi spec | pasif | index induk tanpa berkas nyata |
| `"swagger": "2.0" "api_key" in:query` | GitHub | kunci di query (kelas SEC-QUERY) | pasif | nama param `key` non-kredensial |
| `inurl:openapi.json "securitySchemes"` | Google | spec dengan skema auth | pasif | tautan 404 di cache |
| `site:raw.githubusercontent.com openapi.yaml` | Google | berkas mentah tanpa UI | pasif | YAML butuh `pyyaml` |
| `"x-amazon-apigateway" openapi.json` | Google | spec konversi AWS | pasif | auth di ekstensi, rawan false positive |
| `"429" "Retry-After" openapi` | GitHub | pembanding spec yang mendokumentasikan batas laju | pasif | 429 di jalur lain, bukan tiap operasi |
| `site:apis.guru/openapi-directory` | Google | halaman katalog (kini 404, arsip saja) | pasif | jangan pakai sebagai sumber unduh |
