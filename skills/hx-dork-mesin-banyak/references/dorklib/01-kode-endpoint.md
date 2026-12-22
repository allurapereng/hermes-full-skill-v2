# 01 kode & endpoint (mesin: GitHub code search)

Format: dork | placeholder | sinyal | pasif/aktif | catatan_false_positive

`"fetch(" "api"` | repo apa pun | panggilan API di kode klien, basisURL bocor | pasif | 36,5 jt hasil; saring `language:javascript`
`"axios.create"` | repo apa pun | basisURL + header auth dibuat di klien | pasif | 1,2 jt; buang repo contoh/tutorial
`filename:.env` | repo apa pun | kunci nyata di repo | pasif | 5,5 jt; .env.example sering kosong
`path:.env "Authorization"` | repo apa pun | token di berkas env | pasif | bentuk lama `"Authorization: Bearer"` = 0, wajib `path:`
`filename:config.js "api"` | repo apa pun | endpoint ditulis di konfigurasi | pasif | 0 di GitHub → pakai `path:config.js api`
`path:api/v1` | repo apa pun | versi API di path | pasif | 1 jt; tanpa garis miring depan
`path:api/internal` | repo apa pun | rute internal tak didokumentasi | pasif | 133 rb; buang yang hanya di README
