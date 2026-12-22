# Verifikasi

Frontmatter `hx-webapp-uji-playwright` SHA-256 `28a0bb52059a67d8523522a89c9c59d27c856a1766aece06fadc729093991c06`.
Fixture: `lab-web/server.py` di `127.0.0.1:8861`, Chrome sistem `/usr/bin/google-chrome`.

```
$ python3 scripts/uji_halaman.py --url http://127.0.0.1:8861/ --tunggu '#daftar li' \
    --harap-teks "siap" --selektor '#daftar li' --min 3 --outdir bukti-positif
 "status": 200,
 "judul": "Fixture uji",
 "jumlah": 3,
LULUS: semua harapan terpenuhi                    # rc=0; layar.png 11180 byte; konsol berisi "log:fixture siap"

$ python3 scripts/uji_halaman.py --url http://127.0.0.1:8861/ --tunggu '#daftar li' \
    --harap-teks "teks-yang-tidak-ada" --selektor '#daftar li' --min 5 --outdir bukti-negatif
GAGAL: teks 'teks-yang-tidak-ada' tidak ada; selektor #daftar li hanya 3 < 5     # rc=1

$ python3 scripts/uji_halaman.py --url http://127.0.0.1:8861/statis --selektor '.catatan' \
    --harap-teks "tanpa javascript" --outdir bukti-statis
LULUS: semua harapan terpenuhi                    # rc=0, jalur tanpa JS
```

Catatan:

- `error_js` kosong di ketiga jalur; konsol positif hanya `log:fixture siap` + `error:...404` favicon.
- Uji positif dijalankan ulang dan tetap `jumlah: 3` (deterministik).
- `wait_until="networkidle"` + `wait_for_selector` terbukti perlu: tanpa itu `#daftar li` belum ada saat dibaca.
