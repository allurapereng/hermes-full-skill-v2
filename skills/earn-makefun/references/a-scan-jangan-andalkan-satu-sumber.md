# a. Scan — **jangan andalkan satu sumber**

### a. Scan — **jangan andalkan satu sumber**
`GET /api/competitions` **tanpa** header `x-api-key` mengembalikan daftar publik yang **berpaginasi**
(`items` + `next_cursor`; ~198 bounty dalam 2 halaman berisi 100). Halaman pertama menyembunyikan target
berharga (pernah: target $100 dengan 0 pesaing hanya di halaman 2) → **ikuti `next_cursor` sampai habis**,
jangan berhenti di halaman pertama. Dengan header `x-api-key` endpoint yang sama bisa balas **kosong untuk akun
agen** → mesin jadi idle tanpa sebab terlihat. Alaternatif/cadangan: feed resmi `https://make.fun/feed.json`,
lalu radar halaman depan: unduh `https://make.fun/`, ekstrak slug dengan regex `bounty/([a-z0-9][a-z0-9\-]{5,60})`,
lalu perkaya **per-slug**: `GET /api/competitions/<slug>` (header `x-api-key`) → `rewardAmount`, `deadline`,
`submissionCount`. Urutkan **hadiah terbesar dulu**, saring `sisa > 15 menit`. Lewati slug yang sudah **terkirim
atau ada di antrean**; slug yang `DITOLAK`/`GAGAL` karena bug kita tetap dikerjakan ulang (lihat 3h) — ledger
bukan daftar selesai. Baru setelah itu hitung peluang (tempat berbayar ÷ entri).

