# Arsip "semua yang kita bangun" (kode + skill + findings) — ringan, bukan byte-clone

## Arsip "semua yang kita bangun" (kode + skill + findings) — ringan, bukan byte-clone

Permintaan bentuk ini: *"simpan semua skill/soul/bot folder, buang sampah, jadikan satu file zip"*. Yang benar bukan
`zip -r` seluruh `/root` (runtime ikut, arsip jadi puluhan GB), tapi **daftar akar eksplisit + pemangkasan kelas sampah
+ daftar-buang yang ikut diarsipkan**. Script: `scripts/buat-arsip-pengetahuan.py`.

1. **Daftar AKAR, bukan `/root`.** Satu per satu: `~/.hermes/SOUL.md`, `~/.hermes/skills`, folder sekolah, workspace
   kerja, tiap folder panel/bot. Yang tidak disebut tidak masuk — penyaringan jadi eksplisit dan bisa diaudit.
2. **Pangkas kelas sampah** (berdasarkan NAMA folder): `node_modules`, `__pycache__`, `.venv`, `venv`, `cache`, `.git`,
   `target`, `dist`, `build`, `.next`, `site-packages`, `.mypy_cache`, `.pytest_cache`, `coverage`.
3. **Berkas raksasa dilewat, tapi TERCATAT.** Batas 10 MB/berkas; tiap yang dilewat masuk `*-dibuang.json` **dan JSON
   itu dimasukkan ke arsip** — operator bisa melihat apa yang sengaja tidak dibawa. Kelas yang biasa muncul: cache RPC/DB,
   toolchain SDK (binary + `.tgz`), rilis APK/`.xapk`, prebuilt CLI.
4. **Verifikasi terhadap DAFTAR YANG DIJANJIKAN**, bukan cuma `unzip -t`: `unzip -l <zip> | grep -c` untuk tiap path kunci
   (SOUL.md, skills/, sekolah/, tools/, panel, forms/findings). Inilah yang menangkap "berkas yang saya sebut ada ternyata
   tidak ikut"; perbaikannya **append** (`zipfile` mode `'a'`), bukan bangun ulang.
5. `chmod 600` + `unzip -t` + hitung entri + ukuran; laporkan angkanya, lalu tawarkan **varian tanpa rahasia**.

### Jebakan khusus arsip multi-akar
- **Rahasia menyelinap lewat subtree.** Men-*exclude* `.env`/`config.yaml` di akar tidak menolong kalau di dalam pohon
  yang ikut ada `creds/*.env`, sesi (`*.session`), kunci dompet, atau `id_*`. Setelah arsip jadi:
  `unzip -l <zip> | grep -iE '\.env|config\.yaml|\.session|id_rsa|\.key|wallet'` → kalau ada, sebut ke operator +
  tawarkan varian bersih. Jangan pernah menyalin nilai rahasianya ke chat.
- **Script build ditulis ke BERKAS dulu, baru dijalankan** — jangan heredoc di dalam perintah yang sama dengan wrapper
  latar. Kalau job latar langsung mati dengan `can't open file ...: No such file or directory`, artinya skripnya tidak
  pernah tertulis (perintahnya ditolak sebelum heredoc jalan): tulis ulang lewat file-writer, bukan terminal.
- **Nama file PERSIS** seperti diminta operator (`OK.zip`) dan taruh di `/root` supaya mudah di-`scp`.

