# Panel tembak: akun PANTAU (lihat saja) + tombol pintas

## Peran di dalam token sesi (jangan simpan peran di luar token)

Token lama: `user.exp.mac`. Sekarang: **`user.peran.exp.mac`** dan yang
ditandatangani adalah `user.peran.exp` — kalau peran hanya disimpan di sisi
klien atau di daftar memori terpisah, akun pantau bisa naik jadi penuh hanya
dengan mengubah cookie. `token_cek()` mengembalikan `{"user":..., "peran":...}`
dan tetap menerima token bentuk LAMA (3 bagian) dengan peran `penuh` supaya
sesi yang masih hidup tidak mati setelah pembaruan.

Konsekuensi: `_pengguna()` sekarang mengembalikan dict, bukan string. Setiap
pemanggil lama harus ikut disesuaikan.

## Aturan hak akses

- `_wajib_login(penuh=False)` — GET data boleh untuk semua peran.
- **SEMUA POST yang mengubah** (`/api/setelan`, `/api/uji`, `/api/jual`,
`/api/sandi`) memakai `penuh=True` -> akun pantau dapat 403.
- `/api/data` menyertakan `peran` + `pengguna` di badannya supaya halaman bisa
MENYEMBUNYIKAN yang tidak boleh (dan bukan hanya ditolak server).
- Sisi halaman: `pasangPeran(peran)` menyembunyikan tombol MODE, ON/OFF,
SETINGAN dan drawer setelan; `bolehUbah()` dipasang di awal SETIAP fungsi
pengubah (ubahMode, toggle, simpanSemua, resetJenis, jualPos, ujiJalur,
gantiSandi) sebagai pagar kedua.
- Baris tabel yang punya tombol aksi (JUAL posisi) harus dirender kondisional
`PERAN==='penuh'` — kalau tidak, akun pantau melihat tombol yang selalu gagal.

Akun dibuat sekali lewat `siapkan_akun_lihat()`: sandi di-hash PBKDF2 + garam,
disimpan di `data/setelan.json`, dan salinan terbaca ditulis ke
`data/akses_panel.txt` (mode 600) — TIDAK pernah lewat chat.

## Tombol pintas pojok kanan atas

Di dalam panel tembak, tautan harus memakai jalur ABSOLUT (`/`, `/jos`,
`/setingan#status`) karena halaman dibuka lewat proksi `http://<ip>:8080/tembak`
— tautan relatif seperti `../` akan salah alamat.

## Jebakan saat menguji panel tembak di browser

- Nama kolom formulir login: **`gUser`** dan **`gSandi`** (bukan `user`/`sandi`).
- Halaman mengunci diri: elemen `#gerbang` tampil sampai login berhasil;
`getComputedStyle($('#isi')).display` harus `block` sesudahnya.
- Sesi browser dapat hilang antar panggilan alat -> navigasi ulang DAN login
ulang di panggilan yang sama sebelum membaca DOM.
- Uji juga lewat PROKSI (`/tembak/api/masuk_panel`) — cookie sesi harus lolos
tembus proksi; kalau proksi tidak meneruskan `Set-Cookie`, login akan tampak
berhasil tapi halaman tetap di gerbang.
- `node --check` pada isi `<script>` adalah cara cepat memastikan halaman tidak
rusak sebelum menyalahkan server.
