# Rollback panel ke versi lama

## Rollback panel ke versi lama
Perintah "kembalikan ke versi lama terakhir sebelum <perubahan X>" dikerjakan dengan BUKTI ISI, bukan nama/cap waktu berkas:
1. hitung token pembeda tiap `*.bak-*` (kunci status lama `beli/tunggu/bahaya` vs baru `lolos/pantau/ditolak`, ada/tidaknya modul fitur);
2. backup keadaan sekarang (`*.bak-sebelum-rollback-<stamp>`) supaya rollback bisa dibatalkan;
3. pasang server + UI, `ast.parse` wajib lulus, baru restart, lalu verifikasi 3 lapis (ukuran HTML, kunci `ringkas`, judul DOM).
Dua yang paling sering menggigit: **nama backup bisa berbohong** (berkas ber-tag tanggal lama ternyata sudah memuat kode versi baru) dan
**panel kosong sesudah rollback bukan bug sampai dibuktikan** — versi lama punya saringan sah (`status == "NAIK"` + `UMUR_MAKS_MENIT`)
yang memang bisa menghasilkan nol di pasar lesu; buktikan dengan menghitung kandidat hulu vs yang dibuang, lalu tulis `CATATAN-ROLLBACK.md`
+ tawarkan jalan balik sebagai opsi bernomor. Resep lengkap: `references/rollback-versi.md`.

### Diagnosa laporan "gerbang X tidak jalan" — urutannya wajib, curigai tampilan PALING AKHIR
1. Dump ket gerbang itu live untuk semua koin (`/api/data` → `k.gerbang[]`); pisahkan "tidak terukur/belum terukur" (normal di koin muda, lihat catatan wajar-gagal) dari nilai yang benar-benar salah.
2. Buktikan datanya benar: bandingkan metrik mentah panel (beli/jual, vol_h1) 1:1 dengan Dexscreener langsung (`/latest/dex/tokens/<mints>`). urllib telanjang kena 403 — sertakan header `User-Agent` browser. Kalau cocok, salah petakan data gugur dan angka panel bisa dipercaya.
3. Uji end-to-end paksa-gagal lewat sisi konsumen (tembak): `aturan.putuskan_pindai(pos)` mengembalikan TUPLE `(bobot, alasan)` — bukan dict. Posisi sintetis dibangun dari koin live dengan satu gerbang di-flip `ok=False`. Dua syarat sebelum uji: `setelan.tulis({"pil_gerbang": 1})` (induk tersimpan 0 = blok gerbang dilewati diam-diam, semua kasus balik "lolos") dan field `naik` terisi di posisi — gerbang wajib-naik diperiksa LEBIH DULU, tanpa `naik` semua kasus balik "kenaikan tak terbaca" dan uji gerbang tidak pernah jalan.
4. Baru kalau 1–3 lolos, periksa format ket (aturan bebas-dusta di catatan lapangan). Laporan "tidak jalan" hampir selalu salah satu: ket kontradiktif akibat pembulatan, induk `pil_gerbang` 0, atau koin memang gagal ambang yang benar.

