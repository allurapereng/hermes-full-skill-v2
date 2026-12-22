# 6b. Mengadopsi repo/sumber pihak ketiga menjadi skill

## 6b. Mengadopsi repo/sumber pihak ketiga menjadi skill

Alur yang dipakai saat operator mengirim daftar repo (mis. carousel "repo killer") dan menyuruh
"instal ke otak kamu, jadikan skill utama":

1. **Verifikasi tiap repo sebelum menulis apa pun.** `curl -s https://api.github.com/repos/<owner>/<repo>`;
   baca `full_name`, `language`, `stargazers_count`, `license.spdx_id`, `pushed_at`. 200 → lanjut.
2. **301 bukan 404.** Repo yang balas `Moved Permanently` itu **berganti nama**, bukan mati — ikuti ke
   `full_name` barunya dan catat rename-nya di references. Melaporkan repo yang pindah sebagai "tidak ada"
   adalah salah simplifikasi yang paling sering terjadi.
3. **Klon dangkal + ukur**: `git clone --depth 1` → `du -sh`, jumlah berkas, bahasa dominan, apakah memuat
   `SKILL.md`/contoh satu-berkas/`package.json`.
4. **Uji MINIMAL SATU artefak nyata sebelum menulis aturan**: jalankan CLI-nya, `--help`, render contoh,
   atau parse berkas datanya. Kalau butuh GPU/bundler/Blender/tool yang tak ada → tulis **BATAS** + sebutkan
   alternatif lokal yang nyata; jangan menjanjikan yang tak terbukti dan jangan menjalankan skrip asing berjaringan.
5. **Tempel ke skill domain yang sudah ada** (satu skill per kelas: video-motion, web-motion, 3D web, otomasi Blender),
   tambah `references/` per topik, dan **perbarui skill lama yang bertabrakan** alih-alih membuat duplikat baru.
6. **Laporkan angka** (200/404 per repo, lisensi, ukuran klon, angka uji nyata) dan daftar yang belum teruji.

Jebakan yang sudah memakan waktu: menulis skill dari repo yang isinya hanya markdown tanpa menjalankan
apa pun; dan mengutip versi library dari nama berkas (mis. `three.min.js` yang dikira r150 ternyata
`THREE.REVISION` = 160 — baca versinya, jangan percaya namanya).

