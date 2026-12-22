# Urutan model gambar (perintah operator, 1 Des 2026 — REVISI)

**1. WIRO / Seedream 5.5 — UTAMA** untuk MEMBUAT gambar, EDIT gambar, foto, ilustrasi, stiker, sprite.
**2. Leonardo AI — CADANGAN** (dipakai hanya kalau Wiro error/402/token habis).

## Wiro / Seedream 5.5 (utama)

- kunci: `/root/.secrets/wiro.key` (0600) · model `bytedance/seedream-5-5`
- skrip: `scripts/wiro_image.py`
  - `wiro_image.py gen "prompt" -o out.png`
  - `wiro_image.py edit gambar.png "prompt" -o out.png`
- biaya ±$0,028/gambar 1k · hasil PNG 1,6–1,9 MB
- jebakan: nama berkas sama → error `filesystem-already-exist` (skrip menambah akhiran acak);
  CDN 403 kalau unduh tanpa User-Agent; model tetap menambah teks → sertakan
  "no lettering, no words, no captions".

## Leonardo (cadangan)

- kunci: `/root/.secrets/leonardo.key` · skrip `scripts/leo_edit.py edit … --strength 0.45`
- terbukti: unggah WAJIB presigned POST multipart (PUT = 403), jeda 5 s sebelum `/generations`,
  post/get + unduh lewat curl.
- biaya ±$0,046/gambar (model Phoenix).

## Aturan pemakaian

1. SEMUA pekerjaan gambar mulai dari Wiro Seedream 5.5.
2. Leonardo hanya kalau Wiro gagal (402/403/limit) — dan tulis di laporan bahwa cadangan yang dipakai.
3. Jangan menyebut gambar dibuat model X kalau yang jalan model Y.
