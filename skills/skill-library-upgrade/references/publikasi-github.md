# Publikasi pustaka skill ke GitHub (repo sendiri)

Dipakai saat operator minta "semua skill + SOUL dijadikan satu folder di GitHub". Hasil akhir: repo berisi
`SOUL.md`, `skills/` utuh, `README.md`, dan `KATALOG.md` (tabel semua skill) — terverifikasi lewat URL mentah, bukan klaim push.

## Ukuran nyata sebagai patokan

- 942 SKILL.md + references/scripts ≈ **9.984 berkas, 95 MB**, pack git ≈ **30 MiB**. Aman untuk satu repo.
- Cache loader (`~/.hermes/skills/.hub/index-cache/*.json`, puluhan MB) BUKAN skill — kalau ikut, push membengkak tanpa guna.

## Langkah

1. Siapkan folder ekspor bersih (jangan push langsung dari `~/.hermes/skills`): salin dengan Python `os.walk`, kecualikan `.hub`, `.git`, `node_modules`, `__pycache__`, `*.lock`, `*.tgz`, dan berkas >5 MB. `rsync` belum tentu ada di VPS — jangan bergantung padanya.
2. Salin `SOUL.md` ke akar ekspor.
3. Bangun `KATALOG.md`: satu baris per skill berisi nama, `description`, kategori (folder teratas), ukuran KB, status `verification.md`, path. Bangun `README.md` dari hitungan yang sama (jumlah skill, jumlah ber-verifikasi, sebaran kategori).
4. `git init -b main`, set `user.name`/`user.email`, commit sekali dengan pesan yang menyebut isi.
5. Buat repo lewat GitHub API `POST /user/repos` dengan body `{"name":"<repo>","description":"...","private":true}`; kredensial dibaca dari berkas 0600 milik operator, bukan diketik di perintah atau disimpan di riwayat.
6. Push memakai remote yang memuat kredensial SEKALI, lalu **ganti remote ke URL tanpa kredensial** dan pastikan `grep -c x-access-token .git/config` = 0.
7. Verifikasi balik (wajib): `GET /repos/<owner>/<repo>` (private, branch), `raw.githubusercontent.com/.../{README,KATALOG,SOUL}.md` harus 200, satu sampel `skills/**/SKILL.md` harus 200, dan `git ls-tree -r --name-only HEAD | grep -c 'SKILL.md$'` sama dengan jumlah skill yang diklaim.

## Jebakan

- `size` di jawaban API sering masih `0` beberapa saat setelah push pertama — jangan dipakai sebagai bukti gagal; pakai `git count-objects -vH` dan URL mentah.
- Push besar butuh waktu; jalankan di latar dengan `notify_on_complete`, jangan di foreground yang kena batas waktu.
- Repo private membuat tautan hanya terbuka bagi pemilik; kalau operator mau publik, itu keputusan terpisah (`PATCH {"private":false}`), jangan diasumsikan.
- Kredensial tidak pernah masuk `README`, nama berkas, pesan commit, atau remote yang tersisa.

## Aturan

- Repo dibuat **private** secara default; ubah hanya bila operator memintanya eksplisit.
- Kalau `SOUL.md` ikut dipublikasikan, periksa apakah ia memuat path atau nilai rahasia lokal; ganti dengan rujukan nama berkas, bukan nilainya.
