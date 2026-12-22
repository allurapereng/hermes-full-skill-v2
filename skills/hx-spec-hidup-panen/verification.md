# Verifikasi

- Tembak: **5/5 pemicu memilih skill ini, 0/3 prompt mirip** (JWT, nuclei, subdomain tidak tertarik).
- Aturan sahkan spec diambil dari uji nyata: `jq -e '.openapi or .swagger'` keluar 0 untuk spec asli, non-0 untuk halaman HTML Swagger UI.
- Angka dork spec (884.736 `filename:"openapi"`, 586 `path:redoc`) berasal dari pengukuran sesi 2026-12-20, bukan perkiraan.
- Kontrol negatif: URL `/openapi.json` pada host statis harus ditolak di langkah 3 (bukan diteruskan menjadi klien).
