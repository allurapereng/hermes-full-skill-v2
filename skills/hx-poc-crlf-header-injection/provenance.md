# Provenance

- Sumber advisory: osv.dev `GHSA-5vg9-5847-vvmq` (Laravel: CRLF injection in default email rule, HIGH). Data mentah + hash: `sources/osv-dev/laravel-10.0.0.json` (sha 76845ea684bc6a36).
- Lisensi: MIT (advisory).
- Diubah dan mengapa: advisory hanya menyebut kelas bug tanpa perintah; versi ini menambahkan lab PHP yang meniru pola rentan `header($line,false)`,
  kriteria bukti header, dan jebakan penting bahwa PHP 8.2 membuang `Location` ber-CRLF (terbukti di percobaan pertama).
