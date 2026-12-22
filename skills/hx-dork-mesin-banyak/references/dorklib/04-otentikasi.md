# 04 otentikasi & token

`path:oauth/token` | repo apa pun | alur token OAuth | pasif | bentuk `inurl:/oauth/token` = 0
`path:.well-known/openapi` | repo apa pun | metadata otorisasi | pasif | gabung dengan `path:.well-known/`
`path:authorize` | repo apa pun | endpoint authorize | pasif | banyak salah, saring `response_type`
`filename:jwks.json` | repo apa pun | kunci publik JWT | pasif | bentuk path bisa 0; pakai filename
