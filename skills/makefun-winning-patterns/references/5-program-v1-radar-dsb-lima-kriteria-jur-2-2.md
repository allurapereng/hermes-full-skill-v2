# lanjutan

sheet yang dinilai juri masih memuat gambar lama walau berkas render sudah baru.

**Repo harus di-init, bukan disalin.** Root commit yang diterima server memuat `.makefun/freshness.json`.
Menyalin repo lama ke direktori baru lalu submit ditolak `freshness_missing` (`a beacon root holds
.makefun/freshness.json alone`). Urutan benar: direktori kosong →
`node <kit>/cli/makefun.mjs init --license MIT --keypair <file>` → salin kode ke situ → commit → submit.
`init` menolak repo yang sudah punya history, jadi jangan mencoba memperbaiki repo lama.

**Bundle memuat SEMUA sesi repo DI DALAM jendela kompetisi, bukan sesi terakhir.** Gate tidak hanya memeriksa
entrypoint: setiap baris deliverable harus muncul di salah satu transkrip yang diunggah, jadi versi baru yang
dibangun di atas kode versi sebelumnya tetap "meminjam" baris lama. Bundle yang hanya memuat sesi penulis terakhir
ditolak `a line no uploaded session shows counts as absent` (terukur: 445 KB / 1 sesi gagal, 3,38 MB / 15 sesi lolos).
Ambil daftarnya dari store lalu saring `started_at >= opensAt` — sesi sebelum jam buka ditolak `thinking_in_window`:
```sql
select id, started_at from sessions where cwd='/root/makefun/repo-<nama>' order by started_at
```
ulangi `--session-id` untuk tiap id dalam jendela. Cek `ls -l` bundle: repo berhari-hari yang bundle-nya di bawah
1 MB hampir pasti kurang sesi.

**Jendela kompetisi juga berlaku pada kode, bukan hanya transkrip.** Repo lama yang ditulis sebelum `opensAt`
tidak bisa dipakai apa adanya: buat sesi baru setelah buka yang benar-benar MENULIS ULANG bagian yang dinilai,
lalu bundle sesi itu. Bukti sesi itu menulis = `authored_coverage` dari `GET /api/submissions/<id>` ≥0,30 (terukur

> lanjut: `references/5-program-v1-radar-dsb-lima-kriteria-jur-2.md`

