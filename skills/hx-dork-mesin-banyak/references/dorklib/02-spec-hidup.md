# 02 spec hidup (mesin: GitHub + crt.sh)

`filename:"openapi"` | repo apa pun | berkas spec nyata | pasif | 884 rb; gabung `path:openapi`
`path:swagger` | repo apa pun | swagger di path | pasif | bentuk `filename:swagger.json` = 0
`path:redoc` | repo apa pun | UI dokumentasi terbuka | pasif | 586 hasil saja, sinyal kuat
`path:.well-known/` | repo apa pun | openapi/oauth di well-known | pasif | 32 rb; banyak boilerplate
`filename:openapi.json` | repo | spec JSON | pasif | 0 → pakai `path:openapi.json`
`crt.sh q=%.domain.tld` | domain target | subdomain dari transparansi sertifikat | pasif | butuh domain; JSON 1,7 MB per query
